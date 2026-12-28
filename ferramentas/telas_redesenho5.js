/* QUINTO LOTE: O MAPA ÚNICO.
 *
 * As abas mostram um assunto de cada vez. Esta é a outra metade: UM mapa
 * do lugar, com as áreas de cada risco pintadas e as características
 * ligadas ou desligadas por camada.
 *
 * O que muda de tipo de lugar para tipo de lugar não é o mapa -- é a
 * lista de camadas. Numa cidade de ladeira a camada é a rampa medida;
 * num distrito de barragem é a mancha da simulação; numa trilha é o
 * traçado e a curva de nível. O seletor em cima do mapa mostra isso: a
 * pessoa vê de que o lugar é feito antes mesmo de ligar uma camada.
 *
 * A legenda diz o que cada cor é, e a camada de mancha traz junto a
 * ressalva que a cor sozinha não carrega: ela é até onde UMA simulação
 * chegou, não uma linha entre perigo e salvação.
 */
"use strict";
const path = require("path");
const M = require("./molde_novo.js");
const B = require("./bichos.js");
const G = require("./mapa_novo.js");

const RAIZ = path.resolve(__dirname, "..");
const DEST = path.join(RAIZ, "site", "maquete", "telas-novas");
global.window = {};
require(path.join(RAIZ, "site", "maquete", "dados", "telas.js"));
const T = global.window.TELAS;
const C = M.C;
const virg = n => String(n).replace(".", ",");

/* O seletor de camadas, que é o mesmo componente nas três telas: fica
   POR CIMA do mapa, não embaixo -- quem olha um mapa quer mexer nele
   sem tirar os olhos dele. */
const CSSMAPA = `
  .mp{position:relative;border-radius:22px;overflow:hidden;
    border:3px solid #E9EFE9;margin-bottom:10px}
  .cam{position:absolute;left:8px;right:8px;top:8px;display:flex;gap:5px;
    overflow:hidden}
  .cam span{font-size:10.5px;font-weight:900;border-radius:11px;
    padding:5px 9px;display:flex;align-items:center;gap:5px;
    background:rgba(255,255,255,.93);color:${C.tinta2};
    box-shadow:0 2px 7px -3px rgba(20,61,43,.5);white-space:nowrap}
  .cam span.on{background:${C.tinta};color:#fff}
  .cam s{width:9px;height:9px;border-radius:50%;display:block}
  .lg{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
  .lg span{font-size:10.5px;font-weight:800;background:#fff;
    border:2px solid #E9EFE9;border-radius:11px;padding:3.5px 8px;
    display:flex;align-items:center;gap:5px}
  .lg s{width:11px;height:11px;border-radius:3px;display:block}
  .lg s.r{border-radius:50%}`;

const camadas = lista => `<div class="cam">${lista.map(
  ([nome, cor, ligada]) => `<span class="${ligada ? "on" : ""}">${
    cor ? `<s style="background:${cor}"></s>` : ""}${nome}</span>`).join("")}</div>`;

const legenda = lista => `<div class="lg">${lista.map(
  ([nome, cor, redonda]) => `<span><s class="${redonda ? "r" : ""}"
    style="background:${cor}"></s>${nome}</span>`).join("")}</div>`;

/* ------------------------------ 34. o mapa único: lugar com barragem */
function telaMapaBarragem() {
  const b = T.barragem;
  const m = b.margem;
  const pe = b.ponto_de_encontro || {};
  return M.tela({
    lugar: b.lugar,
    titulo: "Tudo num mapa s&oacute;",
    sub: `${b.municipio} &middot; ${b.barragens.length} barragens no raio`,
    aba: "mapa",
    css: CSSMAPA + `
      .mp{height:330px}
      .res{display:flex;gap:8px}
      .res div{flex:1;border-radius:16px;padding:10px 8px;text-align:center}
      .res b{display:block;font-size:17px;font-weight:900;line-height:1}
      .res span{display:block;font-size:9px;font-weight:800;margin-top:3px;
        line-height:1.15}
      .r1{background:#FFEDD5} .r1 b{color:#9A3412} .r1 span{color:#B45309}
      .r2{background:${C.verdeFundo}} .r2 b{color:#14532D} .r2 span{color:#2F6B45}
      .r3{background:#FEF9C3} .r3 b{color:#854D0E} .r3 span{color:#9A6B10}`,
    miolo: `
      <div class="mp">
        ${G.desenha("ap-barragens", {
          janela: { x: 40, y: 150, w: 310, h: 318 }, forcaMancha: .36 })}
        ${camadas([["mancha", G.CORMANCHA.doutor, true],
                   ["sirenes", C.amarelo, true],
                   ["encontro", C.verde, true],
                   ["ruas", null, false]])}
      </div>
      ${legenda([["at&eacute; onde a simula&ccedil;&atilde;o chegou", G.CORMANCHA.doutor],
                 ["sirene", C.amarelo, true],
                 ["ponto p&uacute;blico", C.verde, true]])}
      <div class="res">
        <div class="r1"><b>${b.barragens.length}</b><span>BARRAGENS</span></div>
        <div class="r2"><b>${m.metros} m</b><span>ACIMA DA MANCHA</span></div>
        <div class="r3"><b>${(b.sirene || {}).no_distrito || 13}</b>
          <span>SIRENES NO DISTRITO</span></div>
      </div>`,
  });
}

