/* QUARTO LOTE: a barragem, o cânion, o mar e a escuta.
 *
 * A TELA DA BARRAGEM é a razão de este projeto existir, e também a que
 * mais pode errar. O pedido foi "mostrar onde é a cidade, onde ficam as
 * barragens e onde é 100% seguro". As duas primeiras são desenho; a
 * terceira não existe, e não é frescura de redação:
 *
 *   - a mancha é UMA simulação, de UM cenário de ruptura, feita pela
 *     própria empresa. Outro cenário dá outra mancha.
 *   - estar fora dela não impede a estrada de encher, a ponte de cair,
 *     a energia de faltar nem a casa de ficar sem saída.
 *   - e no dia em que alguém disser "aqui é seguro" e a lama chegar,
 *     acabou o projeto -- e acabou bem feito.
 *
 * Então a tela mostra exatamente o que a simulação mostra: até onde ela
 * chegou, quantos metros o terreno está acima dela, e com todas as
 * letras o que isso NÃO quer dizer. É mais útil assim: "4 m acima, a
 * 150 m de distância" é um número com o qual a pessoa decide. "Seguro"
 * não é.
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

/* ------------------------------------ 25. onde estão as barragens */
function telaBarragens() {
  const b = T.barragem;
  const bp = T.barragens_perto;
  return M.tela({
    lugar: b.lugar,
    titulo: "A cidade e as barragens",
    sub: `${b.barragens.length} estruturas &middot; ${b.municipio}`,
    aba: "mapa",
    css: `
      .m{border-radius:22px;overflow:hidden;height:300px;margin-bottom:10px;
        border:3px solid #E9EFE9;position:relative}
      .leg{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
      .leg span{font-size:10.5px;font-weight:800;background:#fff;
        border:2px solid #E9EFE9;border-radius:11px;padding:3.5px 8px;
        display:flex;align-items:center;gap:5px}
      .leg s{width:11px;height:11px;border-radius:3px;display:block}
      .leg s.r{border-radius:50%}
      .dist{display:flex;gap:7px}
      .dist div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:15px;padding:8px 6px;text-align:center}
      .dist b{display:block;font-size:15px;font-weight:900;line-height:1;
        color:${C.tinta}}
      .dist span{display:block;font-size:9px;font-weight:800;
        color:${C.tinta3};margin-top:3px;line-height:1.15}`,
    miolo: `
      <div class="m">${G.desenha("ap-barragens", {
        janela: { x: 40, y: 150, w: 310, h: 288 }, forcaMancha: .36 })}</div>
      <div class="leg">
        <span><s style="background:${G.CORMANCHA.doutor};opacity:.6"></s>at&eacute;
          onde a simula&ccedil;&atilde;o chegou</span>
        <span><s class="r" style="background:${C.amarelo}"></s>sirene</span>
        <span><s class="r" style="background:${C.marca}"></s>ponto de encontro</span>
      </div>
      <div class="dist">
        ${bp.estruturas.slice(0, 4).map(e => `<div><b>${virg(e.km)}</b>
          <span>KM &middot; ${e.nome.toUpperCase()}</span></div>`).join("")}
      </div>`,
  });
}

