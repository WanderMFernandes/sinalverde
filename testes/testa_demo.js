/* O DEMO DA CAPA: A TELA QUE ANDA.
 *
 * O demo é a primeira coisa que a pessoa vê em DUAS páginas -- a porta
 * de entrada e a apresentação -- e as duas rodam o mesmo demo.js. É
 * exatamente o tipo de peça que quebra calada: um arquivo de telas
 * renomeado, um passo que aponta para um PNG que não existe mais, e a
 * capa do site passa a mostrar um ícone de imagem partida para todo
 * mundo que entra.
 *
 * O que este teste garante, e por quê:
 *
 *   os seis PNGs existem     um passo que aponta para arquivo que
 *                            sumiu só aparece ao vivo, na capa
 *   o rodízio anda           sem isso o demo é uma foto cara
 *   clicar PARA o rodízio    quem clicou quer olhar, não ser levado
 *   o primeiro passo está    sem JS a capa mostra o passo 1, não um
 *     no HTML                 buraco
 *   movimento reduzido       nada se move, e a legenda diz onde ver
 *   a legenda muda junto     a frase é o que faz o demo demonstrar em
 *                            vez de descrever; dessincronizada, ela
 *                            mente sobre a tela que está à vista
 *
 * E a jornada é conferida contra o que ela promete ser: a ORDEM REAL
 * de uso. O primeiro passo tem de ser a busca e o último o socorro --
 * não por estética, mas porque é a ordem em que a pessoa faz as
 * coisas, e é isso que a capa está afirmando ao mostrá-la.
 */
"use strict";
const { chromium } = require("playwright");
const { spawn } = require("node:child_process");
const net = require("node:net");
const path = require("node:path");
const fs = require("node:fs");

const RAIZ = path.join(__dirname, "..");
const SITE = path.join(RAIZ, "site");
const TELAS = path.join(SITE, "maquete", "telas-novas");

/* As duas páginas que mostram o demo. Se uma terceira passar a mostrá-lo,
   entra aqui: o teste não descobre sozinho, e deve ser assim -- a lista
   é a declaração de onde a peça aparece. */
const PAGINAS = ["index.html", "apresentacao.html"];

let ok = 0;
const falhas = [];

function checa(nome, passou, detalhe) {
  if (passou) { ok++; console.log("  ok   " + nome); }
  else {
    falhas.push(nome + (detalhe ? " -- " + detalhe : ""));
    console.log("  FALHOU " + nome + (detalhe ? "\n         " + detalhe : ""));
  }
}

function portaLivre() {
  return new Promise((aceita, erro) => {
    const s = net.createServer();
    s.on("error", erro);
    s.listen(0, "127.0.0.1", () => {
      const { port } = s.address();
      s.close(() => aceita(port));
    });
  });
}

function esperaSubir(base, ate) {
  return new Promise((aceita, erro) => {
    const tenta = () => {
      const req = require("node:http").get(base, (r) => { r.resume(); aceita(); });
      req.on("error", () => {
        if (Date.now() > ate) erro(new Error("o servidor de teste nao subiu"));
        else setTimeout(tenta, 120);
      });
    };
    tenta();
  });
}

/* Os passos saem de demo.js lido como texto, não de uma cópia escrita
   aqui. Uma cópia é uma segunda fonte da verdade: ela concorda com o
   código no dia em que é escrita e diverge calada depois. */
function leOsPassos() {
  const texto = fs.readFileSync(path.join(SITE, "demo.js"), "utf8");
  const bloco = texto.match(/var PASSOS = \[([\s\S]*?)\];/);
  if (!bloco) return null;
  const passos = [];
  const linha = /\["([^"]+)",\s*"([^"]+)"\]/g;
  let m;
  while ((m = linha.exec(bloco[1]))) passos.push([m[1], m[2]]);
  return passos;
}

