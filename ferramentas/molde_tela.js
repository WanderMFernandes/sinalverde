/* O MOLDE DE UMA TELA DA MAQUETE.
 *
 * As 27 telas existentes são PNGs de 780x1688 (390x844 a 2x, um iPhone) e
 * nasceram sem HTML guardado: cada uma foi desenhada e fotografada, e o
 * molde ficou só na cabeça de quem desenhou. Isso impede de fazer a
 * vigésima oitava sem redesenhar a moldura inteira.
 *
 * Este arquivo é a moldura, uma vez: barra de status, cabeçalho com o
 * lugar, título, e a barra de abas embaixo. Quem escreve uma tela nova
 * escreve só o MIOLO.
 *
 * A regra que vale aqui é a mesma das outras: NENHUM NÚMERO DIGITADO.
 * Quem chama passa os números já lidos do banco.
 */
"use strict";
const fs = require("fs");
const path = require("path");

const RAIZ = path.resolve(__dirname, "..");
const BASE = path.join(RAIZ, "site", "maquete", "base.css");

/* As quatro abas de baixo, iguais em toda tela. */
const ABAS = [
  ["lugar", "O lugar", "M4 11 L12 4 L20 11 V20 H4 Z"],
  ["mapa", "Mapa", "M3 6 L9 3 L15 6 L21 3 V18 L15 21 L9 18 L3 21 Z M9 3 V18 M15 6 V21"],
  ["manuais", "Manuais", "M6 3 H18 V21 L12 17 L6 21 Z"],
  ["sos", "Emergência", "M5 3 H19 V21 H5 Z M8 8 H16 M8 12 H16 M8 16 H13"],
];

function icone(d, cor) {
  return '<svg viewBox="0 0 24 24" fill="none" stroke="' + cor +
    '" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' +
    '<path d="' + d + '"/></svg>';
}

/* O HTML completo de uma tela.
 *   lugar   — o que vai ao lado da seta de voltar
 *   titulo  — a linha grande
 *   sub     — uma linha abaixo do título, ou ""
 *   miolo   — o HTML do conteúdo
 *   aba     — qual das quatro fica acesa
 *   css     — estilo extra do miolo
 */
function tela({ lugar, titulo, sub, miolo, aba = "lugar", css = "" }) {
  const estilo = fs.readFileSync(BASE, "utf8");
  return `<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<style>
${estilo}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:390px;height:844px;overflow:hidden}
body{font-family:var(--body);color:var(--ink);background:#111;
  display:flex;align-items:center;justify-content:center}
.fone{width:390px;height:844px;background:var(--bg);border-radius:0;
  display:flex;flex-direction:column;overflow:hidden;position:relative}
.status{display:flex;justify-content:space-between;align-items:center;
  padding:14px 22px 6px;font-family:var(--display);font-size:15px;
  font-weight:700;color:var(--ink);flex:0 0 auto}
.status .ilha{width:84px;height:26px;background:#143D2B;border-radius:14px;
  position:absolute;left:50%;transform:translateX(-50%);top:11px}
.status .dir{display:flex;gap:5px;align-items:center}
.status .dir svg{display:block}
.cab{padding:10px 22px 0;flex:0 0 auto}
.volta{display:flex;align-items:center;gap:6px;color:var(--verde);
  font-size:15px;font-family:var(--display);margin-bottom:7px}
.volta svg{width:13px;height:13px}
h1{font-family:var(--display);font-size:27px;line-height:1.1;
  letter-spacing:-.025em;color:var(--verde-escuro)}
.sub{font-size:14.5px;color:var(--ink-2);margin-top:5px;line-height:1.35}
.miolo{flex:1 1 auto;overflow:hidden;padding:14px 0 0}
.abas{flex:0 0 auto;display:flex;border-top:1px solid var(--rule);
  background:#fff;padding:8px 0 20px}
.abas div{flex:1;text-align:center;font-size:10.5px;color:var(--ink-3);
  font-family:var(--display)}
.abas div svg{width:21px;height:21px;margin:0 auto 3px;display:block}
.abas div.on{color:var(--verde)}
${css}
</style></head><body>
<div class="fone">
  <div class="status"><span>9:41</span><div class="ilha"></div>
    <div class="dir">
      <svg width="17" height="11" viewBox="0 0 17 11"><g fill="#143D2B">
        <rect x="0" y="7" width="3" height="4" rx="1"/>
        <rect x="4.5" y="5" width="3" height="6" rx="1"/>
        <rect x="9" y="2.5" width="3" height="8.5" rx="1"/>
        <rect x="13.5" y="0" width="3" height="11" rx="1"/></g></svg>
      <svg width="25" height="12" viewBox="0 0 25 12">
        <rect x="0.6" y="0.6" width="21" height="10.8" rx="3" fill="none"
          stroke="#143D2B" stroke-opacity=".4"/>
        <rect x="2.2" y="2.2" width="17" height="7.6" rx="1.6" fill="#143D2B"/>
        <path d="M23 4.2v3.6" stroke="#143D2B" stroke-opacity=".4"
          stroke-width="1.6" stroke-linecap="round"/></svg>
    </div></div>
  <div class="cab">
    <div class="volta"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
      stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M15 4 L7 12 L15 20"/></svg>${lugar}</div>
    <h1>${titulo}</h1>
    ${sub ? '<p class="sub">' + sub + "</p>" : ""}
  </div>
  <div class="miolo">${miolo}</div>
  <div class="abas">${ABAS.map(([id, nome, d]) =>
    '<div class="' + (id === aba ? "on" : "") + '">' +
    icone(d, id === aba ? "#1B7A43" : "#8AA092") + nome + "</div>").join("")}</div>
</div></body></html>`;
}

/* Fotografa as telas: 390x844 a 2x = 780x1688, igual às 27 existentes. */
async function fotografa(telas, destino) {
  const { chromium } = require("playwright");
  const b = await chromium.launch();
  const feitas = [];
  for (const [arquivo, html] of telas) {
    const p = await b.newPage({
      viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    const erros = [];
    p.on("pageerror", e => erros.push(e.message));
    await p.setContent(html, { waitUntil: "networkidle" });
    await p.waitForTimeout(220);
    const alvo = path.join(destino, arquivo);
    await p.locator(".fone").screenshot({ path: alvo });
    const { width, height } = require("fs").statSync(alvo);
    feitas.push([arquivo, erros]);
    if (erros.length) console.log("  ERRO em " + arquivo + ": " + erros[0]);
    await p.close();
  }
  await b.close();
  return feitas;
}

module.exports = { tela, fotografa };
