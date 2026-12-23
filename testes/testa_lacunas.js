/* A WIKIPÉDIA DAS LACUNAS: o que esta página não pode fazer.
 *
 * Abre por file:// de propósito. A página carrega o banco por <script src>
 * e não por fetch, então roda de pendrive, de CD de prefeitura e de pasta
 * compartilhada -- e isso é testado aqui, não prometido.
 *
 * As checagens que importam, e por que existem:
 *
 *  [4] CADA PERGUNTA DIZ QUEM SABERIA RESPONDÊ-LA, e o texto é do próprio
 *      molde. Esta nasceu de um erro: COMO_RESPONDER estava indexado por
 *      CATEGORIA, e dois pares de moldes dividem categoria, de modo que
 *      "o que você diria a quem chega aqui?" respondia "quem saberia: quem
 *      trabalha na unidade". Certo para a categoria, errado para a
 *      pergunta. O teste compara cada card com o molde que o gerou.
 *
 *  [6] A REGRA 3 É VISÍVEL ANTES DE ENVIAR. Com fonte vira afirmação, sem
 *      fonte entra como relato -- e a pessoa vê a diferença enquanto
 *      digita, não depois. Uma página que só prometesse isso no rodapé
 *      passaria em qualquer teste de texto e falharia no que importa.
 *
 *  [7] AS CATEGORIAS FECHADAS NÃO APARECEM NO FORMULÁRIO. Crime em grão
 *      fino, dificuldade de locomoção e qualquer coisa que gere alerta
 *      são recusados por desenho: não basta não convidar, tem de não
 *      haver a opção.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const PAGINA = "file://" + path.join(RAIZ, "site", "lacunas.html");
const BANCO = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "lacunas.json"), "utf8"));

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1000 } });
  const erros = [];
  p.on("console", m => m.type() === "error" && erros.push(m.text()));
  p.on("pageerror", e => erros.push("uncaught: " + e.message));

  await p.goto(PAGINA, { waitUntil: "load" });
  await p.waitForTimeout(700);

  /* [1] o banco carregou por <script src>, sem servidor */
  const temBanco = await p.evaluate(() => !!(window.LACUNAS &&
    window.LACUNAS.tipos && window.LACUNAS.tipos.length));
  c(temBanco, "[1] o banco não carregou por file:// — a página não roda de pendrive");
  if (!temBanco) { console.log(falhas.join("\n")); await b.close(); process.exit(1); }

  /* [2] nenhum número da página foi digitado no HTML */
  const fonte = fs.readFileSync(path.join(RAIZ, "site", "lacunas.html"), "utf8");
  const corpo = fonte.replace(/<!--[\s\S]*?-->/g, "");
  c(!new RegExp("\\b" + BANCO.total_lacunas + "\\b").test(corpo),
    `[2] o total ${BANCO.total_lacunas} está escrito no HTML em vez de vir do banco`);
  c(!new RegExp("\\b" + BANCO.total_lugares + " lugares").test(corpo),
    "[2] a contagem de lugares está escrita no HTML");

  /* [3] a grade tem uma linha por lugar e um quadrado azul por lacuna */
  const grade = await p.evaluate(() => ({
    linhas: document.querySelectorAll("table.gl tbody tr").length,
    azuis: document.querySelectorAll("table.gl td.falta").length,
    colunas: document.querySelectorAll("table.gl thead th").length - 1 }));
  c(grade.linhas === BANCO.total_lugares,
    `[3] a grade tem ${grade.linhas} linhas, o banco tem ${BANCO.total_lugares} lugares`);
  c(grade.azuis === BANCO.total_lacunas,
    `[3] a grade mostra ${grade.azuis} lacunas, o banco tem ${BANCO.total_lacunas}`);
  c(grade.colunas === BANCO.tipos.length,
    `[3] a grade tem ${grade.colunas} colunas, o banco tem ${BANCO.tipos.length} tipos`);

  /* [4] cada card traz a pergunta, o "quem saberia" e a fonte DO SEU MOLDE */
  const cards = await p.evaluate(() => [...document.querySelectorAll(".tipo")]
    .map(e => e.innerText));
  c(cards.length === BANCO.tipos.length, "[4] faltam cards de tipo");
  BANCO.tipos.forEach((t, i) => {
    const txt = cards[i] || "";
    c(txt.includes(t.pergunta),
      `[4] o card ${i + 1} não traz a pergunta de ${t.molde}`);
    c(t.como.quem && txt.includes(t.como.quem),
      `[4] ${t.molde}: o "quem saberia" não é o do seu molde`);
    c(t.como.fonte && txt.includes(t.como.fonte),
      `[4] ${t.molde}: a fonte mostrada não é a do seu molde`);
  });

  /* [4b] nenhuma pergunta repete o "quem saberia" de outra sem ser a mesma
     — era exatamente assim que a colisão por categoria se manifestava */
  const porQuem = {};
  BANCO.tipos.forEach(t => {
    (porQuem[t.como.quem] = porQuem[t.como.quem] || []).push(t.molde); });
  Object.keys(porQuem).forEach(q => {
    c(porQuem[q].length === 1,
      `[4b] "${String(q).slice(0, 40)}…" serve a ${porQuem[q].join(" e ")} — colisão`);
  });

  /* [5] nenhuma caixa da página está vazia */
  const vazios = await p.evaluate(() => [...document.querySelectorAll(
    ".tipo .q, .tipo .cnt, .fech h3, .fech p, .placar .n, .placar .r, .regras li")]
    .filter(e => !e.innerText.trim()).length);
  c(vazios === 0, `[5] ${vazios} caixas vazias na página`);

  /* [6] A REGRA 3, AO VIVO: sem fonte é relato, com fonte é afirmação */
  await p.fill("#f-resp", "o posto do centro atende a noite toda");
  await p.waitForTimeout(220);
  const semFonte = await p.evaluate(() => ({
    classe: (document.querySelector(".sel") || {}).className || "",
    texto: (document.querySelector(".sel") || {}).innerText || "",
    previa: document.getElementById("previa").innerText }));
  c(/relato/.test(semFonte.classe),
    "[6] sem fonte, a página não avisa que entra como relato");
  c(/relato/i.test(semFonte.texto) && !/oficial(?!,)/.test(semFonte.texto.split("nunca")[0]),
    "[6] o aviso de relato não diz o que acontece");
  c(/nenhuma|relato/i.test(semFonte.previa),
    "[6] a prévia não registra a ausência de fonte");

  await p.fill("#f-fonte", "liguei e confirmaram, em 23/12/2026");
  await p.waitForTimeout(220);
  const comFonte = await p.evaluate(() => ({
    classe: (document.querySelector(".sel") || {}).className || "",
    previa: document.getElementById("previa").innerText }));
  c(/afirm/.test(comFonte.classe),
    "[6] com fonte, a página não diz que vira afirmação");
  c(comFonte.previa.includes("liguei e confirmaram"),
    "[6] a fonte digitada não aparece na prévia");

  /* [7] as categorias fechadas não têm como ser escolhidas */
  const opcoes = await p.evaluate(() => {
    const t = [];
    document.querySelectorAll("#f-lugar option, #f-perg option")
      .forEach(o => t.push(o.textContent.toLowerCase()));
    return t.join(" | "); });
  ["crime", "assalto", "roubo", "locomo", "cadeirante", "evacua"]
    .forEach(palavra => c(!opcoes.includes(palavra),
      `[7] o formulário oferece "${palavra}", que é categoria fechada`));
  const fechadas = await p.evaluate(() =>
    document.querySelectorAll(".fech").length);
  c(fechadas === BANCO.fechadas.length,
    "[7] a página não lista todas as categorias fechadas e o porquê de cada");

  /* [8] a página promete fila, e não finge enviar */
  const txtTodo = await p.evaluate(() => document.body.innerText);
  c(/fila/i.test(txtTodo), "[8] a página não diz que a resposta entra em fila");
  c(!/enviad[oa] com sucesso|obrigad[oa] pelo envio/i.test(txtTodo),
    "[8] a página finge ter enviado algo");
  c(/não existe|ainda não/i.test(txtTodo),
    "[8] a página não admite que o envio automático ainda não existe");
  c(!/<form\b/i.test(fonte) || /onsubmit/i.test(fonte),
    "[8] há um <form> que pode submeter para lugar nenhum");

  /* [9] trocar de lugar troca as perguntas, e todas são do lugar escolhido */
  const nomes = BANCO.lugares.map(l => l.nome);
  for (const nome of [nomes[0], nomes[Math.floor(nomes.length / 2)],
                      nomes[nomes.length - 1]]) {
    await p.selectOption("#f-lugar", nome);
    await p.waitForTimeout(160);
    const perg = await p.evaluate(() => [...document.querySelectorAll("#f-perg option")]
      .map(o => o.textContent));
    const esperado = BANCO.lugares.filter(l => l.nome === nome)[0].abertas.length;
    c(perg.length === esperado,
      `[9] ${nome}: ${perg.length} perguntas no formulário, ${esperado} no banco`);
    const validas = new Set(BANCO.tipos.map(t => t.pergunta));
    c(perg.every(x => validas.has(x)),
      `[9] ${nome}: pergunta no formulário que não existe no banco`);
  }

  /* [10] a página não emite alerta nem dá conselho médico por conta própria */
  c(!/\bliga (já|agora)\b|\bevacue\b|\bsaia agora\b/i.test(txtTodo),
    "[10] a página emite instrução de emergência por conta própria");
  c(/defesa civil/i.test(txtTodo),
    "[10] a página não diz de quem é a competência do alerta");

  c(erros.length === 0, "[11] erro de console: " + erros.join(" | "));

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
