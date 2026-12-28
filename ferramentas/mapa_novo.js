/* O MAPA, NO ESTILO DO REDESENHO.
 *
 * Os arquivos de site/maquete/geo/*.json guardam geometria de verdade: as
 * ruas do OpenStreetMap, a mancha da simulação oficial de cada barragem,
 * as sirenes e os pontos de encontro com código. Nada aqui é desenho
 * livre -- o que muda do mapa antigo para este é só a roupa: traço mais
 * grosso, cor viva, e símbolo redondo em vez de triângulo de perigo.
 *
 * DUAS REGRAS QUE ESTE ARQUIVO NÃO PODE QUEBRAR, e por isso estão aqui em
 * cima e não num comentário perdido:
 *
 * 1. Ponto de encontro com `publico: false` é ponto interno da mineradora.
 *    Nunca vai para o morador como destino. A função que desenha pontos
 *    filtra por `publico === true` e não aceita parâmetro para mudar isso.
 *
 * 2. Fora da mancha NÃO é "seguro", e esta palavra não aparece afirmada em
 *    lugar nenhum. O que se pode dizer é o que a simulação fez: ela não
 *    alcançou aquele ponto. A legenda diz isso com todas as letras.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const { C } = require("./bichos.js");

const GEO = path.resolve(__dirname, "..", "site", "maquete", "geo");

function cena(nome) {
  return JSON.parse(fs.readFileSync(path.join(GEO, nome + ".json"), "utf8"));
}

/* As ruas vêm em quatro níveis, do mais importante para o menos. Quanto
   maior o nível, mais fino o traço: é o que dá leitura de cidade em vez
   de emaranhado. */
const TRACO = { "1": [2.6, "#C9D4CB"], "2": [2.0, "#D3DDD5"],
                "3": [1.3, "#DDE5DE"], "4": [0.9, "#E4EBE5"] };

function ruas(camada, opacidade) {
  const n = (camada && camada.niveis) || {};
  return Object.keys(n).sort().reverse().map(k => {
    const [w, cor] = TRACO[k] || TRACO["4"];
    return `<g stroke="${cor}" stroke-width="${w}" fill="none"
      stroke-linecap="round" opacity="${opacidade || 1}">` +
      n[k].map(d => `<path d="${d}"/>`).join("") + "</g>";
  }).join("");
}

/* A mancha de cada barragem, com a cor dela. Translúcida de propósito:
   por baixo continuam as ruas, e é a rua por baixo que responde a
   pergunta "a minha casa está aí dentro?". */
const CORMANCHA = { doutor: "#FB923C", timbopeba: "#F43F5E",
                    xingu: "#A78BFA", "agua-fria": "#38BDF8" };

function mancha(lista, so, forca) {
  /* A opacidade vai NO GRUPO, não em cada path -- e isto não é detalhe de
     estilo. A mancha do Doutor são 58 formas que se sobrepõem; com
     fill-opacity por forma, cada sobreposição escurece a anterior e o
     resultado é um borrão chapado que engole as ruas. Com a opacidade no
     grupo, o navegador compõe o grupo inteiro uma vez só: a mancha fica
     translúcida de verdade e a cidade continua legível por baixo, que é
     o que responde "a minha casa está aí dentro?". */
  return (lista || []).filter(m => !so || so.includes(m.chave)).map(m => {
    const cor = CORMANCHA[m.chave] || C.laranja;
    return `<g opacity="${forca || .42}" fill="${cor}" stroke="${cor}"
      stroke-width="1.4">` +
      m.d.map(d => `<path d="${d}"/>`).join("") + "</g>";
  }).join("");
}

function sirenes(lista, limite) {
  return (lista || []).slice(0, limite || 99).map(s =>
    `<g transform="translate(${s.x} ${s.y})">
      <circle r="8.5" fill="${C.amarelo}" stroke="#fff" stroke-width="2.4"/>
      <path d="M-3 -2.6 L0.4 -2.6 L3.4 -5.4 V5.4 L0.4 2.6 H-3 Z"
        fill="${C.tinta}"/>
      <path d="M5 -2.4 Q6.8 0 5 2.4" stroke="${C.tinta}" stroke-width="1.3"
        fill="none" stroke-linecap="round"/>
    </g>`).join("");
}

/* Só os públicos. Ver a regra 1 no alto do arquivo. */
function pontosEncontro(lista) {
  return (lista || []).filter(p => p.publico === true).map(p =>
    `<g transform="translate(${p.x} ${p.y})">
      <circle r="9" fill="${C.verde}" stroke="#fff" stroke-width="2.6"/>
      <path d="M-4.2 0.4 L-1.2 3.4 L4.4 -2.8" stroke="#fff"
        stroke-width="2.4" fill="none" stroke-linecap="round"
        stroke-linejoin="round"/>
    </g>`).join("");
}

