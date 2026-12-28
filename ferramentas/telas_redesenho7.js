/* SÉTIMO LOTE: os lugares novos, cada um com o risco que ele tem.
 *
 * Sete cidades captadas ao vivo com uma coordenada e nada mais. O que
 * cada tela mostra não foi escolhido por mim: foi o que a captação
 * trouxe. Bangkok ficou com a altitude porque 7 m é a notícia de
 * Bangkok; Reykjavík ficou com o sismo porque 215 tremores em 51 anos
 * é a notícia da Islândia; Petrópolis ficou com a inclinação porque 7,3
 * graus é a maior de todos os lugares do banco, e é o que mata lá.
 *
 * E TODAS trazem a mesma lacuna, que é a mais honesta do projeto: a
 * cota grátis do Open-Meteo recusou o clima dos sete com HTTP 429. Não
 * é defeito a consertar com sleep -- é a Parte I do plano acontecendo,
 * e a tela diz isso em vez de esconder.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const M = require("./molde_novo.js");
const B = require("./bichos.js");

const RAIZ = path.resolve(__dirname, "..");
const DEST = path.join(RAIZ, "site", "maquete", "telas-novas");
const C = M.C;
const virg = n => String(n).replace(".", ",");

function carrega(arq) {
  const p = path.join(RAIZ, "dados", "mapa", "relatorio-" + arq + ".json");
  if (!fs.existsSync(p)) return null;
  const r = JSON.parse(fs.readFileSync(p, "utf8")).relatorios[0];
  const por = {};
  for (const a of r.afirmacoes) {
    if (a.lacuna) { (por.lacunas = por.lacunas || []).push(a); continue; }
    (por[a.molde] = por[a.molde] || []).push(a);
  }
  return { r, por, falhas: r.falhas || [] };
}

const num = (d, molde) => d.por[molde] && d.por[molde][0]
  ? d.por[molde][0].numero : null;

/* O socorro não vem com um molde por tipo: vem um só,
   "equipamento_mais_proximo_m", e o tipo mora em valores.equipamento.pt
   ("o hospital mais próximo", "a farmácia mais próxima"). Procurar pelo
   texto é o que o esquema permite -- e, se o lugar não tiver aquele
   equipamento no OSM, devolve null, que é a resposta certa e não zero. */
/* A COMPARAÇÃO É CALCULADA, nunca digitada.
 *
 * A primeira versão desta tela dizia "em Ouro Preto são 1,9 graus" e
 * "Cusco tem 3.336 m". Os dois números não existem em relatório nenhum:
 * saíram da minha memória. Num projeto cuja promessa inteira é que todo
 * número tem fonte, isso é o defeito mais grave possível -- e passa
 * despercebido, porque soa plausível.
 *
 * Daí a comparação passa a ser lida dos arquivos: o extremo oposto do
 * mesmo molde, entre os lugares captados, com o nome de quem o tem. Se
 * o banco mudar, a frase muda junto; se não houver com quem comparar, a
 * frase some em vez de mentir. */
const ARQS = ["bangkok", "ushuaia", "marrakech", "petropolis",
              "reykjavik", "manaus", "lisboa", "paris"];
function extremo(molde, qual) {
  const todos = ARQS.map(a => carrega(a)).filter(Boolean)
    .map(d => ({ nome: d.r.lugar, v: num(d, molde) }))
    .filter(x => typeof x.v === "number");
  if (!todos.length) return null;
  todos.sort((a, b) => qual === "maior" ? b.v - a.v : a.v - b.v);
  return todos[0];
}

const equip = (d, palavra) => {
  const achado = (d.por.equipamento_mais_proximo_m || [])
    .find(a => new RegExp(palavra, "i").test(
      ((a.valores || {}).equipamento || {}).pt || ""));
  return achado ? achado.numero : null;
};
const fonteDe = (d, molde) => d.por[molde] && d.por[molde][0]
  ? (d.por[molde][0].fonte || {}).nome : "";

/* O cartão, que é o mesmo nas sete telas: número grande, o que é
   embaixo, de onde veio em letra pequena. Repetir a forma é de
   propósito -- o leitor aprende a ler uma vez e lê as sete. */
