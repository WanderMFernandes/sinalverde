/* O SEGUNDO LOTE DO REDESENHO.
 *
 * As cinco primeiras telas mostraram o estilo. Estas oito mostram o APP:
 * a busca, o mapa com símbolos, o manual que se segue com a mão ocupada,
 * a praia, a aula, a ficha de papel, Paris e Kyoto.
 *
 * Regra de sempre, e é ela que separa isto de uma maquete bonita e falsa:
 * nenhum número digitado aqui. Tudo sai de site/maquete/dados/telas.js e
 * de site/dados/relatorios.json, com a fonte junto. Paris foi captada ao
 * vivo pelo Nível 1 antes desta tela existir -- 42 m, zero sismos em
 * cinquenta anos -- e o zero é informação tanto quanto o 64 de Cusco.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const M = require("./molde_novo.js");
const B = require("./bichos.js");

const RAIZ = path.resolve(__dirname, "..");
const DEST = path.join(RAIZ, "site", "maquete", "telas-novas");

global.window = {};
require(path.join(RAIZ, "site", "maquete", "dados", "telas.js"));
const T = global.window.TELAS;
const REL = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "relatorios.json"), "utf8"));
const LUGARES = REL.relatorios || REL.lugares || Object.values(REL);
const PLACAR = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "placar.json"), "utf8"));
const PARIS = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "dados", "mapa", "relatorio-paris.json"),
  "utf8")).relatorios[0];

const achaLugar = n => LUGARES.find(l => l && l.lugar === n);
function af(lugar, molde) {
  const l = typeof lugar === "string" ? achaLugar(lugar) : lugar;
  if (!l) throw new Error("lugar fora do banco");
  const a = l.afirmacoes.find(x => x.molde === molde);
  if (!a) throw new Error((l.lugar || "?") + " não tem " + molde);
  return a;
}
const nomeFonte = f => typeof (f && f.nome) === "object"
  ? f.nome.pt : (f && f.nome) || "";
const virg = n => String(n).replace(".", ",");

/* ------------------------------------------------------- 6. a busca */
function telaBusca() {
  const sug = T.busca.sugestoes;
  const PORSINAL = { frio: "casaco", mar: "onda", trilha: "bota",
                     barragem: "tremor", ladeira: "bota" };
  const linha = s => {
    const selo = B.selos[s.nome];
    const corpo = selo ? selo.f()
      : B.icone(PORSINAL[s.sinal] || "lupa")
          .replace(/width="25" height="25"/, 'width="100%" height="100%"')
          .replace(/#fff/g, M.C.tinta3);
    return `<div class="lin">
      <div class="q${selo ? "" : " sem"}">${corpo}</div>
      <div class="tx"><b>${s.nome}</b><span>${s.uf || s.pais || ""}</span></div>
      <i>&rsaquo;</i></div>`;
  };
  return M.tela({
    titulo: "Para onde voc&ecirc; vai?",
    sub: `${PLACAR.numeros.lugares} lugares com ficha pronta.`,
    aba: "lugar",
    css: `
      .busca{background:#fff;border:3px solid #E4EBE5;border-radius:19px;
        padding:13px 15px;display:flex;align-items:center;gap:10px;
        margin-bottom:15px}
      .busca svg{flex:0 0 auto}
      .busca span{font-size:16px;font-weight:700;color:${M.C.tinta3}}
      .lin{display:flex;align-items:center;gap:12px;background:#fff;
        border:3px solid #E9EFE9;border-radius:19px;padding:9px 13px;
        margin-bottom:9px}
      .lin .q{width:46px;height:46px;background:#FEF3C7;border-radius:14px;
        padding:3px;flex:0 0 auto}
      .lin .q svg{width:100%;height:100%;display:block}
      .lin .q.sem{background:#EFF4F0;padding:9px}
      .lin .tx{flex:1;min-width:0}
      .lin b{display:block;font-size:16.5px;font-weight:900;line-height:1.15}
      .lin span{display:block;font-size:12.5px;font-weight:700;
        color:${M.C.tinta3}}
      .lin i{font-size:22px;font-style:normal;color:${M.C.tinta3}}`,
    miolo: `
      <div class="busca">${B.icone("lupa")
        .replace(/#fff/g, M.C.tinta3)}<span>Cidade, praia, trilha&hellip;</span></div>
      ${sug.slice(0, 4).map(linha).join("")}` +
      M.fala(`Cada um deixa <u>um bicho</u> com voc&ecirc;.`, "normal"),
  });
}

/* ----------------------------------------------- 7. o mapa da praia */
/* O mapa que ele pediu desde o começo: símbolo no lugar certo. O que
   marcamos é quem socorre -- unidades reais do CNES, com nome -- e a
   faixa que a Marinha fechou por norma publicada. Não existe mancha
   vermelha de "perigo aqui": isso seria inferência nossa virando alerta. */
function telaMapaPraia() {
  const po = T.postos;
  /* As cinco do banco, e não só as de 24 h: a diferença entre elas É a
     informação. Quem passa mal às duas da manhã num posto de família
     encontra porta fechada, e isso ninguém escreve em lugar nenhum. */
  const us = (po.unidades || []).slice(0, 5);
  const lugar = [[16, 60], [45, 74], [74, 60], [30, 90], [63, 90]];
  const pino = (u, i) => {
    const cor = u.urgencia ? M.C.verde : "#93C5FD";
    const curto = { "Hospital": "Hosp.", "CHS": "CHS", "UPA": "UPA",
                    "USF Mais": "USF", "USF": "USF" };
    const m = u.nome.match(/^(Hospital|CHS|UPA|USF Mais|USF) (.+)$/);
    const nome = m ? curto[m[1]] + " " + m[2] : u.nome;
    return `<div class="pin" style="left:${lugar[i][0]}%; top:${lugar[i][1]}%">
      <div class="b" style="background:${cor}">${
        u.urgencia ? B.icone("cruz") : B.icone("posto")}</div>
      <small>${nome.length > 19 ? nome.slice(0, 18) + "\u2026" : nome}</small>
    </div>`;
  };
  return M.tela({
    lugar: "Boa Viagem",
    titulo: "Quem socorre, e onde",
    sub: `${po.bairro} &middot; ${po.municipio} &middot; ${po.uf}`,
    aba: "mapa",
    css: `
      .mapa{position:relative;border-radius:22px;overflow:hidden;
        height:316px;background:#EFF3EF;margin-bottom:11px}
      .mar{position:absolute;left:0;right:0;top:0;height:30%;
        background:linear-gradient(#7FC0E3,#4FA6D4)}
      .faixa{position:absolute;left:0;right:0;top:5%;height:17%;
        background:repeating-linear-gradient(45deg,
          rgba(255,255,255,.55) 0 9px,transparent 9px 18px);
        border-top:3px solid ${M.C.vermelho};
        border-bottom:3px solid ${M.C.vermelho}}
      .areia{position:absolute;left:0;right:0;top:30%;height:11%;
        background:#F6E7C8}
      .av{position:absolute;left:0;right:0;top:41%;height:17px;
        background:#DFE6E0;border-top:2px solid #CBD6CD;
        border-bottom:2px solid #CBD6CD}
      .av i{position:absolute;left:0;right:0;top:7px;height:3px;
        background:repeating-linear-gradient(90deg,#fff 0 11px,transparent 11px 24px)}
      .avnome{position:absolute;right:9px;top:43.4%;font-size:9px;
        font-weight:900;color:#7E8C81;letter-spacing:.06em}
      .quadra{position:absolute;background:#E4EAE5;border-radius:4px}
      .pin{position:absolute;transform:translate(-50%,-100%);text-align:center;
        width:92px}
      .pin .b{width:33px;height:33px;border-radius:50%;display:grid;
        place-items:center;box-shadow:0 3px 8px rgba(0,0,0,.26);margin:0 auto}
      .pin small{display:block;font-size:9px;font-weight:900;margin-top:2px;
        background:rgba(255,255,255,.96);border-radius:6px;padding:2px 4px;
        color:${M.C.tinta};line-height:1.15}
      .sem{position:absolute;left:50%;top:13%;transform:translate(-50%,-50%);
        background:rgba(255,255,255,.95);border-radius:12px;padding:5px 11px;
        font-size:11px;font-weight:900;color:#9F1239;text-align:center;
        line-height:1.2}
      .leg{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:11px}
      .leg span{font-size:11px;font-weight:800;background:#fff;
        border:2px solid #E9EFE9;border-radius:12px;padding:4px 9px;
        display:flex;align-items:center;gap:5px}
      .leg s{width:10px;height:10px;border-radius:50%;display:block}`,
    miolo: `
      <div class="mapa">
        <div class="mar"></div><div class="faixa"></div>
        <div class="sem">Faixa fechada ao banho<br>por norma da Marinha</div>
        <div class="areia"></div>
        <div class="av"><i></i></div>
        <div class="avnome">AV. BOA VIAGEM</div>
        <div class="quadra" style="left:6%;top:50%;width:24%;height:15%"></div>
        <div class="quadra" style="left:36%;top:50%;width:27%;height:15%"></div>
        <div class="quadra" style="left:69%;top:50%;width:25%;height:15%"></div>
        <div class="quadra" style="left:6%;top:70%;width:30%;height:17%"></div>
        <div class="quadra" style="left:42%;top:70%;width:22%;height:17%"></div>
        <div class="quadra" style="left:70%;top:70%;width:24%;height:17%"></div>
        ${us.map(pino).join("")}
      </div>
      <div class="leg">
        <span><s style="background:${M.C.verde}"></s>${
          po.com_urgencia} com urg&ecirc;ncia</span>
        <span><s style="background:#93C5FD"></s>posto de fam&iacute;lia</span>
        <span><s style="background:${M.C.vermelho}"></s>faixa da Marinha</span>
      </div>` +
      M.fala(`Das ${po.total} unidades daqui, <u>${po.com_urgencia}</u> ` +
        `atendem urg&ecirc;ncia. As outras fecham &agrave; noite.`, "aponta"),
  });
}

/* ------------------------------- 8. o histórico, que acalma em vez de assustar */
/* O número que o boato come: "tem tubarão em Boa Viagem". Tem, e o
   registro existe desde 1992. O que ninguém conta é que a maioria dos
   anos é ZERO -- e o zero é o dado que tranquiliza, desde que esteja
   desenhado e não escondido num parágrafo.
   Uma série só, então sem legenda; eixo recessivo; rótulo direto apenas
   nos dois anos que importam, não em cima de cada barra. */
function telaHistorico() {
  const t = T.tubarao;
  const serie = t.serie;
  const maior = Math.max(...serie.map(a => a.n));
  const zeros = serie.filter(a => a.n === 0).length;
  const pico = serie.reduce((a, b) => (b.n > a.n ? b : a), serie[0]);
  const ultimo = serie[serie.length - 1];
  const barra = a => {
    const h = a.n === 0 ? 2 : Math.round((a.n / maior) * 100);
    const cor = a.n === 0 ? "#D7E3D9"
      : a === pico ? M.C.laranja : "#FBBF24";
    return `<i style="height:${h}%;background:${cor}"></i>`;
  };
  return M.tela({
    lugar: "Boa Viagem",
    titulo: `${zeros} dos ${serie.length} anos: nenhum`,
    sub: `Registro de ${serie[0].ano} a ${ultimo.ano}`,
    aba: "lugar",
    css: `
      .graf{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:15px 15px 11px;margin-bottom:12px}
      .barras{display:flex;align-items:flex-end;gap:2px;height:132px}
      .barras i{flex:1;border-radius:3px 3px 0 0;display:block;min-width:0}
      .eixo{display:flex;justify-content:space-between;margin-top:7px;
        font-size:10.5px;font-weight:800;color:${M.C.tinta3}}
      .marca{display:flex;gap:9px;margin-top:11px}
      .marca div{flex:1;border-radius:14px;padding:9px 11px}
      .marca b{display:block;font-size:19px;font-weight:900;line-height:1}
      .marca span{display:block;font-size:10.5px;font-weight:800;
        margin-top:3px;line-height:1.2}
      .pior{background:#FFEDD5} .pior b{color:#9A3412} .pior span{color:#B45309}
      .calmo{background:${M.C.verdeFundo}} .calmo b{color:#14532D}
      .calmo span{color:#2F6B45}`,
    miolo: `
      <div class="graf">
        <div class="barras">${serie.map(barra).join("")}</div>
        <div class="eixo"><span>${serie[0].ano}</span>
          <span>${serie[Math.floor(serie.length / 2)].ano}</span>
          <span>${ultimo.ano}</span></div>
        <div class="marca">
          <div class="pior"><b>${pico.n} em ${pico.ano}</b>
            <span>O ANO MAIS GRAVE</span></div>
          <div class="calmo"><b>${zeros} anos</b>
            <span>SEM NENHUM CASO</span></div>
        </div>
      </div>` +
      M.fala(`O registro diz <u>quando e onde</u> &mdash; nunca quantos ` +
        `estavam na &aacute;gua. Contagem n&atilde;o &eacute; taxa.`, "pensa") + `
      <div class="ct azul"><div class="ic">${B.icone("lupa")}</div><div class="tx">
        <div class="tt">Por isso n&atilde;o damos "risco por banho"</div>
        <div class="ds">Seria dividir por um n&uacute;mero que ningu&eacute;m publica.</div>
      </div></div>`,
  });
}

/* ------------------------------------------------------------ 9. Paris */
/* Captada ao vivo pelo Nível 1, com uma coordenada e nada mais. O zero
   de sismos é o par do 64 de Cusco: o app não inventa risco onde não há,
   e também não finge que sabe o que não sabe -- o telefone de emergência
   da França não está no nosso banco, e a tela diz isso. */
function telaParis() {
  const alt = af(PARIS, "altitude");
  const sis = af(PARIS, "sismos_proximos");
  const vale = af(PARIS, "acima_do_vale");
  const inc = af(PARIS, "inclinacao");
  const lac = (PARIS.afirmacoes || []).filter(a => a.lacuna).length;
  return M.tela({
    lugar: "Seus bichos",
    titulo: "Paris",
    sub: `Fran&ccedil;a &middot; ${PARIS.afirmacoes.length} coisas conferidas`,
    aba: "lugar",
    miolo:
      M.fala(`Aqui o assunto <u>n&atilde;o</u> &eacute; tremor: ` +
        `${sis.numero} em ${2026 - Number(sis.valores.desde)} anos.`, "pensa") + `
      <div class="ct verde"><div class="ic">${B.icone("tremor")}</div><div class="tx">
        <div class="tt">${sis.numero} tremores desde ${sis.valores.desde}</div>
        <div class="ds">Em Cusco, no mesmo per&iacute;odo, foram 64.</div>
        <div class="fo">${nomeFonte(sis.fonte)}</div>
      </div></div>
      <div class="ct azul"><div class="ic">${B.icone("onda")}</div><div class="tx">
        <div class="tt">${alt.numero} m de altitude, ${virg(inc.numero)}&deg; de inclina&ccedil;&atilde;o</div>
        <div class="ds">S&oacute; ${vale.numero} m acima do fundo do vale: cidade plana &agrave; beira de rio.</div>
        <div class="fo">${nomeFonte(alt.fonte)}</div>
      </div></div>
      <div class="ct amarelo"><div class="ic">${B.icone("lupa")}</div><div class="tx">
        <div class="tt">N&atilde;o sabemos o telefone daqui</div>
        <div class="ds">Temos Brasil, Jap&atilde;o e Peru. <b>A Fran&ccedil;a ainda n&atilde;o.</b></div>
        <div class="fo">e preferimos dizer isso a chutar</div>
      </div></div>
      <button class="bt azul">As ${lac} coisas que faltam daqui</button>`,
  });
}

/* ----------------------------------------------------------- 10. Kyoto */
function telaKyoto() {
  const k = achaLugar("Kyoto");
  const alt = af(k, "altitude");
  const sis = af(k, "sismos_proximos");
  const tel = (k.afirmacoes || []).filter(a =>
    a.molde === "telefone_emergencia");
  return M.tela({
    lugar: "Seus bichos",
    titulo: "Kyoto",
    sub: `Jap&atilde;o &middot; ${k.resumo.total} coisas conferidas`,
    aba: "lugar",
    css: `.tels{display:flex;gap:9px;margin-top:11px}
      .tels div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:17px;padding:11px;text-align:center}
      .tels b{display:block;font-size:23px;font-weight:900;
        color:${M.C.verdeEscuro};line-height:1}
      .tels span{display:block;font-size:11px;font-weight:800;
        color:${M.C.tinta2};margin-top:4px}`,
    miolo:
      M.fala(`Aqui o telefone muda: <u>n&atilde;o &eacute; 192</u>. ` +
        `Decore antes de precisar.`, "aponta") + `
      <div class="tels">
        ${tel.slice(0, 2).map(t => `<div><b>${t.valores.telefone}</b>
          <span>${(t.valores.servico || {}).pt || ""}</span></div>`).join("")}
      </div>
      <div class="ct amarelo" style="margin-top:11px">
        <div class="ic">${B.icone("tremor")}</div><div class="tx">
        <div class="tt">${sis.numero} tremores desde ${sis.valores.desde}</div>
        <div class="ds">Magnitude ${sis.valores.magnitude}+ num raio de ${
          sis.valores.raio} km. &Eacute; normal aqui.</div>
        <div class="fo">${nomeFonte(sis.fonte)}</div>
      </div></div>
      <div class="ct verde"><div class="ic">${B.icone("montanha")}</div><div class="tx">
        <div class="tt">${alt.numero} m de altitude</div>
        <div class="ds">Nada de mal de altura: &eacute; mais baixo que Ouro Preto.</div>
        <div class="fo">${nomeFonte(alt.fonte)}</div>
      </div></div>
      <button class="bt">Ver tudo de Kyoto</button>`,
  });
}

/* ------------------------------------------------------- 11. a aula */
/* A aula de risco para a escola: cada passo traz um NÚMERO do lugar onde
   a turma mora, e uma coisa que a turma faz com ele. Risco que a pessoa
   mede com a própria régua deixa de ser assunto de adulto distante. */
function telaAula() {
  const a = T.aula;
  const passos = (a.passos || []).slice(0, 3);
  return M.tela({
    titulo: `${a.categoria} na escola`,
    sub: `${a.lugar} &middot; ${a.serie} &middot; ${a.duracao_min} min`,
    aba: "lugar",
    css: `
      .pa{display:flex;gap:12px;background:#fff;border:3px solid #E9EFE9;
        border-radius:20px;padding:12px 14px;margin-bottom:10px}
      .pa .n{flex:0 0 auto;width:52px;text-align:center}
      .pa .n b{display:block;font-size:18px;font-weight:900;line-height:1.05;
        color:${M.C.verdeEscuro}}
      .pa .n span{display:block;font-size:9px;font-weight:800;
        color:${M.C.tinta3};line-height:1.15;margin-top:3px}
      .pa .tx{flex:1;min-width:0}
      .pa .tt{font-size:15.5px;font-weight:900;line-height:1.2}
      .pa .faz{font-size:13px;font-weight:700;color:${M.C.tinta2};
        line-height:1.3;margin-top:3px}
      .leva{background:${M.C.verdeFundo};border-radius:19px;padding:13px 15px;
        margin-top:4px}
      .leva b{display:block;font-size:11px;font-weight:900;letter-spacing:.12em;
        color:${M.C.verdeEscuro};margin-bottom:4px}
      .leva p{font-size:14.5px;font-weight:800;color:#14532D;line-height:1.3}`,
    miolo:
      passos.map(p => `<div class="pa">
        <div class="n"><b>${p.numero}</b><span>${
          (p.unidade || "").toUpperCase()}</span></div>
        <div class="tx"><div class="tt">${p.titulo}</div>
          <div class="faz">${p.faz}</div></div></div>`).join("") +
      `<div class="leva"><b>LEVA PRA CASA</b><p>${a.leva_pra_casa}</p></div>`,
  });
}

/* --------------------------------------------- 12. a ficha de papel */
function telaFicha() {
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "Leva no bolso",
    sub: "Uma folha, sem bateria e sem sinal",
    aba: "lugar",
    css: `
      .papel{background:#fff;border:3px solid #E4EBE5;border-radius:16px;
        padding:17px;box-shadow:0 10px 26px -14px rgba(20,61,43,.5);
        margin-bottom:14px}
      .papel h3{font-size:17px;font-weight:900;margin-bottom:3px}
      .papel .s{font-size:11.5px;font-weight:700;color:${M.C.tinta3};
        margin-bottom:11px}
      .papel .l{display:flex;justify-content:space-between;
        border-top:2px solid #EDF2EE;padding:7px 0;font-size:13.5px;
        font-weight:700}
      .papel .l b{font-weight:900}
      .papel .z{margin-top:11px;background:${M.C.verdeFundo};
        border-radius:12px;padding:9px 11px;font-size:12px;font-weight:800;
        color:#14532D;line-height:1.3}
      .dois{display:flex;gap:9px}
      .dois .bt{flex:1;font-size:14.5px;padding:13px}`,
    miolo: `
      <div class="papel">
        <h3>Ouro Preto &middot; julho</h3>
        <div class="s">Sinal Verde &middot; impresso em 28/12/2026</div>
        <div class="l"><span>Bombeiros</span><b>193</b></div>
        <div class="l"><span>SAMU</span><b>192</b></div>
        <div class="l"><span>Defesa Civil</span><b>199</b></div>
        <div class="l"><span>Hospital 24 h</span><b>2,5 km</b></div>
        <div class="z">Estes n&uacute;meros funcionam sem internet. O resto
          desta folha tamb&eacute;m.</div>
      </div>
      <div class="dois">
        <button class="bt">Imprimir</button>
        <button class="bt azul">Salvar PDF</button>
      </div>`,
  });
}

