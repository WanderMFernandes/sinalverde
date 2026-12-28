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
/* O guia e os ícones vão junto. A porta do site mostra o guia falando,
   e sem isto a página buscava window.BICHOS_GUIA, não achava, e o balão
   ficava com um buraco no lugar do bicho -- em silêncio, que é o pior
   jeito de uma página quebrar. */
const guia = {};
for (const [pose, f] of Object.entries(B.guia)) guia[pose] = f();
const icones = {};
for (const nome of B.nomesDosIcones ? B.nomesDosIcones() : [])
  icones[nome] = B.icone(nome);

const alvo = path.join(RAIZ, "site", "maquete", "dados", "bichos.js");
fs.writeFileSync(alvo,
  "/* Gerado por ferramentas/gera_bichos_js.js. Nao edite. */\n" +
  "window.BICHOS_SELOS = " + JSON.stringify(saida) + ";\n" +
  "window.BICHOS_GUIA = " + JSON.stringify(guia) + ";\n" +
  "window.BICHOS_ICONES = " + JSON.stringify(icones) + ";\n");
console.log("gravado: " + path.relative(RAIZ, alvo) + "  " +
  Math.round(fs.statSync(alvo).size / 1024) + " KB  " +
  Object.keys(saida).length + " bichos, " +
  Object.keys(guia).length + " poses do guia, " +
  Object.keys(icones).length + " icones");