/* ---------------------------- 35. o mapa único: cidade de ladeira */
function telaMapaCidade() {
  const l = T.ladeiras;
  const s = T.socorro;
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "Tudo num mapa s&oacute;",
    sub: `${l.trechos} trechos medidos &middot; centro hist&oacute;rico`,
    aba: "mapa",
    css: CSSMAPA + `
      .mp{height:338px}
      .ct{margin-bottom:0}`,
    miolo: `
      <div class="mp">
        ${G.desenha("op-ladeiras", {
          janela: { x: 100, y: 150, w: 206, h: 206 }, pontosCidade: true,
          soPontos: ["praca", "turismo", "igreja"] })}
        ${camadas([["ladeira", C.laranja, true],
                   ["pontos", "#A78BFA", true],
                   ["postos", null, false],
                   ["chuva", null, false]])}
      </div>
      ${legenda([["at&eacute; 10%", C.verde], ["10 a 20%", C.laranja],
                 ["mais de 20%", "#EA580C"],
                 ["onde se situar", "#94A89C", true]])}
      <div class="ct azul"><div class="ic">${B.icone("cruz")}</div>
      <div class="tx">
        <div class="tt">${s.nome}</div>
        <div class="ds">A ${virg(s.km_em_linha_reta)} km em linha reta &mdash;
          e aqui a subida muda a conta.</div>
      </div></div>`,
  });
}

/* ------------------------- 36. o mapa único: praia, com o trecho */
function telaMapaPraia() {
  const t = T.tubarao;
  const p = T.postos;
  const maior = t.maior_sequencia_sem || {};
  return M.tela({
    lugar: t.praia,
    titulo: "Tudo num mapa s&oacute;",
    sub: `${t.municipio} &middot; ${t.anos_na_serie} anos de registro`,
    aba: "mapa",
    css: CSSMAPA + `
      .mp{height:300px;background:#EAF6FB}
      .res{display:flex;gap:8px;margin-bottom:10px}
      .res div{flex:1;border-radius:16px;padding:10px 8px;text-align:center}
      .res b{display:block;font-size:18px;font-weight:900;line-height:1}
      .res span{display:block;font-size:9px;font-weight:800;margin-top:3px;
        line-height:1.15}
      .r1{background:${C.verdeFundo}} .r1 b{color:#14532D} .r1 span{color:#2F6B45}
      .r2{background:#FFEDD5} .r2 b{color:#9A3412} .r2 span{color:#B45309}
      .r3{background:${C.azulFundo}} .r3 b{color:#075985} .r3 span{color:#0C6E9B}`,
    miolo: `
      <div class="mp">
        <svg viewBox="0 0 310 300" width="100%" height="100%"
          preserveAspectRatio="xMidYMid slice" style="display:block">
          <rect width="310" height="300" fill="#EAF6FB"/>
          <path d="M0 0 H128 Q118 70 122 150 Q126 230 112 300 H0 Z"
            fill="#F6F0E2"/>
          <path d="M128 0 Q118 70 122 150 Q126 230 112 300"
            stroke="#E4D9BF" stroke-width="3" fill="none"/>
          <path d="M150 0 Q140 70 144 150 Q148 230 134 300"
            stroke="#BFE3F2" stroke-width="2" fill="none" opacity=".9"/>
          <path d="M128 36 Q120 100 123 164 L145 164 Q142 100 150 36 Z"
            fill="${C.vermelho}" opacity=".3"/>
          <path d="M128 36 Q120 100 123 164" stroke="${C.vermelho}"
            stroke-width="3" fill="none"/>
          <text x="186" y="104" font-size="12" font-weight="900"
            fill="#9F1239" font-family="Nunito,sans-serif"
            stroke="#EAF6FB" stroke-width="3.4" paint-order="stroke"
            >trecho com registro</text>
          ${[[66, 62, "posto"], [78, 196, "posto"], [58, 262, "cruz"]]
            .map(([x, y, ic]) => `<g transform="translate(${x} ${y})">
              <circle r="12.5" fill="${C.verde}" stroke="#fff" stroke-width="2.6"/>
              ${B.icone(ic).replace('width="25" height="25"',
                'x="-8.5" y="-8.5" width="17" height="17"')}
            </g>`).join("")}
          <g transform="translate(96 142)">
            <circle r="17" fill="${C.azul}" fill-opacity=".22"/>
            <circle r="8" fill="${C.azul}" stroke="#fff" stroke-width="3"/>
            <rect x="-24" y="12" width="48" height="17" rx="8.5" fill="#fff"
              opacity=".95"/>
            <text x="0" y="24" text-anchor="middle" font-size="11"
              font-weight="900" fill="${C.tinta}"
              font-family="Nunito,sans-serif">voc&#234;</text>
          </g>
        </svg>
        ${camadas([["trecho", C.vermelho, true],
                   ["sa&uacute;de", C.verde, true],
                   ["mar&eacute;", null, false]])}
      </div>
      ${legenda([["trecho com registro", C.vermelho],
                 ["posto de sa&uacute;de", C.verde, true],
                 ["areia", "#F6F0E2"]])}
      <div class="res">
        <div class="r1"><b>${t.anos_sem_incidente.length}</b>
          <span>ANOS SEM NENHUM CASO</span></div>
        <div class="r2"><b>${t.total}</b><span>EM ${t.anos_na_serie} ANOS</span></div>
        <div class="r3"><b>${p.total}</b><span>UNIDADES NO BAIRRO</span></div>
      </div>` +
      M.fala(`A faixa vermelha &eacute; <u>onde h&aacute; registro</u>, ` +
        `n&atilde;o o mar inteiro. ${maior.anos ? maior.anos + " anos seguidos sem caso, de " +
        maior.de + " a " + maior.ate + "." : ""}`, "normal"),
  });
}

