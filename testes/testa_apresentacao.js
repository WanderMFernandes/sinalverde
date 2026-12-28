/* A APRESENTAÇÃO: a peça de venda, e a regra que ela quase não cumpriu.
 *
 * Até 24/12/2026 esta página tinha 2 099 palavras de texto corrido e
 * NENHUMA imagem -- o oposto da maquete, que é o que o projeto tem de mais
 * vendável. O dono disse com todas as letras: "ninguém vai querer ler
 * essas páginas cheias de texto". Ela foi refeita em telas.
 *
 * As checagens antigas continuam (números do banco, o 56 e o 37 que não
 * voltam, nada de "seguro"), e duas novas guardam o que mudou:
 *
 *  [5] MAIS IMAGEM QUE TEXTO. Um teto de palavras e um piso de telas, para
 *      que a página não volte a virar artigo sem ninguém decidir isso;
 *  [6] as telas mostradas são as MESMAS da maquete, não recortes feitos
 *      para a apresentação -- o que se mostra tem de ser o que existe.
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
  const pg = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const erros = [];
  pg.on("console", m => m.type() === "error" && erros.push(m.text()));
  pg.on("pageerror", e => erros.push("uncaught: " + e.message));
  await pg.goto("file://" + ARQ, { waitUntil: "load" });
  await pg.waitForTimeout(600);

  /* [1] o placar carregou por <script src>, sem servidor */
  const carregou = await pg.evaluate(() => !!(window.PLACAR &&
    window.PLACAR.numeros && window.PLACAR.numeros.afirmacoes));
  c(carregou, "[1] o placar não carregou por file://");
  if (!carregou) { console.log(falhas.join("\n")); await b.close(); process.exit(1); }

  const n = P.numeros;
  const corpo = fs.readFileSync(ARQ, "utf8")
    .replace(/<!--[\s\S]*?-->/g, "").replace(/<script[\s\S]*?<\/script>/g, "");
  const texto = await pg.evaluate(() => document.body.innerText);

  /* [2] nenhum número do placar digitado no HTML */
  [["afirmações", n.afirmacoes], ["lacunas", n.lacunas],
   ["lugares", n.lugares], ["moldes", n.moldes]].forEach(([qual, v]) =>
    c(!new RegExp("<b>\\s*" + v + "\\s*<").test(corpo),
      `[2] o número de ${qual} (${v}) está digitado no HTML, e vai envelhecer calado`));

  /* [3] os números na tela são os do banco */
  const naTela = await pg.evaluate(() =>
    [...document.querySelectorAll(".nums b")].map(e => e.innerText.trim()));
  c(naTela.length >= 5, `[3] só ${naTela.length} números na tela`);
  [n.afirmacoes, n.lacunas, n.lugares, n.moldes].forEach(v =>
    c(naTela.includes(String(v)),
      `[3] o banco diz ${v} e a tela não mostra esse número`));
  naTela.forEach(v => c(/^[\d.,]+$/.test(v),
    `[3] "${v}" não é número — os cartões são para números do banco`));

  /* [3b] os dois números errados não voltam */
  c(!/\b56\b/.test(naTela.join(" ")),
    "[3b] o 56 de afirmações voltou — era o número velho digitado à mão");
  c(!/\b37\b/.test(naTela.join(" ")),
    "[3b] o 37 de lacunas voltou — era o número velho digitado à mão");

  /* [4] tudo que ela aponta existe */
  const links = await pg.evaluate(() =>
    [...document.querySelectorAll("a[href]")].map(a => a.getAttribute("href"))
      .filter(h => h && !/^https?:|^#/.test(h)));
  c(links.length >= 6, `[4] só ${links.length} links — a peça não leva a lugar nenhum`);
  [...new Set(links)].forEach(h =>
    c(fs.existsSync(path.join(RAIZ, "site", h)),
      `[4] a apresentação aponta para ${h}, que não existe`));
  ["maquete/index.html", "relatorio-pago.html", "aula/esquistossomose.html",
   "lacunas.html", "escuta.html"].forEach(alvo =>
    c(links.includes(alvo), `[4] a apresentação não aponta para ${alvo}`));

  /* [5] MAIS IMAGEM QUE TEXTO: o teto que a versão anterior estourou */
  const palavras = texto.trim().split(/\s+/).length;
  c(palavras <= 600,
    `[5] ${palavras} palavras. A versão de texto corrido tinha 2 099, e o ` +
    "dono do projeto recusou: esta peça se vê, não se lê");
  const telas = await pg.evaluate(() =>
    document.querySelectorAll("img.fone").length);
  c(telas >= 7, `[5] só ${telas} telas — uma peça de venda sem imagem é um artigo`);
  const blocos = await pg.evaluate(() =>
    document.querySelectorAll("section.t").length);
  c(blocos >= 8 && blocos <= 14,
    `[5] ${blocos} blocos: menos de 8 não conta a história, mais de 14 cansa`);
  /* nenhum parágrafo comprido: a regra das duas linhas, do docs/44 */
  const longos = await pg.evaluate(() =>
    [...document.querySelectorAll("p, .diz")]
      .filter(e => e.innerText.trim().split(/\s+/).length > 34).length);
  c(longos === 0, `[5] ${longos} parágrafos com mais de 34 palavras`);

  /* [6] as telas são as da maquete, e nenhuma está quebrada */
  const srcs = await pg.evaluate(() =>
    [...document.querySelectorAll("img.fone")].map(i => i.getAttribute("src")));
  /* as duas pastas: telas/ e o redesenho em telas-novas/. O que a
     checagem garante nao e o nome da pasta, e que a tela EXISTE. Desde
     28/12/2026 ela tambem exige a MEDIDA DO MOLDE, 780x1688 -- um
     celular de 390x844 a dois pixels por ponto. E o que separa uma tela
     do app de um print ou de um desenho feito so para o slide: a
     apresentacao mostra o produto, nao uma ilustracao dele. */
  const larguraPNG = (arq) => {               // IHDR: bytes 16..19
    const b = fs.readFileSync(arq);
    return b.length > 24 && b.toString("ascii", 1, 4) === "PNG"
      ? b.readUInt32BE(16) : 0;
  };
  srcs.forEach(s => {
    c(/^maquete\/telas(-novas)?\//.test(s),
      `[6] "${s}" não vem da maquete — a apresentação mostra o que existe`);
    const arq = path.join(RAIZ, "site", s);
    c(fs.existsSync(arq), `[6] ${s} não existe`);
    if (fs.existsSync(arq)) {
      const w = larguraPNG(arq);
      c(w === 780, `[6] ${s.split("/").pop()} tem ${w} px de largura, ` +
                   `não os 780 do molde`);
    }
  });
  const quebradas = await pg.evaluate(() =>
    [...document.querySelectorAll("img")]
      .filter(i => i.complete && i.naturalWidth === 0).length);
  c(quebradas === 0, `[6] ${quebradas} imagens quebradas`);
  c(new Set(srcs).size === srcs.length, "[6] a mesma tela aparece duas vezes");

  /* [7] a regra da palavra "seguro" (docs/41) */
  c(!/\b(é|e|est[áa]|ser[áa])\s+segur[oa]\b/i.test(texto),
    "[7] a apresentação diz que algum lugar é seguro");
  c(!/(n[ãa]o)\s+(h[áa]|existe)\s+concorren/i.test(texto),
    "[7] a apresentação afirma que não há concorrente");

  c(erros.length === 0, "[8] erro de console: " + erros.join(" | "));

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
