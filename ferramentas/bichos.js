/* OS BICHOS.
 *
 * O app era bonito e sem graça: cara de folheto de prefeitura. Quem vai
 * viajar não abre folheto de prefeitura.
 *
 * A ideia que resolveu duas coisas de uma vez: o SELO DE CADA LUGAR É UM
 * BICHO DE LÁ. Colecionar bicho é colecionar lugar -- e um bicho local
 * funciona em Ouro Preto do mesmo jeito que em Cusco ou em Bangkok, o que
 * resolve a internacionalização sem inventar um mascote "mundial" que não
 * é de parte nenhuma.
 *
 * O SAGUI é o guia: ele viaja com você e está em toda tela. Em cada lugar
 * encontra o bicho de lá, e é esse bicho que vira o selo da estante.
 *
 * TRAÇO: chapado, cor forte, sem gradiente nem sombra. O que faz um
 * bicho ficar fofo não é detalhe, são três coisas:
 *   - cabeça grande em relação ao corpo (proporção de filhote)
 *   - olho grande, redondo, com um ponto de luz
 *   - nada de canto vivo
 *
 * Cada função devolve só o <svg>, em viewBox 100x100, para servir em
 * qualquer tamanho.
 */
"use strict";

/* A paleta nova: a mesma semântica de sempre (marca = a gente sabe e tem
   resposta, azul = lacuna declarada, âmbar = atenção, vermelho = SÓ
   urgente), com saturação de app e não de relatório. */
const C = {
  // A MARCA: ardosia e ambar. O verde saiu em 28/12/2026, a pedido do
  // dono do projeto -- saiu de onde era identidade, nao de onde era
  // significado. O azul continua sendo a lacuna e o vermelho continua
  // sendo so a emergencia: sao a chave de leitura do app inteiro, e a
  // cor da marca tem de ficar longe das duas. O ambar fica.
  marca: "#F59E0B",        // preenchimento: selo, aba ativa, botao
  marcaEsc: "#B45309",     // a cor que ESCREVE -- 5,02:1 no branco
  marcaFundo: "#FEF3C7",   // fundo do cartao de dado
  sobreMarca: "#452006",   // a tinta por cima do ambar -- 6,69:1
  // o fundo escuro: barra do app, cartaz de abertura, tela de noite
  base: "#1E293B", baseClara: "#334155", claro: "#FDE68A",

  azul: "#38BDF8", azulEscuro: "#0369A1", azulFundo: "#E0F2FE",
  amarelo: "#FACC15", laranja: "#FB923C", vermelho: "#F43F5E",
  roxo: "#A78BFA", rosa: "#FB7185",
  tinta: "#0F172A", tinta2: "#475569", tinta3: "#5B6676",
  branco: "#FFFFFF", creme: "#FFF7E6",
};

/* O olho, que é o que dá vida. Um branco grande, pupila preta grande, e
   um ponto de luz em cima à esquerda -- sempre do mesmo lado, senão os
   dois olhos parecem olhar para lugares diferentes. */
function olho(x, y, r, olhando) {
  const dx = (olhando || 0) * r * 0.22;
  return `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff"/>` +
    `<circle cx="${x + dx}" cy="${y + r * 0.08}" r="${r * 0.62}" fill="${C.tinta}"/>` +
    `<circle cx="${x + dx - r * 0.2}" cy="${y - r * 0.26}" r="${r * 0.2}" fill="#fff"/>`;
}

/* A PERNA.
 *
 * Elas eram <rect> de canto arredondado: um palito, sem pé, do mesmo tom
 * do corpo ou mais escuro. Palito nenhum é fofo, e no guará havia TRÊS,
 * de alturas diferentes, o que lia como defeito e não como bicho.
 *
 * O que faz um personagem parecer bonitinho é a proporção de filhote:
 * cabeça grande, corpo redondo, membros CURTOS e grossos, e um pé
 * arredondado maior que a perna -- é o pé que tira o ar de palito.
 * Então aqui a perna é curta, a pata é uma elipse mais larga que ela, e
 * as duas ficam sempre em par.
 */
function pernas(opcoes) {
  const o = opcoes || {};
  const y = o.y, alt = o.alt || 11, w = o.w || 10;
  const cor = o.cor, pe = o.pe || cor;
  return (o.x || []).map(x =>
    `<rect x="${x - w / 2}" y="${y}" width="${w}" height="${alt}"
       rx="${w / 2}" fill="${cor}"/>` +
    `<ellipse cx="${x}" cy="${y + alt}" rx="${w * 0.66}" ry="${w * 0.38}"
       fill="${pe}"/>`).join("");
}

/* A MÃO.
 *
 * Era um círculo na ponta do braço, e lia como cotonete. Uma mão só
 * parece mão quando tem a forma do emoji 👉: a palma com os dedos
 * fechados é um bloco arredondado, UM dedo sai dele esticado, e o
 * polegar aparece de lado. O que diz "está apontando" é o contorno,
 * não o tamanho.
 *
 * `vira` gira a mão em torno do pulso: 0 aponta para a direita.
 */
function mao(x, y, vira, cor, pele) {
  const c = cor, p = pele || cor;
  return `<g transform="translate(${x} ${y}) rotate(${vira || 0})">
    <rect x="-9" y="-7" width="13" height="14" rx="5.5" fill="${c}"/>
    <path d="M-7 -7 Q-3 -11.5 1.5 -9 Q3.5 -7.6 2 -5.4 Z" fill="${p}"/>
    <rect x="1" y="-2.8" width="13.5" height="5.6" rx="2.8" fill="${p}"/>
    <path d="M-5.5 1.4 H2.5 M-5.5 4.6 H1.5" stroke="${c}"
      stroke-width="1.5" stroke-linecap="round" opacity=".4"/>
  </g>`;
}

function sorriso(x, y, w) {
  return `<path d="M${x - w} ${y} Q${x} ${y + w * 0.85} ${x + w} ${y}" ` +
    `stroke="${C.tinta}" stroke-width="3" fill="none" stroke-linecap="round"/>`;
}

const svg = (corpo, extra) =>
  `<svg viewBox="0 0 100 100" ${extra || ""} xmlns="http://www.w3.org/2000/svg">${corpo}</svg>`;

/* ---------------------------------------------------------------- o guia */

