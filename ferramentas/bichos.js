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

/* A paleta nova: a mesma semântica de sempre (verde = a gente sabe e tem
   resposta, azul = lacuna declarada, âmbar = atenção, vermelho = SÓ
   urgente), com saturação de app e não de relatório. */
const C = {
  verde: "#22C55E", verdeEscuro: "#15803D", verdeFundo: "#DCFCE7",
  azul: "#38BDF8", azulEscuro: "#0369A1", azulFundo: "#E0F2FE",
  amarelo: "#FACC15", laranja: "#FB923C", vermelho: "#F43F5E",
  roxo: "#A78BFA", rosa: "#FB7185",
  tinta: "#1C2B23", tinta2: "#4B5F54", tinta3: "#94A89C",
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
  `<path d="M66 74 Q84 72 86 52" stroke="#A78262" stroke-width="9" ` +
  `fill="none" stroke-linecap="round"/>` +
  `<circle cx="86" cy="49" r="6.5" fill="#C19A77"/>`});
const saguiPensa = () => sagui({ olhando: -1, acessorio:
  `<circle cx="78" cy="22" r="5.5" fill="${C.azul}" opacity=".55"/>` +
  `<circle cx="88" cy="13" r="3.2" fill="${C.azul}" opacity=".4"/>` +
  `<text x="78" y="26" font-size="8" font-family="sans-serif" ` +
  `font-weight="700" fill="#fff" text-anchor="middle">?</text>`});

/* ------------------------------------------------- os selos, um por lugar */

/* LHAMA -- Cusco, Peru. */
function lhama() {
  return svg(`
    <ellipse cx="46" cy="70" rx="24" ry="19" fill="#F5E6D3"/>
    <rect x="30" y="80" width="7" height="15" rx="3.5" fill="#E0CDB4"/>
    <rect x="56" y="80" width="7" height="15" rx="3.5" fill="#E0CDB4"/>
    <rect x="62" y="30" width="13" height="36" rx="6.5" fill="#F5E6D3"/>
    <ellipse cx="16" cy="60" rx="7" ry="10" fill="#F5E6D3" transform="rotate(-25 16 60)"/>
    <ellipse cx="62" cy="21" rx="7" ry="12" fill="#F5E6D3" transform="rotate(-14 62 21)"/>
    <ellipse cx="78" cy="21" rx="7" ry="12" fill="#F5E6D3" transform="rotate(14 78 21)"/>
    <ellipse cx="70" cy="28" rx="15" ry="14" fill="#FFF8EE"/>
    <ellipse cx="72" cy="36" rx="9" ry="7" fill="#F0DCC4"/>
    ${olho(64, 26, 5)}${olho(78, 26, 5)}
    <ellipse cx="72" cy="35" rx="2.6" ry="2" fill="${C.tinta}"/>
    <path d="M24 58 Q46 52 66 58 L66 68 Q46 74 24 68 Z" fill="${C.vermelho}"/>
    <path d="M24 62 H66" stroke="${C.amarelo}" stroke-width="3.5"/>
    <path d="M24 67 H66" stroke="${C.azul}" stroke-width="3"/>`);
}

