/* O MOLDE DAS TELAS DO REDESENHO.
 *
 * O molde antigo (molde_tela.js) continua valendo para as 30 telas que já
 * existem. Este é o novo, e a diferença não é de enfeite:
 *
 *   antigo                         novo
 *   ---------------------------    ---------------------------------
 *   marca #B45309, sóbrio          marca #F59E0B, de app
 *   cartão branco com borda fina   cartão com fundo de cor e sem borda
 *   ícone pequeno de traço         ícone grande, redondo, com fundo
 *   texto explicando               bicho dizendo
 *   tudo com o mesmo peso          uma coisa grande por tela
 *
 * E A REGRA QUE NÃO MUDA: o tom brinca, o dado não. Todo número continua
 * vindo do banco com fonte e data, "seguro" continua proibido, e a tela
 * de emergência tem um molde PRÓPRIO, severo (ver `telaSeria`), porque
 * nos docs está escrito que barragem não carrega jogo.
 *
 * Tudo em viewport de 390x844 (um iPhone), fotografado a 2x.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const B = require("./bichos.js");

const RAIZ = path.resolve(__dirname, "..");
/* A fonte vai EMBUTIDA em base64, e isso não é exagero: com
   url("file://...") dentro de page.setContent() o Chromium não busca o
   arquivo -- a página tem base about:blank e o pedido é recusado em
   silêncio. As primeiras telas saíram todas na fonte do sistema e
   pareciam certas, porque o fallback também é sem serifa. Só apareceu
   num teste que punha Nunito e Inter lado a lado. */
const FONTE = path.join(RAIZ, "site", "fontes", "nunito.woff2");
const FONTE_B64 = fs.readFileSync(FONTE).toString("base64");

const C = B.C;

/* As quatro abas. Mesmas de sempre, redesenhadas: cheias, não de traço. */
const ABAS = [
  ["lugar", "Lugar", "M4 11 L12 4 L20 11 V20 H4 Z"],
  ["mapa", "Mapa", "M3 6 L9 3 L15 6 L21 3 V18 L15 21 L9 18 L3 21 Z"],
  ["bichos", "Bichos", "M12 3 L14.5 9 L21 9.5 L16 14 L17.5 20.5 L12 17 L6.5 20.5 L8 14 L3 9.5 L9.5 9 Z"],
  ["sos", "SOS", "M12 2 L22 20 H2 Z"],
];