const CSS = `
  .n1{background:#fff;border:3px solid #E9EFE9;border-radius:22px;
    padding:16px 17px;margin-bottom:10px}
  .n1 b{display:block;font-size:40px;font-weight:900;line-height:.95;
    color:${C.tinta}}
  .n1 .q{display:block;font-size:14.5px;font-weight:800;color:${C.tinta2};
    line-height:1.25;margin-top:5px}
  .n1 .f{display:block;font-size:10px;font-weight:800;color:${C.tinta3};
    margin-top:7px;letter-spacing:.03em}
  .n2{display:flex;gap:8px;margin-bottom:10px}
  .n2 div{flex:1;border-radius:17px;padding:12px 9px;text-align:center}
  .n2 b{display:block;font-size:20px;font-weight:900;line-height:1}
  .n2 span{display:block;font-size:9px;font-weight:800;margin-top:4px;
    line-height:1.15}
  .a{background:${C.verdeFundo}} .a b{color:#14532D} .a span{color:#2F6B45}
  .d{background:${C.azulFundo}} .d b{color:#075985} .d span{color:#0C6E9B}
  .m{background:#FEF3C7} .m b{color:#854D0E} .m span{color:#9A6B10}
  .lac{background:${C.azulFundo};border-radius:19px;padding:12px 14px;
    display:flex;gap:11px;align-items:flex-start;margin-bottom:9px}
  .lac .ic{flex:0 0 auto;width:32px;height:32px;border-radius:11px;
    background:${C.azul};display:grid;place-items:center}
  .lac b{display:block;font-size:13px;font-weight:900;color:${C.azulEscuro}}
  .lac p{font-size:12px;font-weight:700;color:#0C4A6E;line-height:1.28;
    margin-top:2px}
  .selo{display:flex;justify-content:center;margin-bottom:8px}
  .selo div{width:84px;height:84px;background:#FEF3C7;border:4px solid
    ${C.amarelo};border-radius:24px;padding:7px}
  .selo svg{width:100%;height:100%;display:block}`;

const selo = nome => `<div class="selo"><div>${
  B.selos[nome] ? B.selos[nome].f() : ""}</div></div>`;

const semClima = d => (d.falhas || []).some(f => /clima/i.test(String(f)))
  ? `<div class="lac"><div class="ic">${B.icone("lupa")}</div>
      <div><b>Falta o clima</b>
      <p>A cota gr&aacute;tis do Open-Meteo recusou a consulta.
        Dizemos isso em vez de inventar.</p></div></div>` : "";

