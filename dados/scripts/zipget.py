#!/usr/bin/env python3
"""Baixa UM arquivo de dentro de um ZIP remoto, por HTTP Range.
Uso: zipget.py <url> <offset_local_header> <csize> <method> <destino>
So lida com method 0 (stored) e 8 (deflate).
"""
import struct, subprocess, sys, zlib

def fetch(url, start, end):
    p = subprocess.run(["curl","-sS","--max-time","300","-r",f"{start}-{end}",url],
                       capture_output=True)
    if p.returncode != 0:
        raise SystemExit("curl: " + p.stderr.decode()[:300])
    return p.stdout

url, lho, csize, method, dest = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
hdr = fetch(url, lho, lho + 29)
if hdr[:4] != b"PK\x03\x04":
    raise SystemExit("local header invalido")
nlen, elen = struct.unpack("<HH", hdr[26:30])
start = lho + 30 + nlen + elen
data = fetch(url, start, start + csize - 1)
if len(data) != csize:
    raise SystemExit(f"esperado {csize} bytes, veio {len(data)}")
if method == 8:
    data = zlib.decompress(data, -15)
elif method != 0:
    raise SystemExit(f"metodo {method} nao suportado")
open(dest, "wb").write(data)
print(f"{dest}  {len(data)/1048576:.2f} MB")