const CSS = `
/* A faixa da viagem. Ambar cheio com a tinta escura por cima (6,69:1):
   e um estado do app, nao um aviso, entao nao usa o vermelho nem o
   azul, que tem significado proprio. */
.vg{display:flex;align-items:center;gap:7px;background:${C.marca};
  padding:7px 17px 7px 16px;color:${C.sobreMarca}}
.vg svg{flex:0 0 auto;opacity:.8}
.vg b{font-size:12.5px;font-weight:900;letter-spacing:.01em}
.vg i{font-style:normal;font-size:12px;font-weight:800;opacity:.78;
  margin-left:auto}

@font-face{font-family:Nunito;
  src:url(data:font/woff2;base64,${FONTE_B64}) format("woff2");
  font-weight:200 1000; font-display:block}
*{box-sizing:border-box;margin:0;padding:0}
body{margin:0;background:#FCD34D;display:flex;align-items:center;
  justify-content:center;height:844px;
  font-family:Nunito,system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.fone{width:390px;height:844px;background:#FFFDF8;position:relative;
  overflow:hidden;display:flex;flex-direction:column;color:${C.tinta}}

/* barra de status */
.st{height:50px;flex:0 0 auto;display:flex;align-items:center;
  justify-content:space-between;padding:0 26px;font-size:15px;
  font-weight:800;position:relative;z-index:3}
.st .ilha{position:absolute;left:50%;transform:translateX(-50%);top:9px;
  width:104px;height:30px;background:#0F172A;border-radius:16px}
.st .dir{display:flex;gap:5px;align-items:center}
.st .dir i{display:block;width:3.5px;border-radius:2px;background:${C.tinta}}
.st .bat{width:23px;height:12px;border:2px solid ${C.tinta};border-radius:4px;
  position:relative}
.st .bat::after{content:"";position:absolute;inset:1.5px;border-radius:2px;
  background:${C.tinta}}

/* cabeçalho */
.cab{flex:0 0 auto;padding:4px 22px 12px}
.volta{display:flex;align-items:center;gap:7px;font-size:14.5px;
  font-weight:800;color:${C.tinta2};margin-bottom:10px}
.volta b{font-size:18px;line-height:1}
h1{font-size:30px;font-weight:900;line-height:1.05;letter-spacing:-.02em}
.sub{font-size:15px;font-weight:600;color:${C.tinta2};margin-top:5px;
  line-height:1.3}

/* miolo */
.mi{flex:1;overflow:hidden;padding:0 22px 8px;display:flex;
  flex-direction:column}

/* o balão do guia: o jeito do app falar */
.fala{display:flex;gap:11px;align-items:flex-end;margin:4px 0 16px}
.fala .bicho{width:72px;height:72px;flex:0 0 auto}
.fala .bicho svg{width:100%;height:100%;display:block}
.fala .b{flex:1;background:#fff;border:3px solid #E9EFE9;border-radius:20px;
  border-bottom-left-radius:5px;padding:12px 15px;font-size:15.5px;
  font-weight:700;line-height:1.32;position:relative}
.fala .b u{text-decoration:none;color:${C.marcaEsc};font-weight:900}

/* cartões coloridos */
.ct{border-radius:22px;padding:15px 16px;margin-bottom:11px;
  display:flex;gap:13px;align-items:flex-start}
.ct .ic{width:46px;height:46px;border-radius:15px;flex:0 0 auto;
  display:grid;place-items:center;font-size:25px}
.ct .tx{flex:1;min-width:0}
.ct .tt{font-size:16.5px;font-weight:900;line-height:1.2}
.ct .ds{font-size:14px;font-weight:600;line-height:1.35;margin-top:3px}
.ct .fo{font-size:11px;font-weight:700;margin-top:7px;opacity:.62}
.ct.marca{background:${C.marcaFundo}} .ct.marca .ic{background:${C.marca}}
.ct.marca .tt{color:#78350F} .ct.marca .ds{color:#92400E}
.ct.azul{background:${C.azulFundo}} .ct.azul .ic{background:${C.azul}}
.ct.azul .tt{color:#075985} .ct.azul .ds{color:#0C6E9B}
.ct.amarelo{background:#FEF9C3} .ct.amarelo .ic{background:${C.amarelo}}
.ct.amarelo .tt{color:#854D0E} .ct.amarelo .ds{color:#9A6B10}
.ct.laranja{background:#FFEDD5} .ct.laranja .ic{background:${C.laranja}}
.ct.laranja .tt{color:#9A3412} .ct.laranja .ds{color:#B45309}
.ct.roxo{background:#F3E8FF} .ct.roxo .ic{background:${C.roxo}}
.ct.roxo .tt{color:#6B21A8} .ct.roxo .ds{color:#7E22CE}

/* a barra "o que você já viu daqui" */
.barra{background:#fff;border:3px solid #E9EFE9;border-radius:20px;
  padding:14px 16px;margin-bottom:12px}
.barra .top{display:flex;justify-content:space-between;align-items:baseline;
  margin-bottom:9px}
.barra .top b{font-size:15px;font-weight:900}
.barra .top span{font-size:13px;font-weight:800;color:${C.marcaEsc}}
.barra .tr{height:14px;border-radius:7px;background:#E9EFE9;overflow:hidden;
  display:flex}
.barra .tr i{display:block;height:100%}
.barra .leg{display:flex;gap:12px;margin-top:9px;font-size:11.5px;
  font-weight:700;color:${C.tinta2}}
.barra .leg span{display:flex;align-items:center;gap:4px}
.barra .leg s{width:9px;height:9px;border-radius:3px;display:block}

/* botão grande, com a base grossa que dá o toque de jogo */
.bt{display:block;width:100%;border:0;border-radius:18px;
  background:${C.marca};box-shadow:0 5px 0 #B45309;color:${C.sobreMarca};
  font-family:inherit;font-size:16.5px;font-weight:900;padding:15px;
  text-align:center;letter-spacing:.01em;margin-top:4px}
.bt.azul{background:${C.azul};box-shadow:0 5px 0 #0284C7}

/* abas */
.ab{flex:0 0 auto;height:76px;border-top:3px solid #EFF4EF;background:#fff;
  display:flex;align-items:flex-start;padding-top:11px}
.ab a{flex:1;text-align:center;text-decoration:none}
.ab svg{width:25px;height:25px;display:block;margin:0 auto 3px}
.ab span{font-size:10.5px;font-weight:800;color:${C.tinta3}}
.ab .on span{color:${C.marcaEsc}}

/* -------- o molde SEVERO, para a emergência. Tudo muda de propósito. */
.fone.serio{background:#FFF8F8}
.fone.serio .cab{padding-top:10px}
.fone.serio h1{font-size:33px;line-height:1.02}
.fone.serio .ab{border-top-color:#F6DADA}
/* o miolo da tela séria fica no meio: sobrava meia tela em branco, e tela
   vazia num aviso de emergência parece erro, não calma */
.fone.serio .mi{justify-content:center}
.fone.serio .ab .on span{color:#B91C1C}
.ct .ic svg{display:block}
`;

