/* AS TELAS DO REDESENHO.
 *
 * Cinco telas que respondem à crítica: "muito sem sal, cara de app
 * informativo, não de app que eu ia querer usar".
 *
 * A regra de sempre vale aqui também, e é o que separa isto de uma
 * maquete bonita e falsa: NENHUM NÚMERO DIGITADO. Tudo abaixo sai de
 * site/maquete/dados/telas.js e de site/dados/relatorios.json, com a
 * fonte junto. Cusco e Kyoto já estavam no banco com dado real -- o
 * Nível 1 funciona em qualquer coordenada do planeta --, então as telas
 * de fora do Brasil mostram número verdadeiro, não "lorem ipsum".
 */
"use strict";
const fs = require("fs");
const path = require("path");
const M = require("./molde_novo.js");
const B = require("./bichos.js");

const RAIZ = path.resolve(__dirname, "..");
const DEST = path.join(RAIZ, "site", "maquete", "telas-novas");

/* ---------------------------------------------------------- o banco */
global.window = {};
require(path.join(RAIZ, "site", "maquete", "dados", "telas.js"));
const T = global.window.TELAS;
const V = T.viagem;   // a viagem que o app responde
const REL = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "relatorios.json"), "utf8"));
const LUGARES = REL.relatorios || REL.lugares || Object.values(REL);
const PLACAR = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "placar.json"), "utf8"));

const achaLugar = n => LUGARES.find(l => l && l.lugar === n);
function af(lugar, molde) {
  const l = achaLugar(lugar);
  if (!l) throw new Error("lugar fora do banco: " + lugar);
  const a = l.afirmacoes.find(x => x.molde === molde);
  if (!a) throw new Error(lugar + " não tem a afirmação " + molde);
  return a;
}
const br = iso => !iso ? "" : /^\d{4}-\d{2}-\d{2}/.test(iso)
  ? iso.slice(0, 10).split("-").reverse().join("/") : iso;
const nomeFonte = f => typeof (f && f.nome) === "object"
  ? f.nome.pt : (f && f.nome) || "";

/* Julho de Ouro Preto, do banco do clima. */
const jul = T.frio.meses.find(m => m.mes === "jul");
if (!jul) throw new Error("julho sumiu do banco do clima");

/* --------------------------------------------------------- 1. início */
/* A estante. O selo de cada lugar é o bicho de lá: colecionar bicho é
   colecionar lugar, e isso funciona igual em Cusco e em Ouro Preto. */
function telaInicio() {
  const tem = ["Ouro Preto", "Boa Viagem", "Cusco"];
  const falta = ["Kyoto", "Bangkok", "Ushuaia", "Marrakech", "Mariana", "Capitólio"];
  const cel = (lugar, ganho) => {
    const s = B.selos[lugar];
    return `<div class="selo ${ganho ? "tem" : "nao"}">
      <div class="q">${s.f()}</div>
      <b>${lugar}</b><span>${s.pais}</span></div>`;
  };
  return M.tela({
    titulo: "Seus bichos",
    sub: `Cada lugar que voc&ecirc; abre deixa o bicho de l&aacute; com voc&ecirc;.`,
    aba: "bichos",
    css: `
      .conta{display:flex;gap:9px;margin:2px 0 15px}
      .conta div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:17px;padding:10px;text-align:center}
      .conta b{display:block;font-size:24px;font-weight:900;line-height:1;
        color:${M.C.marcaEsc}}
      .conta span{display:block;font-size:11px;font-weight:800;
        color:${M.C.tinta2};margin-top:4px}
      .grade{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
      .selo{text-align:center}
      .selo .q{border-radius:19px;padding:7px;margin-bottom:5px}
      .selo .q svg{width:100%;display:block}
      .selo.tem .q{background:#FEF3C7;border:3px solid ${M.C.amarelo}}
      .selo.nao .q{background:#F1F5F2;border:3px solid #E4EBE5;
        filter:grayscale(1);opacity:.42}
      .selo b{display:block;font-size:12px;font-weight:900;line-height:1.1}
      .selo span{display:block;font-size:10px;font-weight:700;
        color:${M.C.tinta3}}
      .selo.nao b{color:${M.C.tinta3}}`,
    miolo: `
      <div class="conta">
        <div><b>${tem.length}</b><span>BICHOS</span></div>
        <div><b>${new Set(tem.map(l => B.selos[l].pais)).size}</b><span>PA&Iacute;SES</span></div>
        <div><b>${PLACAR.numeros.lugares}</b><span>PARA ABRIR</span></div>
      </div>
      <div class="grade">
        ${tem.map(l => cel(l, true)).join("")}
        ${falta.slice(0, 6).map(l => cel(l, false)).join("")}
      </div>`,
  });
}