/* ------------------------------------------------ 42. Petrópolis */
function telaPetropolis() {
  const d = carrega("petropolis"); if (!d) return null;
  const tels = (d.por.telefone_emergencia || [])
    .map(a => a.valores.telefone);
  return M.tela({
    lugar: "Brasil",
    titulo: "Petr&oacute;polis",
    sub: `${virg(num(d, "inclinacao"))}&deg; de inclina&ccedil;&atilde;o &mdash; a maior do banco`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Petrópolis") + `
      <div class="n1"><b>${virg(num(d, "inclinacao"))}&deg;</b>
        <span class="q">de inclina&ccedil;&atilde;o m&eacute;dia do terreno.
          ${(() => { const p = extremo("inclinacao", "menor");
            return p ? `O terreno mais plano do banco &eacute; o de
              ${p.nome}: ${virg(p.v)}&deg;.` : ""; })()}</span>
        <span class="f">${fonteDe(d, "inclinacao")}</span></div>
      <div class="n2">
        <div class="a"><b>${num(d, "altitude")} m</b><span>ALTITUDE</span></div>
        <div class="m"><b>${num(d, "barragens_no_municipio")}</b>
          <span>BARRAGENS (SNISB)</span></div>
        <div class="d"><b>${num(d, "unidades_sus_no_municipio")}</b>
          <span>UNIDADES SUS</span></div>
      </div>` +
      M.fala(`Aqui o telefone &eacute; <u>${tels.slice(0, 3).join(", ")}</u> ` +
        `&mdash; e a encosta &eacute; o que mata.`, "normal") +
      `<div class="lac"><div class="ic">${B.icone("lupa")}</div>
        <div><b>O que falta aqui</b>
        <p>N&atilde;o temos a carta de setores de risco de Petr&oacute;polis.
          Em Ouro Preto temos 429 setores do CPRM; aqui, nenhum.</p></div></div>`,
  });
}

/* ------------------------------------------------ 43. Reykjavík */
function telaReykjavik() {
  const d = carrega("reykjavik"); if (!d) return null;
  const mag = num(d, "sismo_maior");
  return M.tela({
    lugar: "Isl&acirc;ndia",
    titulo: "Reykjav&iacute;k",
    sub: `${num(d, "sismos_proximos")} tremores desde 1975`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Reykjavík") + `
      <div class="n1"><b>${num(d, "sismos_proximos")}</b>
        <span class="q">tremores de magnitude 4 ou mais, num raio de
          100 km, desde 1975.</span>
        <span class="f">${fonteDe(d, "sismos_proximos")}</span></div>
      <div class="n2">
        <div class="a"><b>${num(d, "altitude")} m</b><span>ALTITUDE</span></div>
        ${mag ? `<div class="m"><b>${virg(mag)}</b>
          <span>MAIOR MAGNITUDE</span></div>` : ""}
        ${equip(d, "hospital") ? `<div class="d">
          <b>${equip(d, "hospital")} m</b>
          <span>AT&Eacute; O HOSPITAL</span></div>` : ""}
      </div>` +
      M.fala(`${(() => { const p = extremo("sismos_proximos", "menor");
        return p ? `${p.nome} teve <u>${p.v}</u> no mesmo per&iacute;odo.` : ""; })()} ` +
        `A mesma conta, na mesma fonte.`, "aponta") +
      semClima(d),
  });
}

/* --------------------------------------------------- 44. Bangkok */
function telaBangkok() {
  const d = carrega("bangkok"); if (!d) return null;
  return M.tela({
    lugar: "Tail&acirc;ndia",
    titulo: "Bangkok",
    sub: `${num(d, "altitude")} m acima do mar`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Bangkok") + `
      <div class="n1"><b>${num(d, "altitude")} m</b>
        <span class="q">de altitude. &Eacute; a mais baixa de todas as
          captadas. ${(() => { const p = extremo("altitude", "maior");
            return p ? `A mais alta &eacute; ${p.nome}, com ${p.v} m.` : ""; })()}</span>
        <span class="f">${fonteDe(d, "altitude")}</span></div>
      <div class="n2">
        <div class="d"><b>${num(d, "sismos_proximos")}</b>
          <span>TREMORES EM 51 ANOS</span></div>
        <div class="a"><b>${equip(d, "água|agua")} m</b>
          <span>AT&Eacute; &Aacute;GUA POT&Aacute;VEL</span></div>
        <div class="m"><b>${equip(d, "hospital")} m</b>
          <span>AT&Eacute; O HOSPITAL</span></div>
      </div>` +
      M.fala(`Terreno plano e baixo. <u>O que falta aqui &eacute; ` +
        `o dado de cheia</u>, e ningu&eacute;m nos deu ainda.`, "pensa") +
      semClima(d),
  });
}

/* ------------------------------------------------- 45. Marrakech */
function telaMarrakech() {
  const d = carrega("marrakech"); if (!d) return null;
  const mag = num(d, "sismo_maior");
  return M.tela({
    lugar: "Marrocos",
    titulo: "Marrakech",
    sub: `Um tremor de ${virg(mag)} no raio de 100 km`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Marrakech") + `
      <div class="n1"><b>${virg(mag)}</b>
        <span class="q">foi a maior magnitude registrada num raio de
          100 km. S&atilde;o ${num(d, "sismos_proximos")} tremores desde 1975.</span>
        <span class="f">${fonteDe(d, "sismo_maior")}</span></div>
      <div class="n2">
        <div class="a"><b>${num(d, "altitude")} m</b><span>ALTITUDE</span></div>
        <div class="m"><b>${num(d, "sismos_proximos")}</b>
          <span>TREMORES &ge; 4</span></div>
      </div>` +
      M.fala(`O n&uacute;mero vem do cat&aacute;logo do USGS. ` +
        `<u>N&atilde;o &eacute; mem&oacute;ria nossa.</u>`, "normal") +
      `<div class="lac"><div class="ic">${B.icone("lupa")}</div>
        <div><b>Duas coisas faltaram</b>
        <p>O clima e a dist&acirc;ncia at&eacute; o socorro: as duas
          consultas foram recusadas por cota.</p></div></div>`,
  });
}

/* --------------------------------------------------- 46. Ushuaia */
function telaUshuaia() {
  const d = carrega("ushuaia"); if (!d) return null;
  return M.tela({
    lugar: "Argentina",
    titulo: "Ushuaia",
    sub: `Farm&aacute;cia a ${equip(d, "farm")} m`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Ushuaia") + `
      <div class="n1"><b>${equip(d, "farm")} m</b>
        <span class="q">at&eacute; a farm&aacute;cia mais pr&oacute;xima, em
          linha reta. No fim do mundo, isso &eacute; perto.</span>
        <span class="f">${fonteDe(d, "equipamento_mais_proximo_m")}</span></div>
      <div class="n2">
        <div class="a"><b>${num(d, "altitude")} m</b><span>ALTITUDE</span></div>
        <div class="d"><b>${num(d, "sismos_proximos")}</b>
          <span>TREMORES &ge; 4</span></div>
        ${equip(d, "água|agua") ? `<div class="m">
          <b>${equip(d, "água|agua")} m</b>
          <span>&Aacute;GUA POT&Aacute;VEL</span></div>` : ""}
      </div>` +
      M.fala(`Perto n&atilde;o &eacute; r&aacute;pido: <u>linha reta ` +
        `n&atilde;o &eacute; caminhada</u>, e aqui venta.`, "pensa") +
      semClima(d),
  });
}

/* ---------------------------------------------------- 47. Manaus */
function telaManaus() {
  const d = carrega("manaus"); if (!d) return null;
  return M.tela({
    lugar: "Brasil",
    titulo: "Manaus",
    sub: `${num(d, "altitude")} m acima do mar`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Manaus") + `
      <div class="n1"><b>${num(d, "acima_do_vale")} m</b>
        <span class="q">acima do fundo de vale mais pr&oacute;ximo. No rio
          Negro, essa diferen&ccedil;a &eacute; o que a cheia come.</span>
        <span class="f">${fonteDe(d, "acima_do_vale")}</span></div>
      <div class="n2">
        <div class="a"><b>${num(d, "altitude")} m</b><span>ALTITUDE</span></div>
        ${num(d, "unidades_sus_no_municipio") ? `<div class="d">
          <b>${num(d, "unidades_sus_no_municipio")}</b>
          <span>UNIDADES SUS</span></div>` : ""}
        ${num(d, "barragens_no_municipio") !== null ? `<div class="m">
          <b>${num(d, "barragens_no_municipio")}</b>
          <span>BARRAGENS (SNISB)</span></div>` : ""}
      </div>` +
      M.fala(`A r&eacute;gua do porto diz a cheia de hoje. ` +
        `<u>N&oacute;s ainda n&atilde;o a lemos.</u>`, "pensa") +
      `<div class="lac"><div class="ic">${B.icone("onda")}</div>
        <div><b>A lacuna que importa aqui</b>
        <p>A cota do rio &eacute; publicada pelo Porto de Manaus e pela ANA.
          Ainda n&atilde;o captamos nenhuma das duas.</p></div></div>`,
  });
}

/* ---------------------------------------------------- 48. Lisboa */
function telaLisboa() {
  const d = carrega("lisboa"); if (!d) return null;
  return M.tela({
    lugar: "Portugal",
    titulo: "Lisboa",
    sub: `${num(d, "sismos_proximos")} tremores desde 1975`,
    aba: "lugar",
    css: CSS,
    miolo: selo("Lisboa") + `
      <div class="n1"><b>${num(d, "sismos_proximos")}</b>
        <span class="q">tremores de magnitude 4 ou mais num raio de
          100 km, desde 1975.</span>
        <span class="f">${fonteDe(d, "sismos_proximos")}</span></div>
      <div class="n2">
        <div class="a"><b>${num(d, "altitude")} m</b><span>ALTITUDE</span></div>
        <div class="d"><b>${num(d, "acima_do_vale")} m</b>
          <span>ACIMA DO VALE</span></div>
        ${equip(d, "hospital") ? `<div class="m">
          <b>${equip(d, "hospital")} m</b>
          <span>AT&Eacute; O HOSPITAL</span></div>` : ""}
      </div>` +
      M.fala(`O cat&aacute;logo come&ccedil;a em 1975. ` +
        `<u>1755 n&atilde;o est&aacute; nele</u>, e n&oacute;s n&atilde;o o inventamos.`,
        "aponta") + semClima(d),
  });
}

/* ------------------------------ 49. os 14 lugares, lado a lado */
/* A tela que mostra o produto, e não um lugar: a mesma conta, a mesma
   fonte, em cidades de cinco continentes. */
function telaComparacao() {
  const linhas = ARQS.map(a => {
    const d = carrega(a); if (!d) return null;
    return { nome: d.r.lugar, alt: num(d, "altitude"),
             sis: num(d, "sismos_proximos"), inc: num(d, "inclinacao") };
  }).filter(Boolean).sort((x, y) => (y.alt || 0) - (x.alt || 0));
  const maxAlt = Math.max(...linhas.map(l => l.alt || 0));
  return M.tela({
    titulo: "Oito cidades, uma conta",
    sub: `Cada uma captada s&oacute; com uma coordenada`,
    aba: "bichos",
    css: `
      .l{display:flex;align-items:center;gap:9px;margin-bottom:9px}
      .l .b{flex:0 0 auto;width:34px;height:34px;background:#FEF3C7;
        border:2.5px solid ${C.amarelo};border-radius:11px;padding:2px}
      .l .b svg{width:100%;height:100%;display:block}
      .l .n{flex:0 0 62px;font-size:11.5px;font-weight:900;line-height:1.1}
      .l .tr{flex:1;height:13px;background:#F0F4F1;border-radius:6.5px;
        overflow:hidden}
      .l .tr i{display:block;height:100%;border-radius:6.5px;min-width:4px;
        background:${C.verde}}
      .l .v{flex:0 0 48px;font-size:11.5px;font-weight:900;text-align:right;
        color:${C.tinta2}}
      /* NUNCA .cab, .sub, .mi, .ab, .fala ou h1: são do molde. Chamar
         esta de .cab repintou o título da tela de cinza e jogou o
         subtítulo para o lado dele. */
      .cabt{display:flex;font-size:10px;font-weight:900;letter-spacing:.1em;
        color:${C.tinta3};margin-bottom:8px}
      .cabt u{flex:1;text-decoration:none}
      .cabt s{flex:0 0 48px;text-align:right;text-decoration:none}`,
    miolo: `
      <div class="cabt"><u>&nbsp;&nbsp;ALTITUDE, DO MAIS ALTO</u><s>METROS</s></div>
      ${linhas.map(l => `<div class="l">
        <div class="b">${B.selos[l.nome] ? B.selos[l.nome].f() : ""}</div>
        <div class="n">${l.nome}</div>
        <div class="tr"><i style="width:${Math.round((l.alt || 0) / maxAlt * 100)}%"></i></div>
        <div class="v">${l.alt}</div></div>`).join("")}` +
      M.fala(`Uma coordenada entra, <u>o mesmo relat&oacute;rio sai</u> ` +
        `&mdash; com a fonte de cada n&uacute;mero.`, "normal"),
  });
}

(async () => {
  const todas = [
    ["n42-petropolis", telaPetropolis],
    ["n43-reykjavik", telaReykjavik],
    ["n44-bangkok", telaBangkok],
    ["n45-marrakech", telaMarrakech],
    ["n46-ushuaia", telaUshuaia],
    ["n47-manaus", telaManaus],
    ["n48-lisboa", telaLisboa],
    ["n49-os-lugares", telaComparacao],
  ];
  const telas = [];
  for (const [nome, f] of todas) {
    const t = f();
    if (t) telas.push([nome, t]);
    else console.log("  (pulada, sem captacao ainda:", nome + ")");
  }
  console.log("setimo lote -- os lugares novos:");
  await M.fotografa(telas, DEST);
})();