/* O SAGUI. Mico-estrela, que é o bicho que todo mineiro já viu no quintal
   e todo turista acha lindo. Os tufos brancos nas orelhas são a marca
   dele: sem eles vira macaco genérico. */
function sagui(opcoes) {
  const o = opcoes || {};
  const ol = o.olhando || 0;
  /* Os tufos vão DEPOIS da cabeça, por cima e para fora dela. Na primeira
     versão foram desenhados antes e o círculo da cabeça os cobriu: sem os
     tufos, o mico-estrela vira macaco genérico de emoji. */
  return svg(`
    <ellipse cx="50" cy="76" rx="20" ry="18" fill="#A78262"/>
    <ellipse cx="50" cy="80" rx="12" ry="11" fill="#D9C3A5"/>
    ${o.braco || ""}
    <circle cx="50" cy="44" r="25" fill="#A78262"/>
    <path d="M27 30 Q14 18 12 32 Q10 46 24 48 Q20 38 27 30 Z" fill="#fff"/>
    <path d="M73 30 Q86 18 88 32 Q90 46 76 48 Q80 38 73 30 Z" fill="#fff"/>
    <path d="M24 34 Q17 27 16 35 Q16 42 25 43 Z" fill="#F0EBE2"/>
    <path d="M76 34 Q83 27 84 35 Q84 42 75 43 Z" fill="#F0EBE2"/>
    <circle cx="50" cy="48" r="18.5" fill="#E8D5BC"/>
    ${olho(41.5, 45, 7.2, ol)}${olho(58.5, 45, 7.2, ol)}
    <ellipse cx="50" cy="56.5" rx="3.2" ry="2.4" fill="${C.tinta}"/>
    ${sorriso(50, 61, 5.6)}
    ${o.acessorio || ""}`);
}

/* As poses. O mesmo bicho, o mínimo mudado -- um app que redesenha o
   mascote inteiro a cada estado fica incoerente e custa caro. */
const saguiNormal = () => sagui({});
const saguiCasaco = () => sagui({ acessorio:
  /* o gorro é desenhado por último, por cima dos tufos */
  `<path d="M30 74 Q50 66 70 74 L70 94 Q50 99 30 94 Z" fill="${C.vermelho}"/>` +
  `<path d="M50 69 V96" stroke="#fff" stroke-width="2.2" opacity=".6"/>` +
  `<ellipse cx="50" cy="25" rx="27" ry="8" fill="#E11D48"/>` +
  `<path d="M24 25 Q28 4 50 4 Q72 4 76 25 Z" fill="${C.vermelho}"/>` +
  `<circle cx="50" cy="4" r="5.5" fill="#fff"/>`});
/* O braço sai do OMBRO e sobe: na primeira versão era uma barra solta ao
   lado da cara, que parecia um cotonete. */
const saguiAponta = () => sagui({ olhando: 1, braco:
  `<path d="M66 74 Q82 72 86 56" stroke="#A78262" stroke-width="9" ` +
  `fill="none" stroke-linecap="round"/>` +
  mao(87, 50, -62, "#A78262", "#C19A77")});
const saguiPensa = () => sagui({ olhando: -1, acessorio:
  `<circle cx="78" cy="22" r="5.5" fill="${C.azul}" opacity=".55"/>` +
  `<circle cx="88" cy="13" r="3.2" fill="${C.azul}" opacity=".4"/>` +
  `<text x="78" y="26" font-size="8" font-family="sans-serif" ` +
  `font-weight="700" fill="#fff" text-anchor="middle">?</text>`});

/* ------------------------------------------------- os selos, um por lugar */

/* LHAMA -- Cusco, Peru. */
function lhama() {
  return svg(`
    <ellipse cx="50" cy="70" rx="25" ry="22" fill="#F5E6D3"/>
    ${pernas({ x: [38, 62], y: 84, alt: 10, w: 11,
               cor: "#E8D6BF", pe: "#D4BE9F" })}
    <path d="M25 62 Q50 55 75 62 L75 76 Q50 83 25 76 Z" fill="${C.vermelho}"/>
    <path d="M25 67 H75" stroke="${C.amarelo}" stroke-width="4"/>
    <path d="M25 73 H75" stroke="${C.azul}" stroke-width="3.5"/>
    <ellipse cx="31" cy="20" rx="7" ry="13" fill="#F5E6D3" transform="rotate(-13 31 20)"/>
    <ellipse cx="69" cy="20" rx="7" ry="13" fill="#F5E6D3" transform="rotate(13 69 20)"/>
    <ellipse cx="31" cy="21" rx="3.4" ry="8" fill="#E3C9AC" transform="rotate(-13 31 21)"/>
    <ellipse cx="69" cy="21" rx="3.4" ry="8" fill="#E3C9AC" transform="rotate(13 69 21)"/>
    <ellipse cx="50" cy="38" rx="23" ry="24" fill="#FFF8EE"/>
    <path d="M29 28 Q50 18 71 28 Q62 24 50 25 Q38 24 29 28 Z" fill="#F0DCC4"/>
    <ellipse cx="50" cy="50" rx="13" ry="11" fill="#F0DCC4"/>
    ${olho(41, 36, 7)}${olho(59, 36, 7)}
    <ellipse cx="45" cy="48" rx="2.3" ry="1.8" fill="${C.tinta}"/>
    <ellipse cx="55" cy="48" rx="2.3" ry="1.8" fill="${C.tinta}"/>
    ${sorriso(50, 54, 5)}`);
}

/* TUCANO -- Capitólio, Minas. O bico é metade do bicho. */
function tucano() {
  return svg(`
    <ellipse cx="44" cy="64" rx="26" ry="28" fill="#20202A"/>
    <path d="M26 54 Q20 70 26 84 Q34 76 36 62 Z" fill="#3A3A48"/>
    <ellipse cx="44" cy="68" rx="17" ry="19" fill="#FFF8EE"/>
    <path d="M44 50 Q58 46 62 56 Q56 58 48 56 Z" fill="${C.amarelo}"/>
    ${pernas({ x: [38, 52], y: 88, alt: 8, w: 8,
               cor: C.laranja, pe: C.amarelo })}
    <circle cx="48" cy="38" r="19" fill="#20202A"/>
    <path d="M62 30 Q94 26 96 42 Q92 56 62 50 Q58 40 62 30 Z" fill="${C.laranja}"/>
    <path d="M62 34 Q86 32 93 40" stroke="${C.amarelo}" stroke-width="5"
      fill="none" stroke-linecap="round"/>
    <path d="M70 48 Q84 50 93 45" stroke="#C2410C" stroke-width="3.5"
      fill="none" stroke-linecap="round"/>
    <ellipse cx="52" cy="34" rx="11" ry="10" fill="#7DD3FC"/>
    ${olho(53, 34, 7, 1)}`);
}