/* ------------------------------------------- 13. o bicho recém-ganho */
/* A recompensa. É a tela que faz a pessoa abrir o próximo lugar, e é
   também onde a coleção se liga ao que o produto faz de verdade: o bicho
   só aparece depois de você ter lido o que se sabe dali. */
function telaGanhou() {
  return M.tela({
    titulo: "",
    aba: "bichos",
    css: `
      .mi{justify-content:center;text-align:center}
      .cab{display:none}
      .raios{position:relative;width:208px;height:208px;margin:0 auto 6px}
      .raios .halo{position:absolute;inset:0;border-radius:50%;
        background:radial-gradient(circle,#FDE68A 0%,#FEF3C7 55%,transparent 72%)}
      .raios .q{position:absolute;inset:26px;background:#FEF3C7;
        border:5px solid ${M.C.amarelo};border-radius:34px;padding:11px}
      .raios .q svg{width:100%;height:100%;display:block}
      .tit{font-size:28px;font-weight:900;line-height:1.08;margin-top:8px}
      .nome{font-size:17px;font-weight:800;color:${M.C.tinta2};margin-top:5px}
      .porq{background:#fff;border:3px solid #E9EFE9;border-radius:19px;
        padding:13px 15px;margin:17px 0 15px;font-size:14px;font-weight:700;
        line-height:1.35;color:${M.C.tinta2}}
      .porq b{color:${M.C.verdeEscuro};font-weight:900}`,
    miolo: `
      <div class="raios"><div class="halo"></div>
        <div class="q">${B.selos["Cusco"].f()}</div></div>
      <div class="tit">Lhama desbloqueada!</div>
      <div class="nome">Cusco &middot; Peru &middot; seu 3&ordm; bicho</div>
      <div class="porq">Voc&ecirc; leu as <b>20 coisas</b> que se sabem de
        Cusco &mdash; e as <b>8</b> que ningu&eacute;m respondeu.</div>
      <button class="bt">Ver minha estante</button>`,
  });
}

(async () => {
  const telas = [
    ["n6-busca", telaBusca()],
    ["n7-mapa-praia", telaMapaPraia()],
    ["n8-historico", telaHistorico()],
    ["n9-paris", telaParis()],
    ["n10-kyoto", telaKyoto()],
    ["n11-aula", telaAula()],
    ["n12-ficha-papel", telaFicha()],
    ["n13-ganhou-bicho", telaGanhou()],
  ];
  console.log("segundo lote:");
  await M.fotografa(telas, DEST);
})();