/* ------------------------ 37. o mapa único: trilha, com a curva */
function telaMapaTrilhaTudo() {
  const t = T.trilha;
  const s = T.socorro;
  return M.tela({
    lugar: "Pico do Itacolomi",
    titulo: "Tudo num mapa s&oacute;",
    sub: `+${t.subida_m} m de subida &middot; sa&iacute;da at&eacute; 11h`,
    aba: "mapa",
    css: CSSMAPA + `
      .mp{height:300px}
      .av{background:#FEF3C7;border-radius:17px;padding:11px 13px;
        display:flex;gap:10px;align-items:center;margin-bottom:9px}
      .av .ic{flex:0 0 auto;width:30px;height:30px;border-radius:10px;
        background:${C.amarelo};display:grid;place-items:center}
      .av b{display:block;font-size:13.5px;font-weight:900;color:#78350F;
        line-height:1.2}
      .av p{font-size:11.5px;font-weight:700;color:#854D0E;line-height:1.25;
        margin-top:2px}`,
    miolo: `
      <div class="mp">
        ${G.desenha("itacolomi-trilha", {
          trilha: t.trilha, voce: false,
          janela: { x: 52, y: 0, w: 286, h: 230 } })}
        ${camadas([["trilha", C.vermelho, true],
                   ["relevo", "#C9B998", true],
                   ["parque", C.verdeEscuro, true],
                   ["soro", null, false]])}
      </div>
      ${legenda([["o tra&ccedil;ado", C.vermelho],
                 ["curva de n&iacute;vel", "#C9B998"],
                 ["limite do parque", C.verdeEscuro],
                 ["mirante", C.amarelo, true]])}
      <div class="av"><div class="ic">${B.icone("bota")}</div>
        <div><b>${t.publicado_km ? virg(t.publicado_km) + " km publicados pelo IEF" : "Percurso"}</b>
          <p>${t.lacuna}</p></div></div>
      <div class="av" style="background:${C.verdeFundo}">
        <div class="ic" style="background:${C.verde}">${B.icone("cruz")}</div>
        <div><b>Soro a ${virg(s.km_em_linha_reta)} km</b>
          <p>${s.nome}, a mais pr&oacute;xima com os 6 soros.</p></div></div>`,
  });
}

(async () => {
  const telas = [
    ["n34-mapa-barragem", telaMapaBarragem()],
    ["n35-mapa-cidade", telaMapaCidade()],
    ["n36-mapa-praia", telaMapaPraia()],
    ["n37-mapa-trilha-tudo", telaMapaTrilhaTudo()],
  ];
  console.log("quinto lote -- o mapa unico:");
  await M.fotografa(telas, DEST);
})();
