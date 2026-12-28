/* A FOLHA COMPARTILHADA NÃO INVADE PÁGINA ALHEIA.
 *
 * site/app.css é carregada pelas dezenove páginas do site. Numa folha
 * assim, duas coisas são armadilha:
 *
 *   1. o SELETOR DE ELEMENTO NU -- `h2 { text-transform: uppercase }`
 *      alcança todo <h2> de toda página, inclusive os que já existiam;
 *   2. o NOME DE CLASSE GENÉRICO -- `.fala`, `.q`, `.t`: a chance de
 *      outra página já usar é alta, e a folha vem depois do <style>
 *      dela, então ganha.
 *
 * As duas aconteceram, no mesmo dia, e nenhuma das duas quebrou coisa
 * alguma de um jeito visível:
 *
 *   - "Onde fica a sua casa?", título da primeira decisão do cenário de
 *     emergência de Antônio Pereira, virou um rótulo de 12 px em CAIXA
 *     ALTA. Quem pegou foi testa_cenario.js, que lê innerText -- e o
 *     innerText devolve o texto já transformado pelo CSS.
 *   - .fala, que na folha é um flex de 560 px, pegou a .fala da pauta,
 *     que é um bloco de texto, e a página passou a arrastar 401 px de
 *     lado num celular de 320. Quem pegou foi testa_telefone.js.
 *
 * Este teste não espera o próximo acidente: lê a folha e reprova a
 * regra que pode causá-lo. É teste de arquivo, não de navegador, e
 * roda em menos de um segundo.
 */
"use strict";
const fs = require("fs");
const path = require("path");

const RAIZ = path.resolve(__dirname, "..");
const FOLHA = path.join(RAIZ, "site", "app.css");

/* Os globais deliberados, um a um, com o motivo de cada:
     :root   as variáveis de cor, que as outras páginas PODEM querer
     body    a família e o fundo: é o pedido "tudo com a cara do app"
     img     max-width:100%, que nenhuma página quer de outro jeito
     .barra  é irmã da .pag, mora no topo e fora do corpo da página
   Acrescentar um nome a esta lista é uma decisão: escreva o porquê. */
const GLOBAIS = new Set([":root", "body", "img", ".barra"]);

let feitos = 0, falhas = 0;
const ok = (cond, nome, detalhe) => {
  feitos++;
  if (cond) {
    console.log("  ok   " + nome);
  } else {
    falhas++;
    console.log("  FALHOU " + nome + (detalhe ? "  -> " + detalhe : ""));
  }
};

const css = fs.readFileSync(FOLHA, "utf8");

/* tira comentários antes de ler seletor: um /* ... *​/ pode conter
   qualquer coisa, inclusive o que parece um seletor */
const limpo = css.replace(/\/\*[\s\S]*?\*\//g, "");

/* cada bloco: o que vem antes da primeira chave é a lista de seletores */
const seletores = [];
for (const m of limpo.matchAll(/(^|\}|;)\s*([^{}@;]+?)\s*\{/g)) {
  for (const s of m[2].split(",")) {
    const t = s.trim().replace(/\s+/g, " ");
    if (t) seletores.push(t);
  }
}

console.log("\n[1] todo seletor da folha é escopado, ou é um global declarado");
const invasores = seletores.filter((s) => {
  if (GLOBAIS.has(s)) return false;          // o global exato, ex.: :root
  const raiz = s.split(/[\s>+~]/)[0].replace(/[:[].*$/, "");
  if (GLOBAIS.has(raiz)) return false;
  if (raiz === "*") return false;              // tratado abaixo, no [2]
  return !/^\.pag\b/.test(s);
});
ok(invasores.length === 0,
   "nenhum seletor solto alcança as outras dezoito páginas",
   invasores.slice(0, 6).join(" · "));

console.log("\n[2] o reset não zera a margem do site inteiro");
const resetSolto = seletores.filter((s) => s === "*");
ok(resetSolto.length === 0,
   "o `*` do reset está escopado em .pag e .barra",
   resetSolto.length ? "achei um `*` sem escopo" : "");

console.log("\n[3] nenhum seletor de ELEMENTO nu");
const ELEM = /^(h[1-6]|p|a|li|ul|ol|table|tr|td|th|section|article|figure|figcaption|div|span|button|input|select|label|nav|header|footer|main|blockquote|i|b|u|em|strong|small|code|pre)$/;
const nus = seletores.filter((s) => ELEM.test(s.trim()));
ok(nus.length === 0,
   "nenhum h2, p, a ou li solto na folha",
   nus.join(" · "));

/* [4] O ponto que a pauta pagou: um nome de classe da folha que outra
   página também usa. Mesmo escopado em .pag isso é confuso de ler, mas
   deixa de ser PERIGOSO -- então aqui a conta é informativa, e só vira
   falha se o nome aparecer fora de .pag. */
console.log("\n[4] as classes da folha não colidem fora da .pag");
const classesDaFolha = new Set();
for (const s of seletores)
  for (const c of s.matchAll(/\.([a-z][a-z0-9-]*)/g))
    if (c[1] !== "pag" && c[1] !== "barra") classesDaFolha.add(c[1]);

const paginas = [];
(function anda(dir) {
  for (const nome of fs.readdirSync(dir)) {
    const p = path.join(dir, nome);
    if (fs.statSync(p).isDirectory()) anda(p);
    else if (nome.endsWith(".html")) paginas.push(p);
  }
})(path.join(RAIZ, "site"));

const colisoes = [];
for (const pag of paginas) {
  if (path.basename(pag) === "index.html" &&
      path.dirname(pag).endsWith("site")) continue;   // é a .pag da porta
  const texto = fs.readFileSync(pag, "utf8");
  const m = texto.match(/<style[^>]*>([\s\S]*?)<\/style>/i);
  if (!m) continue;
  const proprias = new Set(
    [...m[1].replace(/\/\*[\s\S]*?\*\//g, "").matchAll(/\.([a-z][a-z0-9-]*)/g)]
      .map((x) => x[1]));
  for (const c of proprias)
    if (classesDaFolha.has(c))
      colisoes.push(path.relative(RAIZ, pag) + ": ." + c);
}
/* Uma colisão com a folha escopada é inofensiva -- a regra da folha só
   vale dentro de .pag, e a página não tem .pag. Fica o registro, para
   quem for mexer saber que o nome é ambíguo. */
console.log("  nota  " + colisoes.length + " nome(s) de classe que as duas " +
            "usam, hoje inofensivos porque a folha está escopada");
if (colisoes.length)
  console.log("        " + colisoes.slice(0, 8).join(" · "));

console.log("\n" + (feitos - falhas) + "/" + feitos + " checagens passaram");
if (falhas) {
  console.log("\nUma folha carregada por dezenove páginas só pode mandar");
  console.log("dentro do que ela desenha. Escope em .pag.");
  process.exit(1);
}
