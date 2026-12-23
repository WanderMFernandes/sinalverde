/* AS DECISÕES ABERTAS: a página que não pode mentir sobre o que falta.
 *
 * Com os 14 marcos de construção resolvidos, as perguntas que fechavam o
 * docs/42 viraram o plano. Esta página as mostra -- e o risco dela é
 * específico: uma lista de pendências envelhece sozinha, e uma decisão que
 * já foi tomada continuar listada é pior do que não listar nada.
 *
 * As checagens:
 *  [2] todo número da página vem do banco, nenhum digitado no HTML;
 *  [3] toda decisão tem o que trava, opções e UMA recomendação -- zero ou
 *      duas recomendações é uma decisão que eu não tomei;
 *  [4] toda decisão diz o que acontece SE NINGUÉM DECIDIR. É a coluna que
 *      falta em toda lista de tarefas, e a única que diz se é urgente;
 *  [5] nenhuma decisão já respondida no docs/42 continua aberta aqui;
 *  [6] a página não afirma nada sobre risco de lugar -- ela é sobre o
 *      projeto, e a regra da palavra "seguro" vale aqui também.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const ARQ = path.join(RAIZ, "site", "decisoes.html");
const D = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "decisoes.json"), "utf8"));

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1000 } });
  const erros = [];
  p.on("console", m => m.type() === "error" && erros.push(m.text()));
  p.on("pageerror", e => erros.push("uncaught: " + e.message));
  await p.goto("file://" + ARQ, { waitUntil: "load" });
  await p.waitForTimeout(600);

  /* [1] carregou por <script src>, sem servidor */
  const carregou = await p.evaluate(() => !!(window.DECISOES &&
    window.DECISOES.decisoes && window.DECISOES.decisoes.length));
  c(carregou, "[1] as decisões não carregaram por file://");
  if (!carregou) { console.log(falhas.join("\n")); await b.close(); process.exit(1); }

  /* [2] nenhum número digitado no HTML */
  const corpo = fs.readFileSync(ARQ, "utf8")
    .replace(/<!--[\s\S]*?-->/g, "").replace(/<script[\s\S]*?<\/script>/g, "");
  const n = D.numeros;
  c(!new RegExp('class="n"[^>]*>\\s*' + D.decisoes.length + "\\b").test(corpo),
    "[2] a contagem de decisões está digitada no HTML");
  [n.pior, n.melhor].forEach(v =>
    c(!new RegExp("\\b" + v + "% lacuna").test(corpo),
      `[2] a cobertura ${v}% está digitada no HTML`));

  /* [3] toda decisão: o que trava, opções, UMA recomendação */
  D.decisoes.forEach(d => {
    c(d.trava && d.trava.length > 40,
      `[${d.id}] sem dizer o que trava`);
    c(!/\{[a-z_]+\}/.test(d.trava),
      `[${d.id}] chave de número não trocada no texto do que trava`);
    c(d.opcoes.length >= 2,
      `[${d.id}] com menos de duas opções não é decisão`);
    const recs = d.opcoes.filter(o => o.rec).length;
    c(recs === 1,
      `[${d.id}] tem ${recs} recomendações — era para ser exatamente uma`);
    d.opcoes.forEach((o, i) => {
      c(o.t && o.c && o.p,
        `[${d.id}] opção ${i + 1} sem título, custo ou porquê`);
      c(!/\{[a-z_]+\}/.test(o.p),
        `[${d.id}] opção ${i + 1} com chave não trocada`);
    });
  });

  /* [4] toda decisão diz o que acontece se ninguém decidir */
  D.decisoes.forEach(d => c(d.sem_decidir && d.sem_decidir.length > 15,
    `[${d.id}] não diz o que acontece se ninguém decidir`));
  const sds = await p.evaluate(() =>
    [...document.querySelectorAll(".sd")].map(e => e.innerText));
  c(sds.length === D.decisoes.length,
    "[4] nem toda decisão mostra o custo de não decidir na tela");

  /* [5] nada já respondido continua aberto */
  const doc = fs.readFileSync(
    path.join(RAIZ, "docs", "42-repaginacao-risco-de-viagem.md"), "utf8");
  const respondidas = [
    [/~~\*\*Quais 20 lugares semente\?/, "os 20 lugares semente"],
    [/~~\*\*A ODbL do OpenStreetMap obriga/, null],  // falta só o "sim": segue aberta
  ];
  respondidas.forEach(([re, titulo]) => {
    if (!titulo || !re.test(doc)) return;
    c(!D.decisoes.some(d => d.pergunta.toLowerCase().includes(
        titulo.toLowerCase().split(" ").slice(-2).join(" "))),
      `[5] "${titulo}" já foi respondida no docs/42 e continua listada`);
  });
  c(D.decisoes.every(d => d.doc && /pergunta|PARTE|tarefa/i.test(d.doc)),
    "[5] alguma decisão não aponta de onde no plano ela vem");

  /* [6] a página é sobre o projeto, não afirma risco de lugar */
  const todo = await p.evaluate(() => document.body.innerText);
  c(!/\b(lugar|cidade|regi[ãa]o)\s+(é|está)\s+segur/i.test(todo),
    "[6] a página afirma que um lugar é seguro");
  c(!/\b\d+\s*(mortos|feridos|v[íi]timas)\b/i.test(todo),
    "[6] a página traz número de vítimas, que não é dela");

  /* [7] a tela desenhou tudo, sem buraco */
  const tela = await p.evaluate(() => ({
    decs: document.querySelectorAll(".dec").length,
    grupos: document.querySelectorAll(".grupo").length,
    recs: document.querySelectorAll(".op.rec").length,
    barras: document.querySelectorAll(".cob i").length,
    vazios: [...document.querySelectorAll(".perg, .trava, .op .t, .op .p, .sd")]
      .filter(e => !e.innerText.trim()).length }));
  c(tela.decs === D.decisoes.length, `[7] ${tela.decs} decisões na tela`);
  c(tela.recs === D.decisoes.length, "[7] nem toda decisão mostra a recomendação");
  c(tela.grupos === D.grupos.filter(g =>
      D.decisoes.some(d => d.grupo === g.id)).length,
    "[7] grupo sem decisão, ou decisão sem grupo");
  c(tela.barras === n.cobertura.length,
    "[7] a barra de cobertura não tem um traço por lugar");
  c(tela.vazios === 0, `[7] ${tela.vazios} caixas vazias`);

  c(erros.length === 0, "[8] erro de console: " + erros.join(" | "));

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