/* ------------------------------- 26. onde a mancha chega, e onde não */
/* A tela do "100% seguro" -- que diz o contrário, e diz melhor. */
function telaMargem() {
  const b = T.barragem;
  const m = b.margem;
  return M.tela({
    lugar: b.lugar,
    titulo: `${m.metros} m acima da mancha`,
    sub: `No ponto mais pr&oacute;ximo &mdash; a ${virg(m.km_ate_a_mancha * 1000)} m daqui`,
    aba: "lugar",
    css: `
      .corte{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:14px 15px 11px;margin-bottom:11px}
      .corte svg{width:100%;display:block}
      .nao{background:#FEF3C7;border-radius:19px;padding:13px 15px;
        margin-bottom:10px}
      .nao b{display:block;font-size:11px;font-weight:900;letter-spacing:.11em;
        color:#854D0E;margin-bottom:5px}
      .nao p{font-size:14px;font-weight:800;color:#78350F;line-height:1.33}
      .cit{background:#F4F7F4;border-left:4px solid ${C.tinta3};
        border-radius:0 13px 13px 0;padding:10px 13px;margin-bottom:9px}
      .cit i{display:block;font-size:12.5px;font-weight:700;color:${C.tinta2};
        line-height:1.33}
      .cit u{display:block;font-size:10px;font-weight:900;color:${C.tinta3};
        margin-top:5px;text-decoration:none;letter-spacing:.05em}`,
    miolo: `
      <div class="corte">
        <svg viewBox="0 0 300 110">
          <defs><linearGradient id="lama" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="${C.laranja}" stop-opacity=".85"/>
            <stop offset="1" stop-color="${C.laranja}" stop-opacity=".45"/>
          </linearGradient></defs>
          <path d="M0 104 L0 72 Q56 70 104 62 Q168 51 220 30 L300 16 L300 104 Z"
            fill="#E8EFE8"/>
          <path d="M0 104 L0 72 Q56 70 104 62 Q168 51 220 30 L300 16"
            stroke="#B9C9BC" stroke-width="2.4" fill="none"/>
          <path d="M0 104 L0 86 Q48 85 96 80 L96 104 Z" fill="url(#lama)"/>
          <path d="M0 86 Q48 85 96 80" stroke="${C.laranja}"
            stroke-width="2.6" fill="none"/>
          <path d="M96 80 V62" stroke="${C.tinta}" stroke-width="2"
            stroke-dasharray="4 3"/>
          <path d="M104 71 H92" stroke="${C.tinta}" stroke-width="2"
            stroke-linecap="round"/>
          <text x="112" y="75" font-size="13" font-weight="900"
            fill="${C.tinta}" font-family="Nunito,sans-serif">${m.metros} m</text>
          <circle cx="166" cy="51" r="7" fill="${C.azul}" stroke="#fff"
            stroke-width="2.6"/>
          <text x="166" y="42" text-anchor="middle" font-size="11"
            font-weight="900" fill="${C.tinta}"
            font-family="Nunito,sans-serif">voc&#234;</text>
          <text x="22" y="99" font-size="10.5" font-weight="900"
            fill="#9A3412" font-family="Nunito,sans-serif">a mancha</text>
        </svg>
      </div>
      <div class="nao"><b>O QUE ISSO N&Atilde;O QUER DIZER</b>
        <p>N&atilde;o quer dizer seguro. Quer dizer que a simula&ccedil;&atilde;o
          oficial n&atilde;o chegou at&eacute; aqui. Estrada, ponte e energia
          podem faltar mesmo fora da mancha.</p></div>
      <div class="cit">
        <i>&ldquo;${m.classe_texto.efeito_oficial.split(".")[0]}.&rdquo;</i>
        <u>PAEBM &mdash; classe ${m.classe}, DENTRO da mancha</u></div>` +
      M.fala(`A cota do terreno aqui &eacute; <u>${m.cota_do_terreno} m</u>; ` +
        `a da mancha, ${m.cota_da_mancha} m.`, "normal"),
    });
}

/* ------------------------------------------- 27. o toque da sirene */
function telaSirene() {
  const b = T.barragem;
  const s = b.sirene || {};
  const p = (b.ponto_de_encontro || {}).mais_perto || {};
  const passos = [
    ["Saia andando, pelo caminho alto", "N&atilde;o volte para buscar nada."],
    ["V&aacute; ao ponto de encontro", `O mais pr&oacute;ximo p&uacute;blico fica a ${
      (b.ponto_de_encontro && b.ponto_de_encontro.km) || "0,6"} km.`],
    ["N&atilde;o use o carro", "A via pode estar tomada, e o carro atrapalha."],
  ];
  return M.tela({
    lugar: b.lugar,
    titulo: "Se a sirene tocar",
    sub: "Tr&ecirc;s coisas, nesta ordem",
    aba: "sos",
    serio: true,
    css: `
      .p{display:flex;gap:12px;align-items:flex-start;
        border-bottom:2px solid #F0F0F0;padding:13px 2px}
      .p:last-of-type{border-bottom:0}
      .p .n{flex:0 0 auto;width:31px;height:31px;border-radius:50%;
        background:#B91C1C;color:#fff;font-size:15px;font-weight:900;
        display:grid;place-items:center}
      .p .tt{font-size:16px;font-weight:900;line-height:1.18;color:#1C1C1C}
      .p .ds{font-size:13px;font-weight:700;color:#5A5A5A;line-height:1.28;
        margin-top:2px}
      .lac{background:#F4F4F4;border-radius:15px;padding:11px 13px;
        margin-top:13px}
      .lac b{display:block;font-size:10px;font-weight:900;letter-spacing:.11em;
        color:#8A8A8A;margin-bottom:4px}
      .lac p{font-size:12.5px;font-weight:700;color:#5A5A5A;line-height:1.3}`,
    miolo:
      passos.map(([t, d], i) => `<div class="p"><div class="n">${i + 1}</div>
        <div><div class="tt">${t}</div><div class="ds">${d}</div></div></div>`).join("") +
      `<div class="lac"><b>O QUE N&Atilde;O SABEMOS</b>
        <p>${(T.lacunas.itens.find(l => l.sinal === "barragem") || {}).frase ||
          "Como soa o toque de verdade n&atilde;o est&aacute; publicado."}</p></div>`,
  });
}

