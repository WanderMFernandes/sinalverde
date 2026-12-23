/* A PAUTA DA REUNIÃO: o documento que não pode errar na frente do mentor.
 *
 * Uma pauta é diferente de toda outra peça do projeto: ela é lida EM VOZ
 * ALTA, uma vez, sem chance de corrigir. Um número errado aqui custa mais
 * do que num relatório, porque quem ouve não tem a fonte do lado.
 *
 *  [2] todo número vem do banco -- nenhum digitado no HTML;
 *  [3] a pauta não manda abrir página que não existe. É o erro mais
 *      constrangedor possível: clicar e cair em 404 durante a reunião;
 *  [4] o tempo fecha. A soma dos momentos bate com a soma dos blocos, e
 *      cabe numa hora;
 *  [5] toda frase de abertura é FALA, não tópico: aspas e primeira pessoa.
 *      Um tópico vira improviso, e improviso sobre risco erra;
 *  [6] as quatro perguntas difíceis têm resposta E cuidado -- a resposta
 *      sem o cuidado é o que faz prometer demais;
 *  [7] nenhuma data em formato ISO: ninguém fala "dois mil e vinte e seis
 *      traço doze traço vinte e dois";
 *  [8] a pauta não promete o que o projeto não faz (a regra do "seguro"),
 *      e não afirma que não há concorrente.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const ARQ = path.join(RAIZ, "site", "pauta.html");
const P = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "pauta.json"), "utf8"));

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1100, height: 1000 } });
  const erros = [];
  pg.on("console", m => m.type() === "error" && erros.push(m.text()));
  pg.on("pageerror", e => erros.push("uncaught: " + e.message));
  await pg.goto("file://" + ARQ, { waitUntil: "load" });
  await pg.waitForTimeout(500);

  const carregou = await pg.evaluate(() =>
    !!(window.PAUTA && window.PAUTA.momentos.length));
  c(carregou, "[1] a pauta não carregou por file://");
  if (!carregou) { console.log(falhas.join("\n")); await b.close(); process.exit(1); }

  const texto = await pg.evaluate(() => document.body.innerText);
  const n = P.numeros;

  /* [2] nenhum número do banco digitado no HTML */
  const corpo = fs.readFileSync(ARQ, "utf8")
    .replace(/<!--[\s\S]*?-->/g, "").replace(/<script[\s\S]*?<\/script>/g, "");
  [["barragens", n.barragens], ["perguntas", n.perguntas],
   ["universais", n.universais], ["lugares", n.lugares]].forEach(([nome, v]) =>
    c(!new RegExp(">\\s*" + v + "\\s*<").test(corpo),
      `[2] o número de ${nome} (${v}) está digitado no HTML`));

  /* [3] toda página que a pauta manda abrir existe */
  P.momentos.filter(m => m.abre).forEach(m =>
    c(fs.existsSync(path.join(RAIZ, "site", m.abre)),
      `[3] a pauta manda abrir ${m.abre}, que não existe — 404 na reunião`));

  /* [4] o tempo fecha e cabe numa hora */
  P.blocos.forEach(bl => {
    const soma = P.momentos.filter(m => m.bloco === bl.id)
      .reduce((t, m) => t + m.min, 0);
    c(soma === bl.min,
      `[4] o bloco "${bl.titulo}" promete ${bl.min} min e os momentos somam ${soma}`);
  });
  c(P.minutos <= 60, `[4] a pauta pede ${P.minutos} min; não cabe numa hora`);
  c(P.minutos >= 40, `[4] só ${P.minutos} min — curto demais para quatro decisões`);

  /* [5] toda abertura é fala, não tópico */
  P.momentos.forEach(m => {
    c(/^[“"]/.test(m.fala.trim()),
      `[${m.titulo}] a abertura não é uma fala entre aspas: "${m.fala.slice(0, 50)}"`);
    c(m.fala.length > 30 && m.fala.length < 400,
      `[${m.titulo}] fala de ${m.fala.length} caracteres`);
    c(m.porque && m.porque.length > 25,
      `[${m.titulo}] não diz por que este momento existe`);
  });

  /* [6] resposta E cuidado em cada pergunta difícil */
  c(P.dificeis.length >= 3, "[6] menos de três perguntas difíceis previstas");
  P.dificeis.forEach(d => {
    c(d.r && d.r.length > 40, `[6] "${d.p}" sem resposta de verdade`);
    c(d.cuidado && d.cuidado.length > 20,
      `[6] "${d.p}" tem resposta e nenhum cuidado — é assim que se promete demais`);
  });

  /* [7] nenhuma data ISO na tela */
  const iso = texto.match(/\b\d{4}-\d{2}-\d{2}\b/g);
  c(!iso, "[7] data em formato ISO na pauta: " + (iso || []).join(", "));

  /* [8] a pauta não promete o que o projeto não faz */
  /* O que se AFIRMA, não o que se avisa para não dizer: o campo "cuidado"
     contém de propósito a frase proibida ("nunca dizer: não existe
     concorrente"), e varrer a tela inteira acusava justamente o aviso. */
  const afirmado = [
    ...P.momentos.flatMap(m => [m.titulo, m.fala, m.mostra]),
    ...P.dificeis.map(d => d.r),
  ].join("\n");
  c(!/\b(é|e|está|ser[áa])\s+segur[oa]/i.test(afirmado),
    "[8] a pauta diz que algum lugar é seguro");
  c(!/(não|nao)\s+(h[áa]|existe|existem)\s+(nenhum\s+)?concorren/i
      .test(afirmado),
    "[8] a pauta afirma que não há concorrente — nunca dizer isso");
  c(/Hogarfax|Safeture|International SOS/.test(texto),
    "[8] a pauta não nomeia nenhum concorrente real na resposta difícil");
  c(!/\{[a-z_]+\}/.test(texto), "[8] chave de número crua na tela");

  /* [9] a tela desenhou tudo */
  const tela = await pg.evaluate(() => ({
    mom: document.querySelectorAll(".mom").length,
    dif: document.querySelectorAll(".dif").length,
    regua: document.querySelectorAll(".regua div").length,
    fora: document.querySelectorAll("#fora li").length,
    vazios: [...document.querySelectorAll(".fala,.mostra,.porque,.dif .r,.dif .c")]
      .filter(e => !e.innerText.trim()).length }));
  c(tela.mom === P.momentos.length, `[9] ${tela.mom} momentos na tela`);
  c(tela.dif === P.dificeis.length, "[9] perguntas difíceis faltando na tela");
  c(tela.regua === P.blocos.length, "[9] a régua de tempo não tem um bloco por bloco");
  c(tela.fora === P.fora.length, "[9] a lista do que fica fora está incompleta");
  c(tela.vazios === 0, `[9] ${tela.vazios} caixas vazias`);
  c(erros.length === 0, "[9] erro de console: " + erros.join(" | "));

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