/* CARANGUEJO -- Boa Viagem, Recife. */
function caranguejo() {
  return svg(`
    <ellipse cx="50" cy="56" rx="30" ry="23" fill="#FB7185"/>
    <ellipse cx="50" cy="52" rx="24" ry="16" fill="#FDA4AF"/>
    <circle cx="20" cy="34" r="9" fill="#FB7185"/>
    <circle cx="80" cy="34" r="9" fill="#FB7185"/>
    <path d="M20 34 L14 26 M20 34 L26 26" stroke="#FB7185" stroke-width="7" stroke-linecap="round"/>
    <path d="M80 34 L74 26 M80 34 L86 26" stroke="#FB7185" stroke-width="7" stroke-linecap="round"/>
    <path d="M26 70 Q16 78 15 88 M40 76 Q34 86 33 94
             M60 76 Q66 86 67 94 M74 70 Q84 78 85 88"
      stroke="#FB7185" stroke-width="6.5" fill="none" stroke-linecap="round"/>
    ${olho(40, 48, 7)}${olho(60, 48, 7)}
    ${sorriso(50, 62, 7)}`);
}

/* RAPOSA -- Kyoto, Japão. A kitsune dos santuários. */
function raposa() {
  return svg(`
    <ellipse cx="50" cy="72" rx="23" ry="20" fill="#FB923C"/>
    <ellipse cx="50" cy="78" rx="14" ry="13" fill="#FFF8EE"/>
    <path d="M78 78 Q96 70 92 52 Q84 64 74 68 Z" fill="#FB923C"/>
    <path d="M90 56 Q94 64 88 70" stroke="#FFF8EE" stroke-width="6" fill="none" stroke-linecap="round"/>
    <path d="M28 30 L24 8 L44 22 Z" fill="#FB923C"/>
    <path d="M72 30 L76 8 L56 22 Z" fill="#FB923C"/>
    <path d="M30 27 L28 15 L40 24 Z" fill="${C.rosa}"/>
    <path d="M70 27 L72 15 L60 24 Z" fill="${C.rosa}"/>
    <circle cx="50" cy="42" r="25" fill="#FB923C"/>
    <ellipse cx="50" cy="52" rx="17" ry="14" fill="#FFF8EE"/>
    ${olho(41, 40, 7)}${olho(59, 40, 7)}
    <ellipse cx="50" cy="52" rx="3.6" ry="2.8" fill="${C.tinta}"/>
    ${sorriso(50, 57, 5.5)}`);
}

/* ELEFANTE -- Bangkok, Tailândia. */
function elefante() {
  return svg(`
    <ellipse cx="50" cy="72" rx="27" ry="21" fill="#A5B4CB"/>
    ${pernas({ x: [36, 64], y: 85, alt: 10, w: 15,
               cor: "#64748B", pe: "#8294AB" })}
    <ellipse cx="19" cy="42" rx="15" ry="18" fill="#8294AB"/>
    <ellipse cx="81" cy="42" rx="15" ry="18" fill="#8294AB"/>
    <ellipse cx="19" cy="43" rx="8" ry="11" fill="#C3A0AF"/>
    <ellipse cx="81" cy="43" rx="8" ry="11" fill="#C3A0AF"/>
    <circle cx="50" cy="42" r="26" fill="#A5B4CB"/>
    <path d="M50 58 Q46 78 54 88 Q64 92 66 80" stroke="#7E90A8"
      stroke-width="13" fill="none" stroke-linecap="round"/>
    <path d="M45 66 H55 M45.5 73 H56 M48 80 H59" stroke="#6B7D96"
      stroke-width="2" stroke-linecap="round" opacity=".7"/>
    <path d="M38 62 Q34 70 36 76" stroke="#FFF8EE" stroke-width="5"
      fill="none" stroke-linecap="round"/>
    <path d="M62 62 Q66 70 64 76" stroke="#FFF8EE" stroke-width="5"
      fill="none" stroke-linecap="round"/>
    ${olho(40, 38, 7)}${olho(60, 38, 7)}
    <path d="M24 24 Q50 14 76 24" stroke="${C.amarelo}" stroke-width="5.5"
      fill="none" stroke-linecap="round"/>
    <circle cx="50" cy="16" r="5.5" fill="${C.laranja}"/>`);
}

/* LOBO-GUARÁ -- Ouro Preto. O sagui é o GUIA: ele viaja com a pessoa e
   está em toda tela, então não pode ser também o selo de um lugar, senão
   a estante começa com o prêmio que você já tinha. O guará é o bicho de
   Minas: pelo vermelho, pernas pretas compridas, orelhas enormes. */
function guara() {
  return svg(`
    <path d="M72 78 Q92 76 94 60" stroke="#C2410C" stroke-width="11"
      fill="none" stroke-linecap="round"/>
    <path d="M94 64 Q96 56 92 50" stroke="#FFF1E4" stroke-width="9"
      fill="none" stroke-linecap="round"/>
    <ellipse cx="50" cy="68" rx="25" ry="21" fill="#C2410C"/>
    ${pernas({ x: [41, 59], y: 82, alt: 13, w: 11,
               cor: "#2B2420", pe: "#3D342E" })}
    <ellipse cx="50" cy="72" rx="15" ry="13" fill="#F6C9A8"/>
    <ellipse cx="29" cy="18" rx="9" ry="14" fill="#C2410C" transform="rotate(-16 29 18)"/>
    <ellipse cx="71" cy="18" rx="9" ry="14" fill="#C2410C" transform="rotate(16 71 18)"/>
    <ellipse cx="29" cy="20" rx="4.6" ry="8.6" fill="#F6C9A8" transform="rotate(-16 29 20)"/>
    <ellipse cx="71" cy="20" rx="4.6" ry="8.6" fill="#F6C9A8" transform="rotate(16 71 20)"/>
    <ellipse cx="50" cy="38" rx="24" ry="23" fill="#C2410C"/>
    <path d="M38 24 Q50 18 62 24 Q50 22 38 24 Z" fill="#2B2420" opacity=".35"/>
    <ellipse cx="50" cy="52" rx="14" ry="12" fill="#FFF1E4"/>
    ${olho(41, 36, 7)}${olho(59, 36, 7)}
    <ellipse cx="50" cy="49" rx="3.8" ry="3" fill="${C.tinta}"/>
    ${sorriso(50, 55, 5.5)}`);
}

