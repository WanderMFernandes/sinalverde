/* Gera site/maquete/dados/bichos.js: os mesmos bichos que desenham as
   telas, servidos para a página do redesenho. Uma fonte só -- se um bicho
   mudar em ferramentas/bichos.js, muda nos dois lugares. */
"use strict";
const fs = require("fs"), path = require("path");
const B = require("./bichos.js");
const RAIZ = path.resolve(__dirname, "..");
const saida = {};
for (const [lugar, s] of Object.entries(B.selos))
  saida[lugar] = { pais: s.pais, bicho: s.bicho, svg: s.f() };
const alvo = path.join(RAIZ, "site", "maquete", "dados", "bichos.js");
fs.writeFileSync(alvo,
  "/* Gerado por ferramentas/gera_bichos_js.js. Nao edite. */\n" +
  "window.BICHOS_SELOS = " + JSON.stringify(saida) + ";\n");
console.log("gravado: " + path.relative(RAIZ, alvo) + "  " +
  Math.round(fs.statSync(alvo).size / 1024) + " KB  " +
  Object.keys(saida).length + " bichos");
