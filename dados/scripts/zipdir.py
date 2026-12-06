#!/usr/bin/env python3
"""Le o indice (central directory) de um ZIP remoto por HTTP Range.
Nao baixa o arquivo: baixa a cauda, acha o EOCD, e lista o conteudo.
Uso: zipdir.py <url>
"""
import struct, subprocess, sys, os

CURL = ["curl","-sS","--max-time","120"]

def fetch(url, start=None, end=None):
    cmd = list(CURL)
    if start is not None:
        cmd += ["-r", f"{start}-{'' if end is None else end}"]
    cmd += [url]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise SystemExit(f"curl falhou: {p.stderr.decode()[:400]}")
    return p.stdout

def size_of(url):
    p = subprocess.run(CURL + ["-I", url], capture_output=True, text=True)
    for line in p.stdout.splitlines():
        if line.lower().startswith("content-length:"):
            return int(line.split(":")[1].strip())
    raise SystemExit("sem content-length")

def main():
    url = sys.argv[1]
    total = size_of(url)
    tail_len = min(1 << 16, total)
    tail = fetch(url, total - tail_len, total - 1)

    # EOCD
    i = tail.rfind(b"PK\x05\x06")
    if i < 0:
        raise SystemExit("EOCD nao encontrado na cauda")
    nent, cd_size, cd_off = struct.unpack("<HII", tail[i+10:i+20])

    # ZIP64?
    j = tail.rfind(b"PK\x06\x06")
    if j >= 0:
        nent64, cd_size64, cd_off64 = struct.unpack("<QQQ", tail[j+32:j+56])
        nent, cd_size, cd_off = nent64, cd_size64, cd_off64

    cd = fetch(url, cd_off, cd_off + cd_size - 1)
    print(f"# {total/1048576:.1f} MB  {nent} entradas  cd@{cd_off}", file=sys.stderr)

    p = 0
    while p < len(cd) - 4 and cd[p:p+4] == b"PK\x01\x02":
        (csize, usize) = struct.unpack("<II", cd[p+20:p+28])
        (nlen, elen, clen) = struct.unpack("<HHH", cd[p+28:p+34])
        lho = struct.unpack("<I", cd[p+42:p+46])[0]
        method = struct.unpack("<H", cd[p+10:p+12])[0]
        name = cd[p+46:p+46+nlen].decode("cp437", "replace")
        extra = cd[p+46+nlen:p+46+nlen+elen]
        # ZIP64 extra field
        q = 0
        while q + 4 <= len(extra):
            hid, hsz = struct.unpack("<HH", extra[q:q+4])
            if hid == 0x0001:
                d = extra[q+4:q+4+hsz]; k = 0
                if usize == 0xFFFFFFFF and k+8 <= len(d): usize = struct.unpack("<Q", d[k:k+8])[0]; k += 8
                if csize == 0xFFFFFFFF and k+8 <= len(d): csize = struct.unpack("<Q", d[k:k+8])[0]; k += 8
                if lho  == 0xFFFFFFFF and k+8 <= len(d): lho  = struct.unpack("<Q", d[k:k+8])[0]; k += 8
            q += 4 + hsz
        print(f"{lho}\t{csize}\t{usize}\t{method}\t{name}")
        p += 46 + nlen + elen + clen

main()