/* TUCANO -- Capitólio, Minas. O bico é metade do bicho. */
function tucano() {
  return svg(`
    <ellipse cx="46" cy="62" rx="24" ry="27" fill="#1C2B23"/>
    <ellipse cx="42" cy="56" rx="15" ry="16" fill="#FFF8EE"/>
    <path d="M58 44 Q92 36 94 50 Q90 62 58 58 Z" fill="${C.laranja}"/>
    <path d="M58 48 Q84 44 90 51" stroke="${C.amarelo}" stroke-width="4" fill="none"/>
    <path d="M58 44 Q92 36 94 50" stroke="${C.vermelho}" stroke-width="3" fill="none"/>
    <circle cx="51" cy="40" r="15" fill="#1C2B23"/>
    ${olho(54, 38, 6.5, 1)}
    <rect x="38" y="84" width="6" height="12" rx="3" fill="${C.laranja}"/>
    <rect x="52" y="84" width="6" height="12" rx="3" fill="${C.laranja}"/>
    <path d="M22 60 Q10 70 18 82 Q26 74 30 66 Z" fill="#2B3D33"/>`);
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
    <path d="M24 72 L14 84 M38 78 L32 92 M62 78 L68 92 M76 72 L86 84"
      stroke="#FB7185" stroke-width="6" stroke-linecap="round"/>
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
    <ellipse cx="50" cy="70" rx="27" ry="22" fill="#A5B4CB"/>
    <rect x="30" y="84" width="11" height="13" rx="5" fill="#94A3B8"/>
    <rect x="59" y="84" width="11" height="13" rx="5" fill="#94A3B8"/>
    <ellipse cx="20" cy="44" rx="14" ry="17" fill="#8FA0B8"/>
    <ellipse cx="80" cy="44" rx="14" ry="17" fill="#8FA0B8"/>
    <circle cx="50" cy="44" r="26" fill="#A5B4CB"/>
    <path d="M44 62 Q40 84 52 88 Q62 86 58 76" stroke="#A5B4CB" stroke-width="11"
      fill="none" stroke-linecap="round"/>
    ${olho(40, 40, 6.5)}${olho(60, 40, 6.5)}
    <path d="M22 26 Q50 16 78 26" stroke="${C.amarelo}" stroke-width="5" fill="none" stroke-linecap="round"/>
    <circle cx="50" cy="18" r="5" fill="${C.laranja}"/>`);
}

/* LOBO-GUARÁ -- Ouro Preto. O sagui é o GUIA: ele viaja com a pessoa e
   está em toda tela, então não pode ser também o selo de um lugar, senão
   a estante começa com o prêmio que você já tinha. O guará é o bicho de
   Minas: pelo vermelho, pernas pretas compridas, orelhas enormes. */
function guara() {
  return svg(`
    <ellipse cx="50" cy="62" rx="21" ry="15" fill="#C2410C"/>
    <rect x="30" y="70" width="8" height="26" rx="4" fill="#2B2420"/>
    <rect x="44" y="72" width="8" height="24" rx="4" fill="#2B2420"/>
    <rect x="60" y="70" width="8" height="26" rx="4" fill="#2B2420"/>
    <path d="M70 58 Q88 54 90 40" stroke="#C2410C" stroke-width="9"
      fill="none" stroke-linecap="round"/>
    <path d="M88 36 Q92 28 88 24" stroke="#FFF1E4" stroke-width="8"
      fill="none" stroke-linecap="round"/>
    <ellipse cx="27" cy="16" rx="9" ry="17" fill="#C2410C" transform="rotate(-12 27 16)"/>
    <ellipse cx="73" cy="16" rx="9" ry="17" fill="#C2410C" transform="rotate(12 73 16)"/>
    <ellipse cx="27" cy="18" rx="4.5" ry="11" fill="#2B2420" transform="rotate(-12 27 18)"/>
    <ellipse cx="73" cy="18" rx="4.5" ry="11" fill="#2B2420" transform="rotate(12 73 18)"/>
    <ellipse cx="50" cy="40" rx="22" ry="24" fill="#C2410C"/>
    <ellipse cx="50" cy="52" rx="13" ry="12" fill="#FFF1E4"/>
    ${olho(42, 37, 6.5)}${olho(58, 37, 6.5)}
    <ellipse cx="50" cy="51" rx="3.4" ry="2.6" fill="${C.tinta}"/>
    ${sorriso(50, 56, 5)}`);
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
    <ellipse cx="50" cy="58" rx="26" ry="33" fill="#1C2B23"/>
    <ellipse cx="50" cy="63" rx="17" ry="26" fill="#FFF8EE"/>
    <ellipse cx="21" cy="58" rx="7" ry="18" fill="#1C2B23" transform="rotate(12 21 58)"/>
    <ellipse cx="79" cy="58" rx="7" ry="18" fill="#1C2B23" transform="rotate(-12 79 58)"/>
    <ellipse cx="38" cy="94" rx="10" ry="5" fill="${C.laranja}"/>
    <ellipse cx="62" cy="94" rx="10" ry="5" fill="${C.laranja}"/>
    ${olho(41, 40, 7)}${olho(59, 40, 7)}
    <path d="M44 52 L50 60 L56 52 Z" fill="${C.laranja}"/>`);
}

/* CAMELO -- Marrakech, Marrocos. */
function camelo() {
  return svg(`
    <ellipse cx="44" cy="68" rx="26" ry="18" fill="#D9A760"/>
    <ellipse cx="34" cy="54" rx="11" ry="10" fill="#D9A760"/>
    <ellipse cx="54" cy="54" rx="11" ry="10" fill="#D9A760"/>
    <rect x="26" y="80" width="7" height="16" rx="3.5" fill="#C4934D"/>
    <rect x="55" y="80" width="7" height="16" rx="3.5" fill="#C4934D"/>
    <rect x="64" y="34" width="12" height="34" rx="6" fill="#D9A760"/>
    <ellipse cx="74" cy="30" rx="15" ry="13" fill="#E8C089"/>
    <ellipse cx="80" cy="37" rx="9" ry="7" fill="#D9A760"/>
    <ellipse cx="66" cy="18" rx="5" ry="7" fill="#D9A760" transform="rotate(-20 66 18)"/>
    ${olho(70, 27, 5.5, 1)}${olho(82, 27, 5)}
    <ellipse cx="81" cy="36" rx="2.4" ry="1.8" fill="${C.tinta}"/>
    <path d="M22 58 Q44 52 62 58 L62 66 Q44 72 22 66 Z" fill="${C.vermelho}"/>
    <path d="M22 62 H62" stroke="${C.amarelo}" stroke-width="3"/>`);
}

module.exports = {
  C, olho, sorriso,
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
  bota: `<path d="M7 2.6 H12.4 Q13 2.6 13 3.2 V9.4 Q13 11.4 14.8 12.3
    L19.4 14.6 Q21.4 15.6 21.4 17.8 V18.2 H6.4 Q5.8 18.2 5.8 17.6 V3.2
    Q5.8 2.6 6.4 2.6 Z" fill="#fff"/>
    <rect x="4.4" y="18.4" width="18.2" height="3.2" rx="1.6" fill="#fff"/>
    <path d="M4.4 20 H22.6" stroke="#1C2B23" stroke-width=".9" opacity=".22"/>
    <path d="M6 6.4 H12.8 M6 9.2 H12.8" stroke="#1C2B23" stroke-width="1"
      opacity=".2"/>`,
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
  estrela: `<path d="M12 2.5 L14.9 9 L22 9.6 L16.6 14.3 L18.3 21.2 L12 17.4
    L5.7 21.2 L7.4 14.3 L2 9.6 L9.1 9 Z" fill="#fff"/>`,
};

function icone(nome) {
  if (!ICONES[nome]) throw new Error("ícone que não existe: " + nome);
  return `<svg viewBox="0 0 24 24" width="25" height="25">${ICONES[nome]}</svg>`;
}

module.exports.ICONES = ICONES;
module.exports.icone = icone;