(async () => {
  console.log("\x1b[1m===== testa_demo.js\x1b[0m\n");

  console.log("[1] a jornada: os passos, os arquivos e a ordem");
  const passos = leOsPassos();
  checa("demo.js declara a lista de passos", !!passos && passos.length > 0);
  if (!passos) {
    console.log("\n0/1 -- sem a lista nao ha o que conferir");
    process.exit(1);
  }
  checa("sao seis passos", passos.length === 6, "sao " + passos.length);

  for (const [arquivo] of passos) {
    checa("a tela " + arquivo + ".png existe",
      fs.existsSync(path.join(TELAS, arquivo + ".png")));
  }

  /* A ordem é o conteúdo: a capa afirma, ao tocar isto, que é assim
     que se usa o produto. Começar pelo mapa e terminar na busca seria
     uma afirmação diferente, e falsa. */
  checa("comeca pela busca", /busca/.test(passos[0][0]), passos[0][0]);
  checa("termina no socorro", /soro|socorro/.test(passos[5][0]), passos[5][0]);
  checa("a viagem vem logo depois da busca",
    /viagem/.test(passos[1][0]), passos[1][0]);

  for (const [arquivo, frase] of passos) {
    checa("o passo " + arquivo + " tem frase",
      typeof frase === "string" && frase.length > 8 && /[.?!]$/.test(frase),
      frase);
  }

  const PORTA = await portaLivre();
  const BASE = "http://127.0.0.1:" + PORTA + "/";
  const servidor = spawn("python3",
    ["-I", "-m", "http.server", String(PORTA), "--bind", "127.0.0.1"],
    { cwd: SITE, stdio: "ignore" });
  const derruba = () => { try { servidor.kill(); } catch (e) { /* já morreu */ } };

  let navegador;
  try {
    await esperaSubir(BASE, Date.now() + 10000);
    navegador = await chromium.launch();

    for (const pagina of PAGINAS) {
      console.log("\n[2] " + pagina);
      const aba = await navegador.newPage({ viewport: { width: 1180, height: 900 } });
      const erros = [];
      aba.on("pageerror", (e) => erros.push(String(e).slice(0, 160)));
      const quebrados = [];
      aba.on("response", (r) => {
        if (r.status() >= 400) quebrados.push(r.status() + " " + r.url().split("/").pop());
      });

      await aba.goto(BASE + pagina, { waitUntil: "load" });
      await aba.waitForTimeout(1100);

      const inicio = await aba.evaluate(() => {
        const t = document.getElementById("demo-tela");
        const d = document.getElementById("demo-diz");
        const b = document.getElementById("demo-barra");
        return {
          tem: !!(t && d && b),
          tela: t ? t.src.split("/").pop() : "",
          frase: d ? d.textContent.trim() : "",
          tracos: b ? b.children.length : 0,
          alt: t ? (t.getAttribute("alt") || "") : ""
        };
      });

      checa("o demo esta na pagina", inicio.tem);
      if (!inicio.tem) { await aba.close(); continue; }

      checa("abre no primeiro passo", inicio.tela === passos[0][0] + ".png",
        inicio.tela);
      checa("a frase do primeiro passo esta no HTML",
        inicio.frase === passos[0][1], inicio.frase);
      checa("a barrinha tem um traco por passo",
        inicio.tracos === passos.length, String(inicio.tracos));
      checa("a imagem tem alt", inicio.alt.length > 10, inicio.alt);

      /* Anda sozinho. Dois ciclos e meio: um só poderia passar por
         acaso se a página tivesse recarregado. */
      await aba.waitForTimeout(5600);
      const depois = await aba.evaluate(() => ({
        tela: document.getElementById("demo-tela").src.split("/").pop(),
        frase: document.getElementById("demo-diz").textContent.trim(),
        cheios: document.querySelectorAll(".demo-barra .foi").length
      }));
      checa("a tela trocou sozinha", depois.tela !== inicio.tela, depois.tela);
      checa("a legenda acompanha a tela",
        passos.some(([a, f]) => a + ".png" === depois.tela && f === depois.frase),
        depois.tela + " diz: " + depois.frase);
      checa("a barrinha marcou o caminho", depois.cheios > 0,
        String(depois.cheios));

      /* Clicar leva ao passo E para o rodízio. O segundo é o que
         importa: sem ele, a pessoa clica para ler e a tela foge. */
      await aba.evaluate(() => {
        document.querySelectorAll(".demo-barra button")[4].click();
      });
      await aba.waitForTimeout(260);
      const clicou = await aba.evaluate(() => ({
        tela: document.getElementById("demo-tela").src.split("/").pop(),
        parado: document.getElementById("demo").classList.contains("parado")
      }));
      checa("clicar no quinto traco vai ao quinto passo",
        clicou.tela === passos[4][0] + ".png", clicou.tela);
      checa("e marca o demo como parado", clicou.parado);
      await aba.waitForTimeout(3200);
      const ficou = await aba.evaluate(() =>
        document.getElementById("demo-tela").src.split("/").pop());
      checa("e a tela nao foge depois do clique", ficou === clicou.tela, ficou);

      checa("sem erro de console", erros.length === 0, erros.join(" | "));
      checa("sem arquivo faltando", quebrados.length === 0, quebrados.join(" | "));
      await aba.close();

      /* Movimento reduzido: nada anda, e a legenda não deixa a pessoa
         sem saber onde ver o resto. */
      const quieta = await navegador.newPage({
        viewport: { width: 1180, height: 900 }, reducedMotion: "reduce"
      });
      await quieta.goto(BASE + pagina, { waitUntil: "load" });
      await quieta.waitForTimeout(600);
      const antes = await quieta.evaluate(() =>
        document.getElementById("demo-tela").src.split("/").pop());
      await quieta.waitForTimeout(5600);
      const q = await quieta.evaluate(() => ({
        tela: document.getElementById("demo-tela").src.split("/").pop(),
        frase: document.getElementById("demo-diz").textContent.trim(),
        cheios: document.querySelectorAll(".demo-barra .foi").length
      }));
      checa("com movimento reduzido a tela nao troca", q.tela === antes, q.tela);
      checa("e a legenda diz onde ver as telas", /galeria/i.test(q.frase), q.frase);
      checa("e os tracos ficam todos cheios", q.cheios === passos.length,
        String(q.cheios));
      await quieta.close();
    }
  } finally {
    if (navegador) await navegador.close();
    derruba();
  }

  console.log("");
  if (falhas.length) {
    console.log("\x1b[31m" + ok + " ok, " + falhas.length + " FALHARAM\x1b[0m");
    falhas.forEach((f) => console.log("  - " + f));
    process.exit(1);
  }
  console.log("\x1b[32m" + ok + "/" + ok + " checagens passaram\x1b[0m");
})().catch((e) => { console.error(e); process.exit(1); });
