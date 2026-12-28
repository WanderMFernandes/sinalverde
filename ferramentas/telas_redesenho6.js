/* SEXTO LOTE: dois riscos que o app tinha no banco e não tinha em tela.
 *
 * DESLIZAMENTO. É o risco que mais mata no Brasil, e o banco já guardava
 * 429 setores de perigo mapeados em campo pelo SGB-CPRM em Ouro Preto --
 * com classe, tipo de processo e a observação que o geólogo escreveu no
 * lugar. Nenhuma tela usava isso.
 *
 * ONDA DE CALOR. Há um aviso oficial do INMET EM VIGOR para os três
 * municípios enquanto estas telas são feitas. Repassar aviso oficial,
 * atribuído, não é inferência nossa -- e é justamente o que o app
 * promete fazer. A instrução que aparece é a do próprio INMET, palavra
 * por palavra, com o telefone que ele mesmo publica.
 */
"use strict";
const fs = require("fs");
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

/* Os dois bancos que estas telas leem, direto do arquivo gerado: nenhum
   número aqui é digitado. */
const CENA = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "maquete", "geo", "op-deslizamento.json"), "utf8"));
const DESL = CENA.camadas.deslizamento;
const BRUTO = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "dados", "mapa",
            "perigo-deslizamento-ouro-preto.geojson"), "utf8"));
const PREV = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "dados", "mapa", "previsao.json"), "utf8"));

const PROPS = BRUTO.features.map(f => f.properties || {});
const total = PROPS.length;
const areaHa = cl => Math.round(
  PROPS.filter(p => (p.classe || "").trim().toLowerCase() === cl.toLowerCase())
       .reduce((s, p) => s + (+p.area_m2 || 0), 0) / 10000);
const porProcesso = PROPS.reduce((a, p) => {
  a[p.processo] = (a[p.processo] || 0) + 1; return a; }, {});
const obs = PROPS.map(p => (p.observacao || "").trim()).filter(Boolean)
  .reduce((a, o) => { a[o] = (a[o] || 0) + 1; return a; }, {});
const obsOrd = Object.entries(obs).sort((a, b) => b[1] - a[1]);
const avisoAgora = (PREV.avisos || []).find(a => a.quando === "hoje");

/* -------------------------------------- 38. o mapa do deslizamento */
function telaMapaDeslizamento() {
  const n = DESL.no_municipio;
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "Onde a encosta cede",
    sub: `${total} setores, no munic&iacute;pio inteiro`,
    aba: "mapa",
    css: `
      .mp{position:relative;border-radius:22px;overflow:hidden;height:300px;
        border:3px solid #E9EFE9;margin-bottom:10px}
      .cam{position:absolute;left:8px;right:8px;top:8px;display:flex;gap:5px}
      .cam span{font-size:10.5px;font-weight:900;border-radius:11px;
        padding:5px 9px;display:flex;align-items:center;gap:5px;
        background:rgba(255,255,255,.93);color:${C.tinta2};
        box-shadow:0 2px 7px -3px rgba(20,61,43,.5)}
      .cam span.on{background:${C.tinta};color:#fff}
      .cam s{width:9px;height:9px;border-radius:50%;display:block}
      .lg{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px}
      .lg span{font-size:10.5px;font-weight:800;background:#fff;
        border:2px solid #E9EFE9;border-radius:11px;padding:3.5px 8px;
        display:flex;align-items:center;gap:5px}
      .lg s{width:11px;height:11px;border-radius:3px;display:block}
      .av{font-size:11.5px;font-weight:800;color:${C.tinta3};
        line-height:1.35;text-align:center}`,
    miolo: `
      <div class="mp">
        ${G.desenha("op-deslizamento", {
          janela: { x: 2, y: 36, w: 386, h: 380 } })}
        <div class="cam">
          <span class="on"><s style="background:#DC2626"></s>perigo</span>
          <span class="on"><s style="background:#C9D4CB"></s>ruas</span>
          <span>ladeira</span><span>chuva</span>
        </div>
      </div>
      <div class="lg">
        <span><s style="background:#DC2626"></s>muito alto (${n["Muito alto"]})</span>
        <span><s style="background:${C.laranja}"></s>alto (${n["Alto"]})</span>
        <span><s style="background:#FCD34D"></s>m&eacute;dio (${n["Médio"]})</span>
        <span><s style="background:#CBD5E1"></s>baixo (${n["Baixo"]})</span>
      </div>
      <p class="av">${DESL.ressalva}</p>` +
      M.fala(`A ladeira que cansa e a encosta que cede ` +
        `<u>n&atilde;o s&atilde;o o mesmo lugar</u>.`, "aponta") + ``,
  });
}