/* ------------------------------------------- 28. o ponto de encontro */
function telaPonto() {
  const b = T.barragem;
  const pe = b.ponto_de_encontro || {};
  const p = pe.mais_perto || {};
  return M.tela({
    lugar: b.lugar,
    titulo: "Para onde ir",
    sub: "O ponto p&uacute;blico mais pr&oacute;ximo",
    aba: "mapa",
    css: `
      .m{border-radius:22px;overflow:hidden;height:272px;margin-bottom:11px;
        border:3px solid #E9EFE9}
      .card{background:${C.marcaFundo};border-radius:21px;padding:14px 16px;
        margin-bottom:10px}
      .card .km{display:inline-block;background:${C.marca};color:${C.sobreMarca};
        font-size:13px;font-weight:900;border-radius:11px;padding:4px 11px}
      .card b{display:block;font-size:14.5px;font-weight:900;color:#78350F;
        line-height:1.25;margin-top:8px}
      .av{font-size:11.5px;font-weight:800;color:${C.tinta3};
        line-height:1.35;text-align:center}`,
    miolo: `
      <div class="m">${G.desenha("ap-ponto", {
        janela: { x: 55, y: 175, w: 280, h: 260 }, forcaMancha: .3 })}</div>
      <div class="card">
        <span class="km">${p.m} m a p&eacute;</span>
        <b>${p.referencia || "Ponto de encontro p&uacute;blico"}</b>
      </div>
      <p class="av">${pe.publicos_no_distrito} pontos p&uacute;blicos no
        distrito, de ${pe.no_plano_no_distrito} no plano. Os outros s&atilde;o
        internos da mineradora &mdash; <u>n&atilde;o s&atilde;o destino de
        morador</u>, e por isso n&atilde;o entram aqui.</p>`,
  });
}

/* --------------------------------------------- 29. o mapa do cânion */
function telaCanion() {
  const c = T.capitolio;
  return M.tela({
    lugar: c.municipio,
    titulo: "O lago e os pared&otilde;es",
    sub: "Onde a lancha passa",
    aba: "mapa",
    css: `
      .m{border-radius:22px;overflow:hidden;height:282px;margin-bottom:11px;
        border:3px solid #E9EFE9}
      .leg{display:flex;gap:7px;margin-bottom:11px}
      .leg span{font-size:10.5px;font-weight:800;background:#fff;
        border:2px solid #E9EFE9;border-radius:11px;padding:3.5px 8px;
        display:flex;align-items:center;gap:5px}
      .leg s{width:11px;height:11px;border-radius:3px;display:block}`,
    miolo: `
      <div class="m">${G.desenha("capitolio-canion", {
        janela: { x: 50, y: 40, w: 290, h: 270 }, rotuloVoce: false })}</div>
      <div class="leg">
        <span><s style="background:#7FC0E3"></s>o lago, na cota medida</span>
        <span><s style="background:#C9B998"></s>curva de n&iacute;vel</span>
      </div>` +
      M.fala(`A cota da &aacute;gua muda com o ano. ` +
        `<u>Esta &eacute; a do dia da medi&ccedil;&atilde;o.</u>`, "pensa"),
  });
}