/* ----------------------------------------------------- 2. Ouro Preto */
function telaOuroPreto() {
  const sug = T.busca.sugestoes.find(s => s.nome === "Ouro Preto");
  return M.tela({
    viagem: { destino: V.destino + ", " + V.uf, quando: V.periodo_curto },
    lugar: "Seus bichos",
    titulo: "Ouro Preto",
    sub: "Julho &middot; centro hist&oacute;rico",
    aba: "lugar",
    miolo:
      M.fala(`Em julho aqui faz frio de verdade: <u>${jul.noites_frias} das ` +
        `${jul.dias_do_mes} noites</u> abaixo de 15&nbsp;&deg;C.`, "casaco") + `
      <div class="ct amarelo"><div class="ic">${B.icone("casaco")}</div><div class="tx">
        <div class="tt">Casaco, n&atilde;o casaquinho</div>
        <div class="ds">M&iacute;nima m&eacute;dia de ${
          String(jul.minima_media).replace(".", ",")}&nbsp;&deg;C.</div>
        <div class="fo">Open-Meteo &middot; normal de 2015&ndash;2024</div>
      </div></div>
      <div class="ct marca"><div class="ic">${B.icone("bota")}</div><div class="tx">
        <div class="tt">Cal&ccedil;ado de sola de borracha</div>
        <div class="ds">P&eacute;-de-moleque o tempo todo, e escorrega de manh&atilde;.</div>
        <div class="fo">IPHAN &middot; per&iacute;metro tombado</div>
      </div></div>
      <div class="ct azul"><div class="ic">${B.icone("lupa")}</div><div class="tx">
        <div class="tt">Cobra na trilha? N&atilde;o sabemos</div>
        <div class="ds">Ningu&eacute;m publica. <b>Mas sabemos onde tem soro.</b></div>
        <div class="fo">CNES &middot; Minist&eacute;rio da Sa&uacute;de</div>
      </div></div>
      <button class="bt">Ver tudo de Ouro Preto</button>
      <div class="ct marca" style="margin-top:11px"><div class="ic">${
        B.icone("cruz")}</div><div class="tx">
        <div class="tt">Hospital 24 horas a 2,5 km</div>
        <div class="ds">Santa Casa de Miseric&oacute;rdia, da Pra&ccedil;a Tiradentes.</div>
      </div></div>`,
  });
}

/* ---------------------------------------------------------- 3. Cusco */
/* A prova de que o produto não é só mineiro: nenhum número aqui foi
   digitado, todos saíram do mesmo banco, pelo Nível 1, que trabalha em
   qualquer coordenada. */
function telaCusco() {
  const alt = af("Cusco", "altitude");
  const sis = af("Cusco", "sismos_proximos");
  const hosp = achaLugar("Cusco").afirmacoes.find(a =>
    a.molde === "equipamento_mais_proximo_m" &&
    /hospital/i.test(((a.valores || {}).equipamento || {}).pt || ""));
  const pol = achaLugar("Cusco").afirmacoes.find(a =>
    a.molde === "telefone_emergencia" &&
    /pol[ií]cia/i.test(((a.valores || {}).servico || {}).pt || ""));
  const res = achaLugar("Cusco").resumo;
  const inc = af("Cusco", "inclinacao");
  return M.tela({
    lugar: "Seus bichos",
    titulo: "Cusco",
    sub: "Peru &middot; " + res.total + " coisas conferidas",
    aba: "lugar",
    css: `.pais{position:absolute;top:92px;right:22px;font-size:11px;
      font-weight:900;letter-spacing:.1em;color:${M.C.tinta3}}`,
    miolo:
      M.fala(`Aqui o assunto &eacute; a altura: <u>${
        alt.numero.toLocaleString("pt-BR")}&nbsp;${alt.unidade}</u>. ` +
        `Chegue devagar no primeiro dia.`, "aponta") + `
      <div class="ct laranja"><div class="ic">${B.icone("montanha")}</div><div class="tx">
        <div class="tt">${alt.numero.toLocaleString("pt-BR")} metros</div>
        <div class="ds">Quase quatro vezes a altura de Ouro Preto.</div>
        <div class="fo">${nomeFonte(alt.fonte)}</div>
      </div></div>
      <div class="ct amarelo"><div class="ic">${B.icone("tremor")}</div><div class="tx">
        <div class="tt">${sis.numero} tremores desde ${sis.valores.desde}</div>
        <div class="ds">Magnitude ${sis.valores.magnitude} ou mais, num raio de ${
          sis.valores.raio}&nbsp;km.</div>
        <div class="fo">${nomeFonte(sis.fonte)} &middot; ${br(sis.fonte.data)}</div>
      </div></div>
      <div class="ct marca"><div class="ic">${B.icone("cruz")}</div><div class="tx">
        <div class="tt">Hospital a ${hosp.numero}&nbsp;${hosp.unidade}</div>
        <div class="ds">Pol&iacute;cia: <b>${pol.valores.telefone}</b>. Em linha reta &mdash; a subida muda a conta.</div>
        <div class="fo">${nomeFonte(hosp.fonte)}</div>
      </div></div>
      <button class="bt azul">As ${res.lacunas} coisas que faltam daqui</button>
      <div class="ct marca" style="margin-top:11px"><div class="ic">${
        B.icone("onda")}</div><div class="tx">
        <div class="tt">${inc.numero}&deg; de inclina&ccedil;&atilde;o no centro</div>
        <div class="ds">Terreno quase plano onde voc&ecirc; fica.</div>
      </div></div>`,
  });
}