/* ONÇA, para Mariana e o quadrilátero. */
function onca() {
  return svg(`
    <ellipse cx="50" cy="72" rx="24" ry="20" fill="${C.amarelo}"/>
    <circle cx="36" cy="68" r="3.4" fill="#8A6A12"/><circle cx="58" cy="64" r="3" fill="#8A6A12"/>
    <circle cx="48" cy="80" r="3.2" fill="#8A6A12"/><circle cx="64" cy="78" r="2.8" fill="#8A6A12"/>
    <circle cx="30" cy="25" r="10" fill="${C.amarelo}"/>
    <circle cx="70" cy="25" r="10" fill="${C.amarelo}"/>
    <circle cx="30" cy="25" r="5" fill="${C.rosa}"/>
    <circle cx="70" cy="25" r="5" fill="${C.rosa}"/>
    <circle cx="50" cy="42" r="26" fill="${C.amarelo}"/>
    <circle cx="33" cy="30" r="3.4" fill="#8A6A12"/><circle cx="67" cy="30" r="3.4" fill="#8A6A12"/>
    <circle cx="30" cy="48" r="3" fill="#8A6A12"/><circle cx="70" cy="48" r="3" fill="#8A6A12"/>
    <ellipse cx="50" cy="52" rx="16" ry="12" fill="#FFF8EE"/>
    ${olho(41, 40, 7)}${olho(59, 40, 7)}
    <path d="M44 50 Q50 55 56 50 Z" fill="${C.tinta}"/>
    <path d="M50 54 V58 M50 58 Q44 62 40 58 M50 58 Q56 62 60 58"
      stroke="${C.tinta}" stroke-width="2.4" fill="none" stroke-linecap="round"/>`);
}

/* PINGUIM -- Ushuaia / Patagônia, para mostrar o outro extremo do mapa. */
function pinguim() {
  return svg(`
    <ellipse cx="50" cy="58" rx="26" ry="33" fill="#0F172A"/>
    <ellipse cx="50" cy="63" rx="17" ry="26" fill="#FFF8EE"/>
    <ellipse cx="21" cy="58" rx="7" ry="18" fill="#0F172A" transform="rotate(12 21 58)"/>
    <ellipse cx="79" cy="58" rx="7" ry="18" fill="#0F172A" transform="rotate(-12 79 58)"/>
    <ellipse cx="38" cy="94" rx="10" ry="5" fill="${C.laranja}"/>
    <ellipse cx="62" cy="94" rx="10" ry="5" fill="${C.laranja}"/>
    ${olho(41, 40, 7)}${olho(59, 40, 7)}
    <path d="M44 52 L50 60 L56 52 Z" fill="${C.laranja}"/>`);
}

/* CAMELO -- Marrakech, Marrocos. */
function camelo() {
  return svg(`
    <ellipse cx="44" cy="72" rx="28" ry="19" fill="#D9A760"/>
    <path d="M18 66 Q24 40 36 44 Q42 48 44 62 Z" fill="#E8C089"/>
    <path d="M42 64 Q50 38 62 44 Q68 50 68 64 Z" fill="#E8C089"/>
    ${pernas({ x: [29, 56], y: 86, alt: 11, w: 11,
               cor: "#C4934D", pe: "#AD7F3E" })}
    <path d="M64 66 Q72 48 72 38" stroke="#D9A760" stroke-width="16"
      fill="none" stroke-linecap="round"/>
    <path d="M24 64 Q42 58 58 64 L58 76 Q42 82 24 76 Z" fill="${C.vermelho}"/>
    <path d="M24 69 H58" stroke="${C.amarelo}" stroke-width="3.5"/>
    <ellipse cx="63" cy="22" rx="5.5" ry="8" fill="#C4934D" transform="rotate(-24 63 22)"/>
    <ellipse cx="89" cy="25" rx="5" ry="7" fill="#C4934D" transform="rotate(20 89 25)"/>
    <ellipse cx="76" cy="31" rx="20" ry="18" fill="#E8C089"/>
    <ellipse cx="82" cy="41" rx="11" ry="8.5" fill="#D9A760"/>
    ${olho(68, 26, 6.5)}${olho(85, 26, 6)}
    <ellipse cx="78" cy="39" rx="2.3" ry="1.8" fill="${C.tinta}"/>
    <ellipse cx="86" cy="39" rx="2.3" ry="1.8" fill="${C.tinta}"/>
    ${sorriso(82, 45, 4.5)}`);
}

/* GATO PRETO -- Paris. O chat noir de Montmartre, que saiu do cabaré da
   rue Victor-Massé e virou cartaz: é da cidade mesmo, não é boina
   pendurada num bicho qualquer. Olho marca porque preto sobre preto
   some. */