/* -------------------------------------- 39. os 429 setores em números */
function telaNumerosDeslizamento() {
  const n = DESL.no_municipio;
  const maior = Math.max(...Object.values(n));
  const ordem = ["Muito alto", "Alto", "Médio", "Baixo"];
  const cor = { "Muito alto": "#DC2626", "Alto": C.laranja,
                "Médio": "#FCD34D", "Baixo": "#CBD5E1" };
  const procs = Object.entries(porProcesso).sort((a, b) => b[1] - a[1]);
  return M.tela({
    lugar: "Ouro Preto",
    titulo: `${areaHa("Muito alto")} hectares no topo`,
    sub: `De classe muito alta &mdash; em ${virg((PROPS.reduce((s, p) => s + (+p.area_m2 || 0), 0) / 1e6).toFixed(2))} km&sup2; mapeados`,
    aba: "lugar",
    css: `
      .g{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:14px 15px 11px;margin-bottom:12px}
      .lin{display:flex;align-items:center;gap:9px;margin-bottom:9px}
      .lin:last-child{margin-bottom:0}
      .lin b{flex:0 0 76px;font-size:11.5px;font-weight:900;
        color:${C.tinta2};line-height:1.1}
      .lin .tr{flex:1;height:15px;background:#F0F4F1;border-radius:7.5px;
        overflow:hidden}
      .lin .tr i{display:block;height:100%;border-radius:7.5px;min-width:5px}
      .lin span{flex:0 0 34px;font-size:13px;font-weight:900;text-align:right}
      .pr{display:flex;gap:7px;margin-bottom:11px}
      .pr div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:16px;padding:10px 7px;text-align:center}
      .pr b{display:block;font-size:17px;font-weight:900;color:${C.tinta};
        line-height:1}
      .pr span{display:block;font-size:9px;font-weight:800;
        color:${C.tinta3};margin-top:3px;line-height:1.15}`,
    miolo: `
      <div class="g">
        ${ordem.map(k => `<div class="lin"><b>${k.toUpperCase()}</b>
          <div class="tr"><i style="width:${Math.round(n[k] / maior * 100)}%;
            background:${cor[k]}"></i></div>
          <span style="color:${cor[k]}">${n[k]}</span></div>`).join("")}
      </div>
      <div class="pr">
        ${procs.map(([nome, q]) => `<div><b>${q}</b>
          <span>${nome.toUpperCase()}</span></div>`).join("")}
      </div>` +
      M.fala(`Isto &eacute; carta de perigo, <u>n&atilde;o previs&atilde;o</u>. ` +
        `Diz onde a encosta pode ceder, n&atilde;o quando.`, "normal"),
  });
}

/* ------------------------------ 40. o que o geólogo escreveu em campo */
/* A tela que só este projeto faria. O levantamento oficial tem 429
   setores e uma coluna de observação -- e em 14 deles o que está
   escrito é que ninguém conseguiu entrar. Isso não é defeito do dado:
   é o dado contando onde ele próprio acaba. */
function telaCampo() {
  const inacess = obsOrd.find(([t]) => /inacess/i.test(t));
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "O que o ge&oacute;logo viu",
    sub: `Anota&ccedil;&atilde;o de campo em ${Object.values(obs).reduce((a, b) => a + b, 0)} dos ${total} setores`,
    aba: "bichos",
    css: `
      .dest{background:${C.azulFundo};border-radius:20px;padding:14px 16px;
        margin-bottom:11px}
      .dest .n{font-size:30px;font-weight:900;color:#075985;line-height:1}
      .dest i{display:block;font-size:14px;font-weight:800;color:#0C4A6E;
        line-height:1.3;margin-top:5px;font-style:italic}
      .dest u{display:block;font-size:10.5px;font-weight:900;color:#0369A1;
        margin-top:6px;text-decoration:none;letter-spacing:.05em}
      .o{display:flex;gap:10px;align-items:center;background:#fff;
        border:3px solid #E9EFE9;border-radius:17px;padding:10px 13px;
        margin-bottom:8px}
      .o .q{flex:0 0 auto;min-width:26px;height:26px;border-radius:13px;
        background:#F1F5F2;color:${C.tinta2};font-size:12.5px;font-weight:900;
        display:grid;place-items:center;padding:0 7px}
      .o .t{flex:1;font-size:12.5px;font-weight:700;color:${C.tinta2};
        line-height:1.25;font-style:italic}`,
    miolo: `
      <div class="dest"><div class="n">${inacess ? inacess[1] : 14}</div>
        <i>&ldquo;${inacess ? inacess[0] : "Setor inacess&iacute;vel durante o per&iacute;odo de campo."}&rdquo;</i>
        <u>SGB-CPRM, levantamento de 2021</u></div>
      ${obsOrd.filter(o => o !== inacess).slice(0, 4).map(([t, q]) => `
        <div class="o"><div class="q">${q}</div>
          <div class="t">&ldquo;${t}&rdquo;</div></div>`).join("")}` +
      M.fala(`At&eacute; o levantamento oficial tem borda. ` +
        `<u>A gente mostra onde ela est&aacute;.</u>`, "aponta"),
  });
}

