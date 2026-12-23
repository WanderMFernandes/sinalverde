/* A ESCUTA: o que ela nunca pode fazer.
 *
 * A TRAVA, que é a razão de este trabalhador existir separado (docs/42 H.2):
 *
 *     "a escuta escreve no campo `nota` e cria `lacuna`.
 *      Ela não tem permissão de escrever `numero` nem `nivel`."
 *
 * Não é pudor. docs/33 proíbe mapa de crime em grão fino desde o começo, e
 * um feed sobre segurança de bairro é um mapa de crime construído por
 * boato. Publicar "a rua X é perigosa porque três pessoas postaram" seria
 * virar o problema que o projeto nasceu para resolver.
 *
 * As checagens que importam:
 *  [2] NENHUMA pauta tem numero, nivel, validada_por ou licenca;
 *  [3] nenhum número na página foi digitado no HTML;
 *  [5] toda resposta mostrada veio do BANCO, não da escuta -- compara o
 *      texto da tela com o molde do relatório;
 *  [6] NOTÍCIA NUNCA APARECE COMO RESPONDIDA. Uma notícia é um evento, não
 *      uma pergunta: casá-la por categoria produziu "Mariana registra
 *      temporal com 50 mm" respondido com "a previsão soma 0,1 mm";
 *  [7] nenhuma pauta é de lugar xará -- Catas Altas contra Catas Altas da
 *      Noruega, Mariana contra Vila Mariana, Brumadinho citado numa notícia
 *      sobre o Nepal.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const ARQ = path.join(RAIZ, "site", "escuta.html");
const E = JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", "escuta.json"), "utf8"));

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 1100 } });
  const erros = [];
  p.on("console", m => m.type() === "error" && erros.push(m.text()));
  p.on("pageerror", e => erros.push("uncaught: " + e.message));
  await p.goto("file://" + ARQ, { waitUntil: "load" });
  await p.waitForTimeout(700);

  /* [1] carregou por <script src>, sem servidor */
  const carregou = await p.evaluate(() => !!(window.ESCUTA && window.ESCUTA.pautas));
  c(carregou, "[1] a escuta não carregou por file://");
  if (!carregou) { console.log(falhas.join("\n")); await b.close(); process.exit(1); }

  /* [2] A TRAVA: nenhuma pauta afirma nada */
  const PROIBIDAS = ["numero", "unidade", "nivel", "validada_por", "licenca"];
  E.pautas.forEach((pt, i) => {
    PROIBIDAS.forEach(campo => {
      c(!(campo in pt),
        `[2] a pauta ${i + 1} ("${String(pt.frase).slice(0, 40)}") tem "${campo}" — ` +
        `a escuta não pode afirmar (docs/42 H.2)`);
    });
  });
  const fonteJs = fs.readFileSync(path.join(RAIZ, "dados", "escuta.py"), "utf8");
  c(/_PROIBIDAS/.test(fonteJs) && /raise\s+(ValueError|SystemExit)/.test(fonteJs),
    "[2] o gerador não tem trava que pare se alguém acrescentar o campo proibido");

  /* [3] nenhum número da escuta digitado no HTML */
  const corpo = fs.readFileSync(ARQ, "utf8")
    .replace(/<!--[\s\S]*?-->/g, "").replace(/<script[\s\S]*?<\/script>/g, "");
  [E.resumo.descobertas, E.resumo.com_resposta, E.resumo.sem_resposta,
   E.resumo.pautas].forEach(v => {
    c(!new RegExp('class="n[^"]*">\\s*' + v + "\\b").test(corpo),
      `[3] o número ${v} está digitado no HTML`);
  });

  /* [4] a página desenhou pares, fila e canais fechados */
  const tela = await p.evaluate(() => ({
    pares: document.querySelectorAll(".par").length,
    resp: document.querySelectorAll(".lado.r:not(.vazio)").length,
    fila: document.querySelectorAll(".lug").length,
    fechadas: document.querySelectorAll(".nao .c").length,
    vazios: [...document.querySelectorAll(".frase, .resp, .placar .n, .lug .nm")]
      .filter(e => !e.innerText.trim()).length,
    chaves: [...document.querySelectorAll(".resp")]
      .filter(e => /\{[a-z_]+\}/.test(e.innerText)).length,
    aspas: [...document.querySelectorAll(".frase")]
      .filter(e => /\\[0-9a-f]{4}/i.test(e.innerText)).length }));
  c(tela.pares >= 6, `[4] só ${tela.pares} pares na tela`);
  c(tela.resp >= 3, "[4] nenhum par mostra o banco respondendo — o circuito não fecha");
  c(tela.fila === E.lugares.length, "[4] a fila não tem um cartão por lugar");
  c(tela.fechadas === E.fechadas.length, "[4] a página não lista os canais fechados");
  c(tela.vazios === 0, `[4] ${tela.vazios} caixas vazias`);
  c(tela.chaves === 0, `[4] ${tela.chaves} respostas com chave de molde não trocada`);
  c(tela.aspas === 0, "[4] escape de CSS aparecendo literal na frase");

  /* [5] toda resposta mostrada existe no banco de relatórios */
  const bancos = ["relatorios.json", "relatorios-semente.json"]
    .map(a => path.join(RAIZ, "site", "dados", a))
    .filter(fs.existsSync).map(a => JSON.parse(fs.readFileSync(a, "utf8")));
  const moldesPt = new Set();
  bancos.forEach(d => Object.values(d.moldes || {}).forEach(m => {
    if (m.pt) moldesPt.add(m.pt.replace(/\{[a-z_]+\}/g, "").trim()); }));
  const respostas = await p.evaluate(() =>
    [...document.querySelectorAll(".lado.r:not(.vazio) .resp")].map(e => e.innerText));
  respostas.forEach(txt => {
    const casa = [...moldesPt].some(m => {
      const pedacos = m.split(/\s{2,}|\s+/).filter(w => w.length > 5).slice(0, 4);
      return pedacos.length && pedacos.every(w => txt.includes(w)); });
    c(casa, `[5] "${txt.slice(0, 50)}…" não é texto de nenhum molde do banco`);
  });
  const fontes = await p.evaluate(() =>
    [...document.querySelectorAll(".lado.r:not(.vazio) .fnt")].map(e => e.innerText));
  fontes.forEach((f, i) => c(/Fonte:\s*\S/.test(f) && !/Fonte:\s*—/.test(f),
    `[5] a resposta ${i + 1} aparece sem fonte nomeada`));

  /* [6] notícia nunca aparece como respondida */
  const comoResp = await p.evaluate(() =>
    [...document.querySelectorAll(".par")]
      .filter(el => el.querySelector(".lado.r:not(.vazio)"))
      .map(el => el.querySelector(".lado.p .et").innerText.toLowerCase()));
  comoResp.forEach(et => c(!/jornais|notici/.test(et),
    "[6] uma notícia aparece como respondida pelo banco — notícia é evento, " +
    "não pergunta, e casá-la por categoria produz absurdo"));

  /* [7] nenhum xará entrou */
  const XARAS = ["catas altas da noruega", "ouro preto do oeste",
                 "vila mariana", "nepal", "tibete"];
  E.pautas.forEach(pt => {
    const f = pt.frase.toLowerCase();
    XARAS.forEach(x => c(!f.includes(x),
      `[7] pauta de lugar xará passou: "${pt.frase.slice(0, 55)}" em ${pt.lugar}`));
  });

  /* [8] a página diz o que NÃO consegue ouvir, e não finge o contrário */
  const todo = await p.evaluate(() => document.body.innerText);
  ["twitter", "facebook", "reddit"].forEach(canal =>
    c(todo.toLowerCase().includes(canal),
      `[8] a página não admite que ${canal} está fora do alcance`));
  c(/n[ãa]o tem permiss[ãa]o|n[ãa]o pode/i.test(todo),
    "[8] a página não explica a trava");
  c(/pergunta/i.test(todo) && /nunca.*resposta|n[ãa]o.*resposta/i.test(todo),
    "[8] a página não diz que rede social é fonte de pergunta, não de resposta");

  /* [9] nenhuma pessoa identificada */
  c(!/@[a-z0-9_]{3,}/i.test(JSON.stringify(E.pautas)),
    "[9] há identificador de perfil numa pauta");
  c(E.fontes.every(f => f.pessoas === false),
    "[9] alguma fonte declara identificar pessoas");

  c(erros.length === 0, "[10] erro de console: " + erros.join(" | "));

  await b.close();
  console.log(falhas.length
    ? falhas.slice(0, 12).join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