/* ----------------------------------- 30. antes do passeio de lancha */
function telaLancha() {
  const c = T.capitolio;
  const t = c.turnos || {};
  /* sem entidade: `toUpperCase` sobre "manh&atilde;" daria MANH&ATILDE; */
  const nomes = { manha: "MANHÃ", tarde: "TARDE", noite: "NOITE" };
  const aviso = (c.avisos_hoje || [])[0] || c.pior_de_hoje;
  return M.tela({
    lugar: c.municipio,
    titulo: "Antes de entrar na lancha",
    sub: `A previs&atilde;o de ${c.dia}`,
    aba: "lugar",
    css: `
      .tr{display:flex;gap:8px;margin-bottom:12px}
      .tr div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:18px;padding:11px 8px;text-align:center}
      .tr b{display:block;font-size:10px;font-weight:900;letter-spacing:.09em;
        color:${C.tinta3}}
      .tr .t{display:block;font-size:20px;font-weight:900;color:${C.tinta};
        line-height:1;margin:6px 0 4px}
      .tr .v{display:block;font-size:10px;font-weight:800;color:${C.tinta2};
        line-height:1.2}
      .av{background:#FEF3C7;border-radius:19px;padding:13px 15px;
        margin-bottom:10px;display:flex;gap:11px;align-items:flex-start}
      .av .ic{flex:0 0 auto;width:34px;height:34px;border-radius:11px;
        background:${C.amarelo};display:grid;place-items:center}
      .av b{display:block;font-size:14.5px;font-weight:900;color:#78350F;
        line-height:1.2}
      .av p{font-size:12px;font-weight:700;color:#854D0E;line-height:1.3;
        margin-top:3px}`,
    miolo: `
      <div class="tr">
        ${["manha", "tarde", "noite"].filter(k => t[k]).map(k => `<div>
          <b>${nomes[k]}</b>
          <span class="t">${t[k].temp_max}&deg;</span>
          <span class="v">vento ${String(t[k].int_vento).toLowerCase()}<br>
            ${t[k].dir_vento}</span></div>`).join("")}
      </div>
      ${aviso ? `<div class="av"><div class="ic">${B.icone("onda")}</div>
        <div><b>${aviso.descricao} &middot; ${aviso.severidade}</b>
        <p>${String(aviso.riscos || "").split(/[.;]/)[0]}.<br>
          Aviso do INMET, repassado sem interpreta&ccedil;&atilde;o nossa.</p>
        </div></div>` : ""}` +
      M.fala(`Trovoada isolada muda o lago em minutos. ` +
        `<u>Pergunte ao piloto se ele viu isto.</u>`, "aponta") + `
      <div class="ct azul"><div class="ic">${B.icone("lupa")}</div><div class="tx">
        <div class="tt">O que n&atilde;o sabemos</div>
        <div class="ds">${c.lacuna || "Ningu&eacute;m publica onde cada lancha encosta no pared&atilde;o."}</div>
      </div></div>`,
  });
}

/* ------------------------------------------- 31. entrar no mar */
function telaMar() {
  const t = T.tubarao;
  const passos = [
    ["Fique onde d&aacute; p&eacute;", "A maioria dos casos foi em &aacute;gua rasa, perto da arrebenta&ccedil;&atilde;o."],
    ["Nada de pulseira ou rel&oacute;gio brilhante", "O reflexo lembra escama de peixe."],
    ["Nunca sozinho, nunca ao anoitecer", "&Eacute; quando a visibilidade cai dos dois lados."],
    ["Respeite a placa vermelha", "Ela marca o trecho com registro, n&atilde;o o mar inteiro."],
  ];
  return M.tela({
    lugar: t.praia,
    titulo: "Antes de entrar no mar",
    sub: `${t.anos_sem_incidente.length} dos ${t.anos_na_serie} anos sem nenhum caso`,
    aba: "lugar",
    css: `
      .p{display:flex;gap:11px;align-items:flex-start;background:#fff;
        border:3px solid #E9EFE9;border-radius:19px;padding:11px 13px;
        margin-bottom:9px}
      .p .ic{flex:0 0 auto;width:34px;height:34px;border-radius:11px;
        background:${C.azul};display:grid;place-items:center}
      .p .tt{font-size:14.5px;font-weight:900;line-height:1.18}
      .p .ds{font-size:12px;font-weight:700;color:${C.tinta2};
        line-height:1.27;margin-top:2px}
      .rod{font-size:11.5px;font-weight:800;color:${C.tinta3};
        text-align:center;line-height:1.35;margin-top:4px}`,
    miolo:
      passos.map(([a, d]) => `<div class="p">
        <div class="ic">${B.icone("onda")}</div>
        <div><div class="tt">${a}</div><div class="ds">${d}</div></div></div>`).join("") +
      `<p class="rod">${t.anos_na_serie} anos de registro do comit&ecirc; estadual.<br>
        O registro diz quando e onde &mdash; n&atilde;o quantos estavam na
        &aacute;gua.</p>`,
  });
}