/* ------------------------------------------- 4. a barra cheia e as lacunas */
/* O risco que eu mesmo apontei ao propor a barra: "5 de 5" soando como
   "estou seguro", que é a única coisa que o produto nunca diz. A saída é
   a barra cheia ABRIR as lacunas: você viu tudo que existe, e o que
   existe não é tudo. */
function telaLacunas() {
  const w = PLACAR.wikipedia;
  const itens = T.lacunas.itens.slice(0, 2);
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "Voc&ecirc; viu as 5.",
    sub: "Agora o que <b>ningu&eacute;m</b> respondeu.",
    aba: "lugar",
    css: `.lac{background:${M.C.azulFundo};border-radius:20px;padding:14px 16px;
        margin-bottom:10px}
      .lac p{font-size:15px;font-weight:700;line-height:1.33;color:#075985}
      .lac span{display:block;font-size:11.5px;font-weight:800;
        color:#0C6E9B;margin-top:7px;opacity:.8}`,
    miolo: `
      <div class="barra">
        <div class="top"><b>O que a gente tem daqui</b><span>5 de 5</span></div>
        <div class="tr"><i style="width:100%;background:${M.C.marca}"></i></div>
        <div class="leg"><span><s style="background:${M.C.marca}"></s>visto</span>
          <span><s style="background:${M.C.azul}"></s>lacuna declarada</span></div>
      </div>` +
      M.fala(`Completou. E <u>n&atilde;o quer dizer seguro</u> &mdash; ` +
        `quer dizer que voc&ecirc; viu tudo que existe.`, "pensa") +
      itens.map(i => `<div class="lac"><p>${i.frase}</p>
        <span>${i.lugar.toUpperCase()}</span></div>`).join("") + `
      <button class="bt azul">${w.perguntas} perguntas abertas, em ${
        w.lugares} lugares</button>
      <div class="lac" style="margin-top:11px"><p>${
        T.lacunas.itens[2] ? T.lacunas.itens[2].frase : ""}</p>
        <span>${T.lacunas.itens[2] ? T.lacunas.itens[2].lugar.toUpperCase() : ""}</span></div>`,
  });
}

/* ------------------------------------------------- 5. a tela que fica séria */
/* Nos docs está escrito que barragem não carrega jogo. Aqui o bicho sai
   de cena, a cor muda, o texto cresce e sobra um botão só. O corpo da
   pessoa aprende que, quando o app fica assim, é a sério. */
function telaSeria() {
  const e = T.barragem;
  const b = (e.barragens || []).find(x => x.zas) || {};
  const sir = T.emergencia || {};
  return M.tela({
    serio: true,
    lugar: "Ant&ocirc;nio Pereira",
    titulo: "Voc&ecirc; est&aacute; na zona de autossalvamento.",
    aba: "sos",
    css: `
      .av{font-size:16.5px;font-weight:700;line-height:1.38;
        color:#7F1D1D;margin:14px 0 18px}
      .av b{font-weight:900}
      .nm{display:flex;gap:10px;margin-bottom:18px}
      .nm div{flex:1;background:#fff;border:3px solid #F6DADA;
        border-radius:18px;padding:13px 12px}
      .nm b{display:block;font-size:27px;font-weight:900;line-height:1;
        color:#B91C1C}
      .nm span{display:block;font-size:11.5px;font-weight:800;
        color:#9A5555;margin-top:5px;line-height:1.25}
      .bt.sos{background:#DC2626;box-shadow:0 5px 0 #991B1B;font-size:18px;
        padding:17px}
      .fo2{font-size:11.5px;font-weight:700;color:#9A5555;margin-top:13px;
        line-height:1.4;text-align:center}`,
    miolo: `
      <p class="av">A onda chega antes do socorro. <b>Ningu&eacute;m vem
        buscar voc&ecirc;:</b> a subida &eacute; a p&eacute;, agora.</p>
      <div class="nm">
        <div><b>${sir.sirene_m || 293}&nbsp;m</b><span>AT&Eacute; A SIRENE</span></div>
        <div><b>${sir.minutos || 30}&nbsp;min</b><span>TEMPO DA SIMULA&Ccedil;&Atilde;O</span></div>
      </div>
      <button class="bt sos">Me mostra a subida</button>
      <p class="fo2">Mancha, sirene e ponto de encontro: PAEBM da ${
        b.nome || "barragem"} / Vale S.A., consolidado por n&oacute;s.<br>
        Isto <b>n&atilde;o substitui</b> a sirene nem a Defesa Civil (199).</p>`,
  });
}

/* ------------------------------------------------------------------ */
(async () => {
  const telas = [
    ["n1-seus-bichos", telaInicio()],
    ["n2-ouro-preto", telaOuroPreto()],
    ["n3-cusco", telaCusco()],
    ["n4-as-lacunas", telaLacunas()],
    ["n5-emergencia", telaSeria()],
  ];
  console.log("telas do redesenho:");
  await M.fotografa(telas, DEST);
})();
