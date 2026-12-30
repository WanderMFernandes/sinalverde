# -*- coding: utf-8 -*-
"""Um cliente WebSocket mínimo, só com a biblioteca padrão.

Existe para responder UMA pergunta de engenharia antes da de produto:
o projeto consegue consumir o Jetstream sem instalar dependência? O
resto do repositório é stdlib pura e roda com `python3 -I`; se a
resposta fosse "só com a lib `websockets`", isso já pesaria na decisão.

São três passos, e nenhum deles é esperto:
  1. CONNECT no proxy HTTP deste ambiente, para abrir o túnel;
  2. TLS por cima do túnel, com o CA bundle do proxy;
  3. o aperto de mão do WebSocket (RFC 6455) e a leitura dos quadros.

Só lê. Não envia nada além do handshake e do PONG.
"""

import base64
import json
import os
import socket
import ssl
import struct
import sys
import time

CA = "/root/.ccr/ca-bundle.crt"


def _proxy():
    u = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or ""
    u = u.split("//", 1)[-1].rstrip("/")
    maquina, _, porta = u.partition(":")
    return maquina, int(porta or 443)


def conecta(host, caminho, subprotocolo="xrpc.v1.json", timeout=30):
    """Devolve um socket TLS já com o WebSocket negociado."""
    pm, pp = _proxy()
    cru = socket.create_connection((pm, pp), timeout=timeout)
    cru.sendall(("CONNECT %s:443 HTTP/1.1\r\nHost: %s:443\r\n\r\n"
                 % (host, host)).encode())
    resposta = b""
    while b"\r\n\r\n" not in resposta:
        pedaco = cru.recv(4096)
        if not pedaco:
            raise IOError("o proxy fechou antes de responder ao CONNECT")
        resposta += pedaco
    linha = resposta.split(b"\r\n", 1)[0].decode("latin-1")
    if " 200 " not in linha:
        raise IOError("o proxy recusou o tunel: %s" % linha)

    ctx = ssl.create_default_context(cafile=CA)
    s = ctx.wrap_socket(cru, server_hostname=host)

    chave = base64.b64encode(os.urandom(16)).decode()
    pedido = (
        "GET %s HTTP/1.1\r\n"
        "Host: %s\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        "Sec-WebSocket-Key: %s\r\n"
        "Sec-WebSocket-Version: 13\r\n"
        "Sec-WebSocket-Protocol: %s\r\n"
        "User-Agent: sinal-verde-mapa-de-risco/1.0\r\n"
        "\r\n" % (caminho, host, chave, subprotocolo))
    s.sendall(pedido.encode())

    cabecalho = b""
    while b"\r\n\r\n" not in cabecalho:
        pedaco = s.recv(4096)
        if not pedaco:
            raise IOError("o servidor fechou durante o aperto de mao")
        cabecalho += pedaco
    cab, _, sobra = cabecalho.partition(b"\r\n\r\n")
    primeira = cab.split(b"\r\n", 1)[0].decode("latin-1")
    if "101" not in primeira:
        raise IOError("sem upgrade: %s\n%s" % (primeira, cab.decode("latin-1")[:400]))
    return s, sobra


def _le(s, n, sobra):
    """n bytes, aproveitando o que já veio junto do cabeçalho."""
    dados = sobra[:n]
    sobra = sobra[n:]
    while len(dados) < n:
        pedaco = s.recv(min(65536, n - len(dados)))
        if not pedaco:
            raise IOError("conexao fechada no meio de um quadro")
        dados += pedaco
    return dados, sobra


def quadros(s, sobra=b"", segundos=30):
    """Gera o conteúdo de cada quadro de texto, por `segundos`."""
    fim = time.time() + segundos
    while time.time() < fim:
        s.settimeout(max(1.0, fim - time.time()))
        try:
            cab, sobra = _le(s, 2, sobra)
        except (socket.timeout, ssl.SSLError):
            return
        op = cab[0] & 0x0F
        tam = cab[1] & 0x7F
        if tam == 126:
            ext, sobra = _le(s, 2, sobra)
            tam = struct.unpack(">H", ext)[0]
        elif tam == 127:
            ext, sobra = _le(s, 8, sobra)
            tam = struct.unpack(">Q", ext)[0]
        corpo, sobra = _le(s, tam, sobra) if tam else (b"", sobra)
        if op == 0x8:          # o servidor pediu para fechar
            return
        if op == 0x9:          # ping -> pong, com a mesma carga
            m = os.urandom(4)
            s.sendall(bytes([0x8A, 0x80 | len(corpo)]) + m
                      + bytes(b ^ m[i % 4] for i, b in enumerate(corpo)))
            continue
        if op == 0x1:
            yield corpo.decode("utf-8", "replace")
