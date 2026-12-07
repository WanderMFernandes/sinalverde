#!/usr/bin/env bash
# Roda a bateria toda. Pede Chromium via Playwright, ja instalado no ambiente.
#
#   ./testes/roda.sh            tudo
#   node testes/testa_zoom.js   um so
#
# Antes de rodar testa_pendrive e testa_aviso, reconstrua o arquivo unico:
#   python3 -I dados/arquivo_unico.py
set -u
cd "$(dirname "$0")"
falhou=0
for t in testa_*.js; do
  printf '\n\033[1m===== %s\033[0m\n' "$t"
  if node "$t"; then :; else falhou=1; printf '\033[31m^^ %s FALHOU\033[0m\n' "$t"; fi
done
echo
if [ $falhou -eq 0 ]; then echo "tudo passou"; else echo "HOUVE FALHA"; fi
exit $falhou