/* Uma tela comum, do app alegre. */
function tela(o) {
  const abas = ABAS.map(([k, rot, d]) =>
    `<a class="${o.aba === k ? "on" : ""}">` +
    `<svg viewBox="0 0 24 24"><path d="${d}" fill="${
      o.aba === k ? (o.serio ? "#B91C1C" : C.marcaEsc) : C.tinta3}"/></svg>` +
    `<span>${rot}</span></a>`).join("");
  return `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<style>${CSS}${o.css || ""}</style></head><body><div class="fone${
    o.serio ? " serio" : ""}">
  <div class="st"><span>9:41</span><div class="ilha"></div>
    <div class="dir"><i style="height:6px"></i><i style="height:9px"></i>
      <i style="height:12px"></i><i style="height:15px"></i>
      <div class="bat"></div></div></div>
  ${o.viagem ? `<div class="vg">
    <svg viewBox="0 0 24 24" width="13" height="13"><path d="M21 16v-2l-8-5V3.5
      a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19
      v-5.5z" fill="${C.sobreMarca}"/></svg>
    <b>${o.viagem.destino}</b><i>${o.viagem.quando}</i></div>` : ""}
  <div class="cab">
    ${o.lugar ? `<div class="volta"><b>&#8249;</b>${o.lugar}</div>` : ""}
    <h1>${o.titulo}</h1>
    ${o.sub ? `<div class="sub">${o.sub}</div>` : ""}
  </div>
  <div class="mi">${o.miolo}</div>
  <div class="ab">${abas}</div>
</div></body></html>`;
}

/* O balão de fala do guia. */
function fala(texto, pose) {
  return `<div class="fala"><div class="bicho">${
    B.guia[pose || "normal"]()}</div><div class="b">${texto}</div></div>`;
}

async function fotografa(telas, destino) {
  const { chromium } = require("playwright");
  fs.mkdirSync(destino, { recursive: true });
  const b = await chromium.launch();
  for (const [arquivo, html] of telas) {
    const p = await b.newPage({ viewport: { width: 390, height: 844 },
      deviceScaleFactor: 2 });
    await p.setContent(html, { waitUntil: "networkidle" });
    await p.waitForTimeout(250);
    const alvo = path.join(destino, arquivo + ".png");
    await p.locator(".fone").screenshot({ path: alvo });
    console.log("  " + arquivo + ".png  " +
      Math.round(fs.statSync(alvo).size / 1024) + " KB");
    await p.close();
  }
  await b.close();
}

module.exports = { tela, fala, fotografa, C, B };