function gato() {
  return svg(`
    <path d="M74 76 Q92 74 90 56" stroke="#2B2B33" stroke-width="10"
      fill="none" stroke-linecap="round"/>
    <ellipse cx="50" cy="70" rx="24" ry="22" fill="#2B2B33"/>
    ${pernas({ x: [39, 61], y: 84, alt: 10, w: 11,
               cor: "#2B2B33", pe: "#1A1A22" })}
    <path d="M27 60 Q50 54 73 60 L73 70 Q50 76 27 70 Z" fill="${C.vermelho}"/>
    <path d="M30 20 L25 3 L45 15 Z" fill="#2B2B33"/>
    <path d="M70 20 L75 3 L55 15 Z" fill="#2B2B33"/>
    <path d="M32 19 L29 9 L40 17 Z" fill="#6E4B5C"/>
    <path d="M68 19 L71 9 L60 17 Z" fill="#6E4B5C"/>
    <ellipse cx="50" cy="38" rx="25" ry="23" fill="#2B2B33"/>
    <ellipse cx="41" cy="35" r="8" rx="8" ry="8.5" fill="#FCD34D"/>
    <ellipse cx="59" cy="35" r="8" rx="8" ry="8.5" fill="#FCD34D"/>
    <ellipse cx="41" cy="36" rx="3.4" ry="7" fill="${C.tinta}"/>
    <ellipse cx="59" cy="36" rx="3.4" ry="7" fill="${C.tinta}"/>
    <circle cx="38.6" cy="31.5" r="2.1" fill="#fff"/>
    <circle cx="56.6" cy="31.5" r="2.1" fill="#fff"/>
    <path d="M46 48 L50 52 L54 48 Z" fill="#F9A8D4"/>
    <path d="M50 52 V55 M50 55 Q45 59 41 55 M50 55 Q55 59 59 55"
      stroke="#8E8E9B" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    <path d="M24 44 H12 M24 49 H13 M76 44 H88 M76 49 H87"
      stroke="#8E8E9B" stroke-width="2" stroke-linecap="round"/>`);
}

/* QUATI -- Petrópolis, Rio de Janeiro. O bicho que toda família que sobe
   a serra encontra no estacionamento, e que por isso ninguém tem medo de
   ver na tela. Marca dele: o focinho comprido virado para cima e o rabo
   LISTRADO em pé feito antena -- sem o rabo listrado vira furão. */
function quati() {
  return svg(`
    <path d="M78 74 Q92 58 86 34 Q84 24 78 20" stroke="#8A6A4F"
      stroke-width="9" fill="none" stroke-linecap="round"/>
    ${[30, 42, 54, 66].map(y =>
      `<path d="M${84 + (y > 50 ? 1.5 : 0)} ${y} q4.6 -1.4 5.6 -5"
        stroke="#F3E3CE" stroke-width="5" fill="none"
        stroke-linecap="round" opacity=".9"/>`).join("")}
    <ellipse cx="48" cy="68" rx="25" ry="20" fill="#A47C57"/>
    ${pernas({ x: [34, 60], y: 83, alt: 10, w: 10,
               cor: "#8A6A4F", pe: "#6E543F" })}
    <ellipse cx="40" cy="40" rx="20" ry="18" fill="#B98F66"/>
    <path d="M24 30 Q20 20 28 20 Q34 21 35 29 Z" fill="#8A6A4F"/>
    <path d="M53 29 Q58 19 62 25 Q64 30 58 35 Z" fill="#8A6A4F"/>
    <path d="M38 44 Q24 50 16 44 Q14 41 18 39 Q28 36 38 38 Z" fill="#C9A47C"/>
    <ellipse cx="17" cy="41" rx="3.6" ry="3" fill="${C.tinta}"/>
    ${olho(34, 36, 6.5)}${olho(49, 36, 6.5)}
    <path d="M30 29 Q34 26 39 28 M45 28 Q50 26 54 29" stroke="#8A6A4F"
      stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".7"/>`);
}

/* PAPAGAIO-DO-MAR -- Reykjavík, Islândia. Puffin.
 *
 * Quinta tentativa, e a primeira que é um papagaio-do-mar.
 *
 * As quatro anteriores erraram a MESMA coisa de quatro jeitos: todas
 * trataram o bico como algo que PENDE da cara. Saiu máscara
 * cirúrgica, saiu cenoura, saiu copo, e na quarta saiu um babador
 * laranja pendurado abaixo do queixo, com os olhos boiando acima dele.
 *
 * O bico do puffin não pende. Ele é PARTE DA CARA: nasce no meio
 * dela, na altura dos olhos, e termina na linha do queixo, dentro do
 * contorno da cabeça. Essa é a frase que resolveu o bicho, e as
 * quatro versões ruins são a prova de que ela não era óbvia.
 *
 * O que o faz ler como puffin, e não como pinguim pintado:
 *
 *   triangular, de ponta-cabeça   largo em cima, afinando para baixo,
 *                                 com a ponta arredondada
 *   três faixas                   cinza onde encosta na cara, amarelo
 *                                 no meio, laranja na ponta
 *   base estreita                 13,6 de largura contra 38 de cara.
 *                                 Mais que isso vira sobrancelha e
 *                                 engole os olhos -- foi o erro da
 *                                 rodada em que o bico finalmente
 *                                 ficou certo e a cara sumiu
 *   olhos de fora do bico         pequenos, escuros, nos cantos
 *
 * Testada uma marca cinza atrás do olho, que o bicho real tem: num
 * desenho chapado ela lê como lágrima. Fora.
 */
function puffin() {
  const bico = `
    <path d="M43.2 30 Q50 27.4 56.8 30 Q59 40.5 55.4 48
             Q50 52.4 44.6 48 Q41 40.5 43.2 30 Z" fill="#EE6A12"/>
    <path d="M43.2 30 Q50 27.4 56.8 30 L57.3 35.5
             Q50 32.7 42.7 35.5 Z" fill="#8C97A6"/>
    <path d="M42.7 35.5 Q50 32.7 57.3 35.5 L57.8 40.5
             Q50 37.5 42.2 40.5 Z" fill="#FBBF24"/>
    <path d="M45.6 46.8 Q50 49.2 54.4 46.8" stroke="#C2560C"
      stroke-width="1.4" fill="none" stroke-linecap="round" opacity=".5"/>`;
  return svg(`
    <ellipse cx="38" cy="95" rx="9" ry="4.2" fill="#F2731A"/>
    <ellipse cx="62" cy="95" rx="9" ry="4.2" fill="#F2731A"/>
    <ellipse cx="50" cy="73" rx="22" ry="21" fill="#23262E"/>
    <ellipse cx="50" cy="77" rx="13" ry="15" fill="#FFFCF5"/>
    <ellipse cx="27" cy="71" rx="5.5" ry="12" fill="#23262E"
      transform="rotate(13 27 71)"/>
    <ellipse cx="73" cy="71" rx="5.5" ry="12" fill="#23262E"
      transform="rotate(-13 73 71)"/>
    <ellipse cx="50" cy="37" rx="25" ry="24" fill="#23262E"/>
    <path d="M50 19 Q32 20 31 37 Q31 49 50 51 Q69 49 69 37
             Q68 20 50 19 Z" fill="#EFEDE6"/>
    ${olho(38.2, 29.5, 3.6)}${olho(61.8, 29.5, 3.6)}
    ${bico}`);
}