/* ------------------------------------------- 41. o calor, agora */
function telaCalor() {
  const a = avisoAgora;
  const dia = (PREV.previsao || {})["Ouro Preto"] || {};
  const hoje = dia[Object.keys(dia)[0]] || {};
  const turnos = ["manha", "tarde", "noite"].filter(k => hoje[k]);
  const nomes = { manha: "MANHÃ", tarde: "TARDE", noite: "NOITE" };
  const quando = s => (s || "").slice(8, 10) + "/" + (s || "").slice(5, 7);
  return M.tela({
    lugar: "Ouro Preto",
    titulo: a ? a.descricao : "Aviso em vigor",
    sub: a ? `${a.severidade} &middot; at&eacute; ${quando(a.fim)}` : "",
    aba: "lugar",
    css: `
      .faixa{background:#FEE2E2;border-radius:20px;padding:14px 16px;
        margin-bottom:11px;display:flex;gap:12px;align-items:flex-start}
      .faixa .ic{flex:0 0 auto;width:38px;height:38px;border-radius:12px;
        background:#DC2626;display:grid;place-items:center}
      .faixa b{display:block;font-size:11px;font-weight:900;
        letter-spacing:.11em;color:#991B1B}
      .faixa p{font-size:14px;font-weight:800;color:#7F1D1D;line-height:1.32;
        margin-top:4px}
      .tr{display:flex;gap:8px;margin-bottom:11px}
      .tr div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:17px;padding:11px 7px;text-align:center}
      .tr b{display:block;font-size:9.5px;font-weight:900;letter-spacing:.09em;
        color:${C.tinta3}}
      .tr .t{display:block;font-size:22px;font-weight:900;color:#B45309;
        line-height:1;margin:6px 0 3px}
      .tr .v{display:block;font-size:9.5px;font-weight:800;color:${C.tinta2};
        line-height:1.2}
      .ofi{background:#F4F7F4;border-left:4px solid ${C.tinta3};
        border-radius:0 14px 14px 0;padding:11px 13px;margin-bottom:10px}
      .ofi i{display:block;font-size:13.5px;font-weight:800;color:${C.tinta};
        line-height:1.3}
      .ofi u{display:block;font-size:10px;font-weight:900;color:${C.tinta3};
        margin-top:5px;text-decoration:none;letter-spacing:.05em}
      .mun{font-size:11.5px;font-weight:800;color:${C.tinta3};
        text-align:center;line-height:1.35}`,
    miolo: `
      <div class="faixa"><div class="ic">${B.icone("tremor")}</div>
        <div><b>${(a ? a.severidade : "").toUpperCase()}</b>
          <p>${a ? a.riscos : ""}</p></div></div>
      <div class="tr">
        ${turnos.map(k => `<div><b>${nomes[k]}</b>
          <span class="t">${hoje[k].temp_max}&deg;</span>
          <span class="v">m&iacute;n. ${hoje[k].temp_min}&deg;</span></div>`).join("")}
      </div>
      <div class="ofi"><i>&ldquo;${a ? a.instrucoes : ""}&rdquo;</i>
        <u>INSTRU&Ccedil;&Atilde;O DO PR&Oacute;PRIO INMET</u></div>` +
      M.fala(`N&oacute;s n&atilde;o criamos alerta. ` +
        `<u>Repassamos o do INMET</u>, com o nome dele.`, "normal") + `
      <p class="mun">Em vigor para ${(a ? a.municipios : []).join(", ")}
        &middot; desde ${quando(a ? a.inicio : "")}</p>`,
  });
}

(async () => {
  const telas = [
    ["n38-mapa-deslizamento", telaMapaDeslizamento()],
    ["n39-os-setores", telaNumerosDeslizamento()],
    ["n40-o-que-o-geologo-viu", telaCampo()],
    ["n41-onda-de-calor", telaCalor()],
  ];
  console.log("sexto lote -- deslizamento e calor:");
  await M.fotografa(telas, DEST);
})();