function voce(v, rotulo) {
  if (!v) return "";
  return `<g transform="translate(${v.x} ${v.y})">
    <circle r="17" fill="${C.azul}" fill-opacity=".22"/>
    <circle r="8" fill="${C.azul}" stroke="#fff" stroke-width="3"/>
    ${rotulo ? `<rect x="-26" y="12" width="52" height="17" rx="8.5"
      fill="#fff" opacity=".95"/>
      <text x="0" y="24" text-anchor="middle" font-size="11"
        font-weight="900" fill="${C.tinta}"
        font-family="Nunito,sans-serif">voc&#234;</text>` : ""}
  </g>`;
}

/* A escala. Um mapa sem escala não responde "dá para ir a pé?", que é a
   única pergunta que a pessoa faz de verdade. */
function escala(metrosPorPx, largura, altura) {
  /* A barra escolhe o passo, em vez de ser sempre 500 m. No mapa do
     centro histórico 500 m é meio quadro; no mapa do município inteiro
     vira uma barra de 9 px com um "500" ilegível ao lado -- e uma escala
     que não se lê é pior que escala nenhuma, porque ocupa o lugar dela.
     Escolhe o maior passo redondo que ainda caiba em um terço da
     largura. */
  const passos = [100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000];
  const maxPx = largura / 3;
  const alvoM = passos.filter(m => m / metrosPorPx <= maxPx).pop() || passos[0];
  const px = Math.round(alvoM / metrosPorPx);
  const x = largura - px - 14, y = altura - 16;
  return `<g>
    <rect x="${x - 6}" y="${y - 13}" width="${px + 12}" height="22" rx="7"
      fill="#fff" opacity=".88"/>
    <path d="M${x} ${y} H${x + px}" stroke="${C.tinta2}" stroke-width="2.4"
      stroke-linecap="round"/>
    <path d="M${x} ${y - 4} V${y + 4} M${x + px} ${y - 4} V${y + 4}"
      stroke="${C.tinta2}" stroke-width="2.4" stroke-linecap="round"/>
    <text x="${x + px / 2}" y="${y - 4}" text-anchor="middle" font-size="10"
      font-weight="900" fill="${C.tinta2}" font-family="Nunito,sans-serif">
      ${alvoM >= 1000 ? (alvoM / 1000) + " km" : alvoM + " m"}</text></g>`;
}

/* AS LADEIRAS.
 *
 * Cada trecho traz a inclinação medida (`i`), então o mapa pode colorir
 * por ela em vez de só mostrar rua. É a diferença entre "aqui tem rua" e
 * "esta rua sobe 30%" -- e a segunda é a que faz a pessoa calçar o tênis
 * certo. As faixas são as mesmas que a tela de números usa.
 */
function ladeiras(lista) {
  const faixa = i => i >= 20 ? ["#EA580C", 3.4]
                  : i >= 10 ? [C.laranja, 2.8]
                  : [C.verde, 2.0];
  /* as mais íngremes por último, para ficarem POR CIMA das suaves */
  return (lista || []).slice().sort((a, b) => a.i - b.i).map(t => {
    const [cor, w] = faixa(t.i);
    return `<path d="${t.d}" stroke="${cor}" stroke-width="${w}"
      fill="none" stroke-linecap="round"/>`;
  }).join("");
}

/* AS CURVAS DE NÍVEL. O que faz um mapa de trilha parecer um mapa de
   trilha, e não um rabisco: o terreno aparece. */
function curvas(c) {
  if (!c) return "";
  const linha = (d, w, op) => `<path d="${d}" stroke="#C9B998"
    stroke-width="${w}" fill="none" opacity="${op}"/>`;
  return `<g>${(c.finas || []).map(d => linha(d, 0.7, .5)).join("")}` +
    `${(c.mestras || []).map(d => linha(d, 1.4, .8)).join("")}</g>`;
}

/* A TRILHA. A nomeada é a que a pessoa vai subir; as sem nome são as
   outras do mapa, e ficam finas para não competir. O limite do parque
   entra porque "onde acaba o parque" é informação de verdade: fora dele
   não há portaria, nem horário, nem quem procurar. */
function trilhas(t, qual) {
  if (!t) return "";
  const nomeada = (t.nomeadas || []).filter(n => !qual || n.nome === qual);
  return `<g>
    ${(t.limite || []).map(d => `<path d="${d}" stroke="${C.verdeEscuro}"
      stroke-width="1.8" fill="none" stroke-dasharray="6 4" opacity=".5"/>`).join("")}
    ${(t.sem_nome || []).map(g => (Array.isArray(g) ? g : [g]).map(d =>
      `<path d="${d}" stroke="#A98D6B" stroke-width="1.5" fill="none"
        opacity=".55" stroke-linecap="round"/>`).join("")).join("")}
    ${nomeada.map(n => (n.d || []).map(d =>
      `<path d="${d}" stroke="#fff" stroke-width="6" fill="none"
        stroke-linecap="round"/>` +
      `<path d="${d}" stroke="${C.vermelho}" stroke-width="3.4" fill="none"
        stroke-linecap="round"/>`).join("")).join("")}
    ${(t.pontos || []).map(p => `<g transform="translate(${p.x} ${p.y})">
      <circle r="7" fill="${C.amarelo}" stroke="#fff" stroke-width="2.2"/>
      ${p.h ? `<text x="0" y="-11" text-anchor="middle" font-size="10"
        font-weight="900" fill="${C.tinta}"
        font-family="Nunito,sans-serif">${p.h} m</text>` : ""}
    </g>`).join("")}
  </g>`;
}

/* A ÁGUA do cânion, que é uma curva de nível: o lago de Furnas na cota
   que a grade de elevação dá. */
function agua(a) {
  if (!a) return "";
  const ds = Array.isArray(a.d) ? a.d : [a.d];
  return `<g fill="${C.agua || "#7FC0E3"}" fill-opacity=".75"
    stroke="#4FA6D4" stroke-width="1.2">` +
    ds.map(d => `<path d="${d}"/>`).join("") + "</g>";
}

function municipios(lista) {
  return (lista || []).map(m => {
    const ds = Array.isArray(m.d) ? m.d : [m.d];
    return `<g fill="#EDF2EE" stroke="#C3D2C6" stroke-width="1.6">` +
      ds.map(d => `<path d="${d}"/>`).join("") + "</g>" +
      (m.rotulo ? `<text x="${m.rotulo.x}" y="${m.rotulo.y}"
        text-anchor="middle" font-size="12" font-weight="900"
        fill="${C.tinta2}" font-family="Nunito,sans-serif"
        opacity=".75">${m.nome}</text>` : "");
  }).join("");
}

/* O SORO: o mapa de Minas pintado por quem trata, quem trata em parte e
   quem não tem nenhuma unidade. É o mapa que mostra que "ir ao hospital
   mais perto" pode ser a decisão errada. */
function soro(s) {
  if (!s) return "";
  const cor = { trata: C.verde, parcial: C.amarelo, nenhuma: "#E4EBE5" };
  const m = s.municipios || {};
  const camada = Object.keys(cor).map(k =>
    `<g fill="${cor[k]}" fill-opacity="${k === "nenhuma" ? ".9" : ".8"}"
      stroke="#fff" stroke-width=".5">` +
      (m[k] || []).map(d => `<path d="${d}"/>`).join("") + "</g>").join("");
  const a = s.a_sua;
  return camada + (a ? `<g transform="translate(${a.x} ${a.y})">
    <circle r="18" fill="${C.azul}" fill-opacity=".2"/>
    <circle r="7.5" fill="${C.azul}" stroke="#fff" stroke-width="3"/>
  </g>` : "");
}

/* OS SETORES DE PERIGO A MOVIMENTO DE MASSA, do SGB-CPRM.
 *
 * Quatro classes, e só duas pintadas forte. Pintar as quatro com a mesma
 * força transforma a cidade numa mancha só, e um mapa que diz "tudo
 * perigoso" informa menos que nenhum mapa -- a pessoa fecha e segue a
 * vida igual. Baixo e Médio ficam visíveis e recessivos; Alto e Muito
 * alto saltam, que é onde a decisão muda. */
const PERIGO = {
  "Muito alto": ["#DC2626", .5], "Alto": [C.laranja, .42],
  "Médio": ["#FCD34D", .3], "Baixo": ["#A7C4AC", .22],
};

function deslizamento(camada, so) {
  const setores = (camada && camada.setores) || {};
  /* do menos para o mais grave, para o grave ficar POR CIMA */
  return ["Baixo", "Médio", "Alto", "Muito alto"]
    .filter(k => setores[k] && (!so || so.includes(k)))
    .map(k => {
      const [cor, op] = PERIGO[k];
      return `<g fill="${cor}" fill-opacity="${op}" stroke="${cor}"
        stroke-width="1.1" stroke-opacity=".8">` +
        setores[k].map(d => `<path d="${d}"/>`).join("") + "</g>";
    }).join("");
}

/* OS PONTOS DA CIDADE: rodoviária, praça, igreja, mirante. Não são risco
   -- são âncora. Um mapa sem um lugar que a pessoa reconheça não ajuda
   ninguém a se situar, e situar-se é metade de decidir. */
const PONTO = { servico: ["#A78BFA", "posto"], praca: ["#4ADE80", "estrela"],
                igreja: ["#94A89C", "estrela"], turismo: ["#38BDF8", "montanha"] };

function pontosCidade(camada, so, evitar, janela) {
  /* O ponto fica sempre; o RÓTULO cai quando esbarra em outro ou no
     marcador do "você". Em Ouro Preto a rodoviária, a praça e o museu
     estão a dezenas de metros um do outro, e os três nomes juntos viram
     uma mancha de texto por cima justamente do ponto mais importante da
     tela. Um nome ilegível não informa menos que nenhum: informa errado,
     porque faz o mapa parecer quebrado. */
  const itens = (camada && camada.itens) || [];
  const postos = evitar ? [[evitar.x, evitar.y, 30]] : [];
  return itens.filter(p => !so || so.includes(p.tipo)).map(p => {
    const [cor] = PONTO[p.tipo] || ["#94A89C"];
    const largura = Math.max(26, (p.curto || "").length * 4.6);
    /* e o rótulo também não pode estourar a moldura: meio nome cortado
       na borda lê como mapa quebrado, não como mapa cheio */
    const cabe = !janela ||
      (p.x - largura / 2 > janela.x + 2 &&
       p.x + largura / 2 < janela.x + janela.w - 2 &&
       p.y - 16 > janela.y + 2);
    const livre = p.curto && cabe && !postos.some(([x, y, r]) =>
      Math.abs(p.x - x) < (r + largura) / 2 && Math.abs(p.y - y) < 22);
    if (livre) postos.push([p.x, p.y, largura]);
    return `<g transform="translate(${p.x} ${p.y})">
      <circle r="7" fill="${cor}" stroke="#fff" stroke-width="2.4"/>
      ${livre ? `<text x="0" y="-11" text-anchor="middle" font-size="9.5"
        font-weight="900" fill="${C.tinta}" font-family="Nunito,sans-serif"
        stroke="#fff" stroke-width="2.8" paint-order="stroke"
        >${p.curto}</text>` : ""}
    </g>`;
  }).join("");
}

/* Monta o SVG inteiro. `janela` recorta um pedaço da cena, em px da
   própria cena, para caber na tela do celular sem virar borrão. */
function desenha(nomeCena, opcoes) {
  const o = opcoes || {};
  const c = cena(nomeCena);
  const j = o.janela || { x: 0, y: 0, w: c.px[0], h: c.px[1] };
  const L = c.camadas;
  const corpo =
    (o.municipios === false ? "" : municipios(L.municipios)) +
    (o.curvas === false ? "" : curvas(L.curvas)) +
    (o.agua === false ? "" : agua(L.agua)) +
    (o.soro === false ? "" : soro(L.soro)) +
    (o.mancha === false ? "" : mancha(L.mancha, o.soMancha, o.forcaMancha)) +
    (o.ruas === false ? "" : ruas(L.ruas)) +
    (o.ladeiras === false ? "" : ladeiras(L.ladeiras)) +
    (o.deslizamento === false ? "" : deslizamento(L.deslizamento, o.soPerigo)) +
    (o.trilhas === false ? "" : trilhas(L.trilhas, o.trilha)) +
    (o.pontosCidade ? pontosCidade(L.pontos_cidade, o.soPontos,
       o.voce === false ? null : c.voce, j) : "") +
    (o.pontos === false ? "" : pontosEncontro(L.pontos_encontro)) +
    (o.sirenes === false ? "" : sirenes(L.sirenes)) +
    (o.voce === false ? "" : voce(c.voce, o.rotuloVoce !== false)) +
    (o.extra || "");
  return `<svg viewBox="${j.x} ${j.y} ${j.w} ${j.h}"
    width="100%" height="100%" preserveAspectRatio="xMidYMid slice"
    style="display:block;background:${o.fundo || "#F4F8F4"}">
    ${corpo}
    ${o.escala === false ? "" : escala(c.metros_por_px, j.x + j.w, j.y + j.h)}
  </svg>`;
}

module.exports = { cena, desenha, ruas, mancha, sirenes, ladeiras,
                   deslizamento, PERIGO,
                   pontosCidade, PONTO,
                   curvas, trilhas, agua, municipios, soro,
                   pontosEncontro, voce, escala, CORMANCHA };
