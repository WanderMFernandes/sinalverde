/* A APRESENTAÇÃO: a peça que alguém abre numa reunião.
 *
 * POR QUE ESTE TESTE EXISTE
 * -------------------------
 * Em 23/12/2026 esta página dizia "56 afirmações com fonte" e "37 lacunas
 * declaradas". Os números reais eram 358 e 198. Estavam digitados à mão no
 * HTML desde novembro, e nada no projeto tinha como notar: NÚMERO DIGITADO
 * NÃO ENVELHECE COM AVISO -- ele só fica errado em silêncio, e a peça que
 * vende o projeto passou um mês subestimando-o em seis vezes.
 *
 * Toda outra peça do projeto já seguia a regra "nenhum número digitado no
 * HTML". Esta era a única exceção, e era justamente a primeira que um
 * avaliador lê.
 *
 * As checagens:
 *  [2] nenhum número do placar está escrito no HTML -- a trava da regra;
 *  [3] todo cartão mostra exatamente o que o banco diz;
 *  [4] as peças novas estão linkadas e os links abrem de verdade;
 *  [5] a página não promete o que o projeto se proíbe de dizer.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const ARQ = path.join(RAIZ, "site", "apresentacao.html");
const P = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "placar.json"), "utf8"));

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 1000 } });
  const erros = [];
  p.on("console", m => m.type() === "error" && erros.push(m.text()));
  p.on("pageerror", e => erros.push("uncaught: " + e.message));

  await p.goto("file://" + ARQ, { waitUntil: "load" });
  await p.waitForTimeout(600);

  /* [1] o placar carregou por <script src>, sem servidor */
  const temPlacar = await p.evaluate(() => !!(window.PLACAR &&
    window.PLACAR.numeros));
  c(temPlacar, "[1] o placar não carregou por file://");
  if (!temPlacar) { console.log(falhas.join("\n")); await b.close(); process.exit(1); }

  /* [2] NENHUM número do placar está digitado no corpo do HTML */
  const fonte = fs.readFileSync(ARQ, "utf8");
  const corpo = fonte.replace(/<!--[\s\S]*?-->/g, "")
                     .replace(/<script[\s\S]*?<\/script>/g, "");
  const n = P.numeros;
  [["afirmações", n.afirmacoes], ["lacunas", n.lacunas],
   ["lugares", n.lugares], ["nível 2", n.nivel2],
   ["rotas", P.rotas], ["moldes", n.moldes],
   ["perguntas da wikipédia", P.wikipedia.perguntas]].forEach(([qual, v]) => {
    c(!new RegExp("<span class=\"numerao\">\\s*" + v + "\\b").test(corpo),
      `[2] o número de ${qual} (${v}) está digitado no HTML, e vai envelhecer calado`);
  });

  /* [3] cada cartão do placar traz um número que vem do banco */
  const placar = await p.evaluate(() =>
    [...document.querySelectorAll("#placar-grade .cartao")].map(e => ({
      num: e.querySelector(".numerao").innerText.trim(),
      rot: e.querySelector(".rot").innerText.trim() })));
  c(placar.length === 6, `[3] o placar tem ${placar.length} cartões, esperava 6`);
  const doBanco = new Set([n.afirmacoes, n.lacunas, n.lugares, n.nivel2,
                           n.nivel3, P.rotas, n.moldes, n.fontes]
                          .map(String));
  placar.forEach((cart, i) => {
    c(doBanco.has(cart.num.replace(/\./g, "")),
      `[3] cartão ${i + 1}: "${cart.num}" não é nenhum número do banco`);
    c(cart.rot.length > 8, `[3] cartão ${i + 1} sem rótulo que explique o número`);
  });

  /* [3b] os dois números que estavam errados não voltam */
  const textoTudo = await p.evaluate(() => document.body.innerText);
  c(!/\b56\b\s*\n?\s*afirma/i.test(textoTudo),
    "[3b] o 56 de afirmações voltou — era o número velho digitado");
  c(!/\b37\b\s*\n?\s*lacunas/i.test(textoTudo),
    "[3b] o 37 de lacunas voltou — era o número velho digitado");

  /* [4] as três peças novas estão lá, e os arquivos existem */
  const pecas = await p.evaluate(() =>
    [...document.querySelectorAll("#pecas-novas .cartao")].map(e => ({
      num: e.querySelector(".numerao").innerText.trim(),
      txt: e.querySelector(".rot").innerText.trim(),
      href: (e.querySelector("a") || {}).getAttribute
            ? e.querySelector("a").getAttribute("href") : null })));
  c(pecas.length === 4, `[4] ${pecas.length} peças novas, esperava 4`);
  ["relatorio-pago.html", "aula/esquistossomose.html", "lacunas.html",
   "escuta.html"]
    .forEach(alvo => {
      c(pecas.some(x => x.href === alvo),
        `[4] a apresentação não aponta para ${alvo}`);
      c(fs.existsSync(path.join(RAIZ, "site", alvo)),
        `[4] ${alvo} está linkado mas não existe`);
    });
  pecas.forEach((x, i) => {
    c(!/&[a-z]+;|&#/.test(x.num),
      `[4] peça ${i + 1}: entidade HTML crua no número ("${x.num}")`);
    c(x.txt.length > 30 && x.txt.length < 190,
      `[4] peça ${i + 1}: texto de ${x.txt.length} caracteres desequilibra a grade`);
  });

  /* [4b] nenhuma caixa vazia na página toda */
  const vazios = await p.evaluate(() => [...document.querySelectorAll(
    ".cartao .numerao, .cartao .rot")].filter(e => !e.innerText.trim()).length);
  c(vazios === 0, `[4b] ${vazios} caixas vazias`);

  /* [5] a página não promete o que o projeto se proíbe de dizer */
  c(!/\b(é|são|está|lugar)\s+segur[oa]s?\b/i.test(textoTudo),
    "[5] a apresentação afirma que algo é seguro");
  c(/n[ãa]o sabemos|lacuna/i.test(textoTudo),
    "[5] a apresentação não mostra que o projeto declara o que não sabe");

  c(erros.length === 0, "[6] erro de console: " + erros.join(" | "));

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