/* ----------------------------------------- 32. o que as pessoas procuram */
function telaProcuram() {
  const l = T.lacunas;
  const estados = [
    ["no_mapa", l.situacoes.desenhado, l.no_mapa, C.marca],
    ["esperando", l.situacoes.desenhavel_sem_dado, l.esperando_dado, C.azul],
    ["relato", l.situacoes.so_relato, l.so_relato, C.roxo],
    ["ninguem", l.situacoes.lacuna, l.ninguem_registra, C.tinta3],
  ];
  const maior = Math.max(...estados.map(e => e[2]));
  return M.tela({
    titulo: "As 43 perguntas",
    sub: "Em que p&eacute; est&aacute; cada uma",
    aba: "bichos",
    css: `
      .q{display:flex;gap:10px;align-items:center;background:#fff;
        border:3px solid #E9EFE9;border-radius:18px;padding:11px 13px;
        margin-bottom:8px}
      .q{flex-direction:column;align-items:stretch;gap:6px}
      .q .t{font-size:13px;font-weight:800;line-height:1.22}
      .q .tr{height:12px;background:#F0F4F1;border-radius:6px;overflow:hidden}
      .q .tr i{display:block;height:100%;border-radius:6px;min-width:4px}
      .q .v{position:absolute;right:13px;top:10px;font-size:15px;
        font-weight:900}
      .q{position:relative}
      .n2{display:flex;gap:8px;margin-bottom:12px}
      .n2 div{flex:1;border-radius:17px;padding:12px 8px;text-align:center}
      .n2 b{display:block;font-size:23px;font-weight:900;line-height:1}
      .n2 span{display:block;font-size:9.5px;font-weight:800;margin-top:4px;
        line-height:1.2}
      .a{background:${C.marcaFundo}} .a b{color:#78350F} .a span{color:#92400E}
      .d{background:${C.azulFundo}} .d b{color:#075985} .d span{color:#0C6E9B}`,
    miolo: `
      <div class="n2">
        <div class="a"><b>${l.no_mapa}</b><span>J&Aacute; NO MAPA</span></div>
        <div class="d"><b>${l.esperando_dado + l.so_relato + l.ninguem_registra}</b>
          <span>AINDA SEM DADO</span></div>
      </div>
      ${estados.map(([, rot, n, cor]) => `<div class="q">
        <div class="t">${rot}</div>
        <div class="tr"><i style="width:${Math.round(n / maior * 100)}%;
          background:${cor}"></i></div>
        <div class="v" style="color:${cor}">${n}</div>
      </div>`).join("")}` +
      M.fala(`O azul n&atilde;o &eacute; falha nossa. ` +
        `<u>&Eacute; o que ningu&eacute;m publica.</u>`, "normal"),
  });
}

/* --------------------------------------------- 33. o que falta aqui */
function telaFalta() {
  const l = T.lacunas;
  return M.tela({
    titulo: "O mapa do que falta",
    sub: `${l.catalogados} perguntas catalogadas`,
    aba: "bichos",
    css: `
      .lc{display:flex;gap:11px;align-items:flex-start;
        background:${C.azulFundo};border-radius:19px;padding:12px 14px;
        margin-bottom:9px}
      .lc .ic{flex:0 0 auto;width:34px;height:34px;border-radius:11px;
        background:${C.azul};display:grid;place-items:center}
      .lc .lg{font-size:10.5px;font-weight:900;letter-spacing:.08em;
        color:${C.azulEscuro};text-transform:uppercase}
      .lc .fr{font-size:13px;font-weight:800;color:#0C4A6E;line-height:1.28;
        margin-top:2px}
      .cv{background:${C.marca};border-radius:19px;padding:14px 16px;
        text-align:center;margin-top:3px}
      .cv b{display:block;font-size:15.5px;font-weight:900;color:#fff;
        line-height:1.25}`,
    miolo:
      l.itens.slice(0, 4).map(i => `<div class="lc">
        <div class="ic">${B.icone("lupa")}</div>
        <div><div class="lg">${i.lugar}</div>
          <div class="fr">${i.frase}</div></div></div>`).join("") +
      `<div class="cv"><b>${l.convite ||
        "Viu placa, sirene ou aviso por a&iacute;? Mande a foto."}</b></div>`,
  });
}

(async () => {
  const telas = [
    ["n25-as-barragens", telaBarragens()],
    ["n26-acima-da-mancha", telaMargem()],
    ["n27-se-a-sirene-tocar", telaSirene()],
    ["n28-ponto-de-encontro", telaPonto()],
    ["n29-mapa-canion", telaCanion()],
    ["n30-antes-da-lancha", telaLancha()],
    ["n31-entrar-no-mar", telaMar()],
    ["n32-o-que-perguntam", telaProcuram()],
    ["n33-o-que-falta", telaFalta()],
  ];
  console.log("quarto lote:");
  await M.fotografa(telas, DEST);
})();