/* BOTO-COR-DE-ROSA -- Manaus, Amazonas.
 *
 * Três tentativas. As duas primeiras saíram peixe, e pela mesma razão:
 * eu desenhava o bico como peça separada, encostada no corpo, e ele lia
 * como antena ou espinho. O boto é uma SILHUETA SÓ -- a linha que sobe
 * pelo dorso faz o melão (a testa redonda e alta), desce na curva da
 * sobrancelha e segue direto no rostro, aquele bico comprido e fino que
 * é a cara do bicho. Dorso e bico são o mesmo traço; por isso o path
 * abaixo é um só, da cauda à ponta e de volta. */
function boto() {
  const silhueta =
    "M14 46 Q20 30 42 27 Q58 25 63 35 Q65 40 69 43 " +
    "L93 45 Q98 46.5 93 48 L70 51 Q65 57 59 62 " +
    "Q42 74 25 69 Q15 64 14 46 Z";
  return svg(`
    <path d="M16 44 Q8 34 4 38 Q6 48 11 52 Q5 60 7 68
             Q14 65 19 56 Z" fill="#E79BB5"/>
    <path d="${silhueta}" fill="#F2A8C0"/>
    <path d="M26 54 Q34 40 52 38 Q62 38 66 45 L70 47 L69 50
             Q60 66 42 70 Q29 68 26 54 Z" fill="#F9CBDA"/>
    <path d="M33 29 Q44 21 56 28 Q45 25 33 30 Z" fill="#DE8FA9"/>
    <path d="M32 67 Q34 80 44 84 Q38 74 38 66 Z" fill="#E79BB5"/>
    <path d="M69 43 L93 45 Q98 46.5 93 48 L70 51 Q72 47 69 43 Z"
      fill="#E79BB5"/>
    <path d="M74 45.4 L90 46.4" stroke="#F9CBDA" stroke-width="1.3"
      stroke-linecap="round"/>
    ${olho(59, 43, 4.4, 1)}
    <ellipse cx="51" cy="29" rx="3" ry="1.9" fill="#D1799A"/>
    <path d="M64 47 q4 2.6 7 2" stroke="#D1799A" stroke-width="2.2"
      fill="none" stroke-linecap="round"/>
    <path d="M71 49 q6 0.8 10 0.2" stroke="#D1799A" stroke-width="1.6"
      fill="none" stroke-linecap="round" opacity=".5"/>`);
}

/* ANDORINHA -- Lisboa, Portugal. A andorinha de louça que está em metade
   das paredes da cidade. A cauda em V profundo é a assinatura: sem ela,
   é um passarinho qualquer. */
function andorinha() {
  return svg(`
    <path d="M52 56 L18 84 L34 60 L16 62 Z" fill="#1E3A5F"/>
    <path d="M50 44 Q74 34 92 44 Q74 54 56 56 Z" fill="#2B5584"/>
    <ellipse cx="52" cy="52" rx="24" ry="19" fill="#1E3A5F"
      transform="rotate(-12 52 52)"/>
    <path d="M40 60 Q52 70 68 62 Q60 50 46 52 Z" fill="#F7F3E8"/>
    <ellipse cx="38" cy="36" rx="17" ry="15" fill="#2B5584"/>
    <path d="M30 44 Q38 50 48 46 Q44 38 34 39 Z" fill="#E8694A"/>
    <path d="M22 36 L6 40 L22 45 Z" fill="${C.amarelo}"/>
    ${olho(36, 32, 5.6, -1)}
    <path d="M46 28 Q54 26 58 31" stroke="#1E3A5F" stroke-width="2.6"
      fill="none" stroke-linecap="round"/>
    <path d="M58 46 Q68 44 76 46" stroke="#1E3A5F" stroke-width="2"
      fill="none" stroke-linecap="round" opacity=".5"/>`);
}

module.exports = {
  C, olho, sorriso, pernas, mao,
  guia: { normal: saguiNormal, casaco: saguiCasaco,
          aponta: saguiAponta, pensa: saguiPensa },
  /* um por lugar: o selo que entra na estante */

  selos: {
    "Ouro Preto": { f: guara, pais: "Brasil", bicho: "lobo-guará" },
    "Mariana": { f: onca, pais: "Brasil", bicho: "onça" },
    "Capitólio": { f: tucano, pais: "Brasil", bicho: "tucano" },
    "Boa Viagem": { f: caranguejo, pais: "Brasil", bicho: "caranguejo" },
    "Cusco": { f: lhama, pais: "Peru", bicho: "lhama" },
    "Kyoto": { f: raposa, pais: "Japão", bicho: "raposa" },
    "Bangkok": { f: elefante, pais: "Tailândia", bicho: "elefante" },
    "Ushuaia": { f: pinguim, pais: "Argentina", bicho: "pinguim" },
    "Marrakech": { f: camelo, pais: "Marrocos", bicho: "camelo" },
    "Paris": { f: gato, pais: "França", bicho: "gato preto" },
    "Petrópolis": { f: quati, pais: "Brasil", bicho: "quati" },
    "Reykjavík": { f: puffin, pais: "Islândia", bicho: "papagaio-do-mar" },
    "Manaus": { f: boto, pais: "Brasil", bicho: "boto-cor-de-rosa" },
    "Lisboa": { f: andorinha, pais: "Portugal", bicho: "andorinha" },
  },
};

/* OS ÍCONES DOS CARTÕES.
 *
 * Eram emoji do sistema, e isso dava dois problemas: o desenho muda em
 * cada aparelho (o mesmo app fica diferente no iPhone e no Android), e
 * não existe emoji para o que a gente precisa dizer -- "calçado de sola
 * de borracha" saiu como 🥋, um quimono.
 *
 * São desenhados brancos, para irem sobre o quadrado colorido do cartão.
 */
const ICONES = {
  /* O MAPA DOBRADO, para a trilha do planejamento.
     Primeira versão: um pino de mapa. Saiu errado -- pino é "um
     lugar", e este passo é "o mapa inteiro, com as camadas". O mapa
     dobrado em três painéis diz a coisa certa, e não se confunde com
     o pino que os minimapas já usam. */
  mapa: `<path d="M3 6.4 8.5 4 15.5 6.6 21 4.2V17.6L15.5 20 8.5 17.4 3 19.8Z"
    fill="none" stroke="currentColor" stroke-width="1.9"
    stroke-linejoin="round"/>
    <path d="M8.5 4V17.4M15.5 6.6V20" stroke="currentColor"
    stroke-width="1.6" stroke-linecap="round"/>`,

  /* AS DATAS. A viagem tem dia de ir e dia de voltar, e é o que decide
     o que entra na mala -- a tela 50 diz isso com todas as letras. */
  calendario: `<rect x="3.2" y="5" width="17.6" height="16" rx="3"
    fill="none" stroke="currentColor" stroke-width="1.9"/>
    <path d="M3.2 10h17.6M8 3v4M16 3v4" stroke="currentColor"
    stroke-width="1.9" stroke-linecap="round"/>
    <circle cx="8.6" cy="14.6" r="1.5" fill="currentColor"/>
    <circle cx="15.4" cy="14.6" r="1.5" fill="currentColor"/>`,

  /* A BARBATANA NA ÁGUA, não o tubarão.
     Desenhadas três versões do bicho inteiro e todas saíram peixe
     genérico: num quadrado de 24 o corpo some e sobra um golfinho. A
     dorsal rompendo a água lê na hora, até a 40 px -- e diz a coisa
     certa: o app não mostra o animal, mostra a PRESENÇA dele. É um
     aviso, não uma ilustração. */
  tubarao: `<path d="M6.8 14.6 Q10 9.2 14.4 2.9 Q15.1 2 15.5 3.2
    Q15.4 8.4 18.2 14.6 Z" fill="#fff"/>
    <path d="M15 5.6 Q15.1 9.6 16.8 13.4" stroke="#0F172A"
      stroke-width=".85" fill="none" opacity=".15"/>
    <path d="M2 17.8 Q5 15.6 8 17.8 T14 17.8 Q17 20 20 17.8 T22.4 17.4"
      stroke="#fff" stroke-width="2.1" fill="none" stroke-linecap="round"/>
    <path d="M2 21.4 Q5 19.2 8 21.4 T14 21.4 Q17 23.6 20 21.4" stroke="#fff"
      stroke-width="2.1" fill="none" stroke-linecap="round" opacity=".5"/>`,
  /* A DORSAL, refeita.
     Um triângulo reto na água é "barbatana"; o que faz o olho dizer
     TUBARÃO são duas coisas que um triângulo não tem: a borda de
     trás CÔNCAVA (ela recua, não desce reta) e o ápice jogado para
     trás, não no meio. Com isso a mesma silhueta serve para golfinho
     e tubarão -- a diferença é a concavidade.
     E a base tem de ser ESTREITA. Com base de 13 contra 12 de
     altura, o triângulo fica isósceles e lê como vela de barco, por
     mais côncava que seja a borda de trás. A dorsal real é uma foice
     inclinada: o ápice cai sobre o terço de trás da base, não no
     meio dela.
     Tentei pôr uma esteira em V atrás, para dizer "está se movendo".
     Com a dorsal triangular em cima, o conjunto virou BARCO A VELA
     -- exatamente o contrário da mensagem. Fora. O que ficou é
     dorsal e água, e a dorsal faz o trabalho sozinha. */
  /* cobra em ziguezague: três curvas e a cabeça com a língua. O corpo
     reto lia como corda. */
  cobra: `<path d="M18.6 4.6 Q21.6 4.6 21.6 7.2 Q21.6 9.6 18.8 9.6
    L9.2 9.6 Q6.6 9.6 6.6 11.9 Q6.6 14.2 9.2 14.2 L16.6 14.2
    Q19.3 14.2 19.3 16.5 Q19.3 18.8 16.6 18.8 L4.4 18.8"
    stroke="#fff" stroke-width="3.1" fill="none" stroke-linecap="round"
    stroke-linejoin="round"/>
    <circle cx="19.1" cy="6.1" r="1.05" fill="#0F172A" opacity=".8"/>
    <path d="M4.4 18.8 L1.6 17.5 M4.4 18.8 L1.6 20.1" stroke="#fff"
      stroke-width="1.5" stroke-linecap="round"/>
    <circle cx="12.4" cy="9.6" r=".85" fill="#0F172A" opacity=".28"/>
    <circle cx="15.6" cy="14.2" r=".85" fill="#0F172A" opacity=".28"/>`,
  sirene: `<path d="M12 2.6 Q6.6 2.6 6.6 8.6 V14.4 H17.4 V8.6
    Q17.4 2.6 12 2.6 Z" fill="#fff"/>
    <rect x="4.6" y="14.6" width="14.8" height="3.1" rx="1.5" fill="#fff"/>
    <path d="M12 2.6 V.8" stroke="#fff" stroke-width="1.7" stroke-linecap="round"/>
    <path d="M3.2 7.4 L1 6.2 M3 11.6 L.7 12 M20.8 7.4 L23 6.2 M21 11.6 L23.3 12"
      stroke="#fff" stroke-width="1.7" stroke-linecap="round" opacity=".75"/>
    <rect x="7.4" y="19" width="9.2" height="2.6" rx="1.3" fill="#fff" opacity=".55"/>`,
  /* casaco com GOLA e mangas separadas do corpo: sem a gola, a primeira
     versão saiu igual a uma camiseta */
  casaco: `<path d="M9 3 L12 6.5 L15 3 L19.5 4.8 Q21 5.5 21.3 7 L22 11.5
    L18.6 12.4 V20.4 Q18.6 21.4 17.6 21.4 H6.4 Q5.4 21.4 5.4 20.4 V12.4
    L2 11.5 L2.7 7 Q3 5.5 4.5 4.8 Z" fill="#fff"/>
    <path d="M9 3 L12 6.6 L15 3 L13.4 2.4 L12 4 L10.6 2.4 Z" fill="#fff"/>
    <path d="M12 7 V21.4" stroke="#fff" stroke-width="1.1" opacity=".4"/>
    <circle cx="12" cy="11" r=".9" fill="#fff" opacity=".4"/>
    <circle cx="12" cy="15.5" r=".9" fill="#fff" opacity=".4"/>`,
  /* bota de perfil: cano, peito do pé e SOLA grossa, que é o que a
     mensagem pede ("sola de borracha"). A primeira versão era um L. */
  bota: `<path d="M6.6 3.4 Q6.6 2.4 7.6 2.4 H12 Q13 2.4 13 3.4 V8.6
    Q13 10.8 14.9 11.8 L19.6 14.2 Q21.8 15.3 21.8 17.6 H6.6 Z"
      fill="#fff"/>
    <path d="M6.4 2.8 Q9.8 1.5 13.2 2.8 L13.2 4.6 Q9.8 3.3 6.4 4.6 Z"
      fill="#fff"/>
    <rect x="3.9" y="17.6" width="18.5" height="2.7" rx="1.2" fill="#fff"/>
    <path d="M5.1 20.3h2.1v1.9H5.1z M8.4 20.3h2.1v1.9H8.4z
      M11.7 20.3h2.1v1.9h-2.1z M15 20.3h2.1v1.9H15z
      M18.3 20.3h2.1v1.9h-2.1z" fill="#fff"/>
    <path d="M7.6 7.2 12.2 9.4 M7.6 9.8 12.2 12 M7.6 12.4 12.2 14.6"
      stroke="#0F172A" stroke-width="1.05" opacity=".24"
      stroke-linecap="round"/>
    <path d="M12.2 7.2 7.6 9.4 M12.2 9.8 7.6 12 M12.2 12.4 7.6 14.6"
      stroke="#0F172A" stroke-width="1.05" opacity=".24"
      stroke-linecap="round"/>`,
  /* A BOTA, refeita.
     A antiga era um cano reto com uma sola lisa: lia como galocha, e
     galocha é o contrário do que o manual manda calçar. Três coisas
     fazem a bota de TRILHA, e nenhuma é o cano:
       os TACOS na sola -- é a assinatura, e é o que agarra;
       a GOLA acolchoada no topo, que a galocha não tem;
       os CADARÇOS em X, que dizem "aperta no tornozelo".
     Os tacos são cinco dentes de 2,1 de largura: menos que isso
     vira serrilha, mais vira pente. */
  lupa: `<circle cx="10.5" cy="10.5" r="7" stroke="#fff" stroke-width="2.4" fill="none"/>
    <path d="M15.8 15.8 L21 21" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/>
    <path d="M8.6 8.4 Q8.6 6.6 10.5 6.6 Q12.4 6.6 12.4 8.3 Q12.4 9.6 10.5 10.3 V11.4"
      stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    <circle cx="10.5" cy="13.6" r="1" fill="#fff"/>`,
  montanha: `<path d="M2 20 L9 7 L13 13.5 L15.5 10 L22 20 Z" fill="#fff"/>
    <path d="M9 7 L11.6 11.8 Q9 10.6 6.4 11.8 Z" fill="#fff" opacity=".45"/>`,
  tremor: `<path d="M2 12 H5.5 L7.5 6 L10.5 18 L13.5 9 L15.5 14 L17 12 H22"
    stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"
    stroke-linejoin="round"/>`,
  cruz: `<rect x="9.6" y="3" width="4.8" height="18" rx="1.6" fill="#fff"/>
    <rect x="3" y="9.6" width="18" height="4.8" rx="1.6" fill="#fff"/>`,
  onda: `<path d="M2 9 Q6 5.5 10 9 T18 9 Q20 10.5 22 9" stroke="#fff"
    stroke-width="2.3" fill="none" stroke-linecap="round"/>
    <path d="M2 15 Q6 11.5 10 15 T18 15 Q20 16.5 22 15" stroke="#fff"
    stroke-width="2.3" fill="none" stroke-linecap="round"/>`,
  /* posto de saúde de bairro: casa com cruz. Antes eu reusava o casaco
     aqui, e o mapa ficou com camisetas espalhadas pela cidade. */
  posto: `<path d="M12 2.6 L21.5 10 V21 Q21.5 21.6 20.9 21.6 H3.1
    Q2.5 21.6 2.5 21 V10 Z" fill="#fff"/>
    <rect x="10.6" y="12" width="2.8" height="7.6" rx="1" fill="#1E40AF"/>
    <rect x="8.2" y="14.4" width="7.6" height="2.8" rx="1" fill="#1E40AF"/>`,
  /* A GOTA e o SOL, para as prevenções de calor.
     A gota tem o bico RETO e a barriga redonda: a gota desenhada com
     o bico curvo vira pera. O sol tem oito raios, não doze: a doze
     o miolo encolhe e o símbolo some em 30px. */
  gota:
    `<path d="M12.5 2.2 Q13.1 2.2 13.5 2.9 Q19.9 11.4 19.9 15.4
      A7.4 7.4 0 0 1 5.1 15.4 Q5.1 11.4 11.5 2.9 Q11.9 2.2 12.5 2.2 Z"
      fill="#fff"/>
    <path d="M9.2 15.8 A3.4 3.4 0 0 0 11.5 19" stroke="#0F172A"
      stroke-width="1.3" fill="none" opacity=".2"
      stroke-linecap="round"/>`,
  sol:
    `<circle cx="12.5" cy="12.5" r="5.5" fill="#fff"/>
    <g stroke="#fff" stroke-width="2.2" stroke-linecap="round">
      <path d="M12.5 1.6V4.4 M12.5 20.6v2.8 M1.6 12.5h2.8
        M20.6 12.5h2.8 M4.8 4.8l2 2 M18.2 18.2l2 2
        M20.2 4.8l-2 2 M6.8 18.2l-2 2"/>
    </g>`,
  estrela: `<path d="M12 2.5 L14.9 9 L22 9.6 L16.6 14.3 L18.3 21.2 L12 17.4
    L5.7 21.2 L7.4 14.3 L2 9.6 L9.1 9 Z" fill="#fff"/>`,
};

function icone(nome) {
  if (!ICONES[nome]) throw new Error("ícone que não existe: " + nome);
  return `<svg viewBox="0 0 24 24" width="25" height="25">${ICONES[nome]}</svg>`;
}

module.exports.ICONES = ICONES;
module.exports.icone = icone;
/* Os nomes dos ícones, para quem precisa gerar todos sem conhecer a
   tabela por dentro -- o gerador do site, por exemplo. */
module.exports.nomesDosIcones = () => Object.keys(ICONES);
