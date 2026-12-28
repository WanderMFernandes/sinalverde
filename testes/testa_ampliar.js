/* TODA TELA ABRE GRANDE.
 *
 * As telas aparecem pequenas em toda parte -- 152px na faixa da porta de
 * entrada, 216px na galeria -- e o produto inteiro está escrito DENTRO
 * delas: o número, a fonte, o que fazer. Mostrá-las pequenas e sem poder
 * ampliar é esconder o produto. Este teste garante que, em toda página
 * que mostra tela, qualquer uma abre grande e dá para ler.
 *
 * O que ele cobre, e por que cada um apanhou um defeito real:
 *
 *  [2] toda tela é tocável -- na faixa da porta de entrada elas estavam
 *      dentro de um <a> que envolvia a faixa toda, e o link ganhava: nove
 *      telas registradas, nenhuma abria;
 *  [3] o caminho -- a galeria serve "telas/01.png" e a porta de entrada
 *      "maquete/telas/01.png"; o reconhecedor só aceitava o segundo, e na
 *      galeria nada ampliava;
 *  [4] sem repetida -- as três do leque também estão na fileira, e a
 *      caixa dizia "1 de 33" numa maquete de 30;
 *  [5] abre a tela que foi tocada, e não a gêmea errada;
 *  [6] fecha de todo jeito, e devolve a rolagem da página;
 *  [7] a tela grande mantém a proporção (o mesmo defeito que esticou a
 *      galeria em 216x1688).
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const SITE = path.join(RAIZ, "site");
const QUE_E_TELA = (() => {
  const fonte = fs.readFileSync(
    path.join(__dirname, "..", "site", "ampliar.js"), "utf8");
  const m = fonte.match(/var TELAS = (\/.+\/[a-z]*);/);
  if (!m) throw new Error("não achei a regra TELAS em site/ampliar.js");
  return new RegExp(m[1].slice(1, m[1].lastIndexOf("/")),
                    m[1].slice(m[1].lastIndexOf("/") + 1));
})();

const PAGINAS = ["index.html", "apresentacao.html", "maquete/index.html",
                 "maquete/redesenho.html"];

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

const rola = async p => {
  await p.evaluate(async () => {
    for (let y = 0; y < document.body.scrollHeight; y += 700) {
      window.scrollTo(0, y);
      await new Promise(r => setTimeout(r, 40));
    }
    window.scrollTo(0, 0);
  });
  await p.waitForTimeout(400);
};

(async () => {
  const b = await chromium.launch();

  /* [1] as duas peças existem e são carregadas por quem mostra tela */
  ["ampliar.js", "ampliar.css"].forEach(f =>
    c(fs.existsSync(path.join(SITE, f)), `[1] falta site/${f}`));
  PAGINAS.forEach(pag => {
    const s = fs.readFileSync(path.join(SITE, pag), "utf8");
    c(/ampliar\.js/.test(s), `[1] ${pag} não carrega ampliar.js`);
    c(/ampliar\.css/.test(s), `[1] ${pag} não carrega ampliar.css`);
  });

  for (const pag of PAGINAS) {
    const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
    const erros = [];
    p.on("pageerror", e => erros.push(e.message));
    p.on("console", m => m.type() === "error" && erros.push(m.text()));
    await p.goto("file://" + path.join(SITE, pag), { waitUntil: "load" });
    await rola(p);

    /* [2] toda tela da página é tocável */
    const contas = await p.evaluate(regra => {
      const QUE_E_TELA = new RegExp(regra.fonte, regra.marcas);
      const telas = [...document.images].filter(i =>
        !i.closest(".sv-amp") &&
        QUE_E_TELA.test(i.getAttribute("src") || ""));
      return { telas: telas.length,
               tocaveis: telas.filter(i => i.style.cursor === "zoom-in").length,
               comTeclado: telas.filter(i => i.tabIndex === 0).length };
    }, { fonte: QUE_E_TELA.source, marcas: QUE_E_TELA.flags });
    c(contas.telas > 0, `[2] ${pag} não mostra nenhuma tela`);
    c(contas.tocaveis === contas.telas,
      `[2] ${pag}: ${contas.telas} telas e só ${contas.tocaveis} abrem — ` +
      "uma tela dentro de um <a> nunca amplia, o link ganha");
    c(contas.comTeclado === contas.telas,
      `[2] ${pag}: ${contas.telas - contas.comTeclado} telas sem acesso ` +
      "pelo teclado");

    /* [3] e [4]: abre, conta certo, e sem repetida */
    const alvo = await p.$('img[style*="zoom-in"]');
    await alvo.click();
    await p.waitForTimeout(400);
    const aberto = await p.evaluate(() => {
      const cx = document.querySelector(".sv-amp");
      const g = cx && cx.querySelector("img");
      return { on: !!(cx && cx.classList.contains("on")),
        src: g ? g.getAttribute("src") : null,
        larg: g ? g.offsetWidth : 0, alt: g ? g.offsetHeight : 0,
        nat: g ? g.naturalWidth / g.naturalHeight : 0,
        legenda: (cx && cx.querySelector(".sv-amp-leg").textContent) || "",
        cont: (cx && cx.querySelector(".sv-amp-cont").textContent) || "",
        rolagemPresa: document.documentElement.style.overflow === "hidden" };
    });
    c(aberto.on, `[3] ${pag}: tocar numa tela não abriu nada`);
    c(aberto.rolagemPresa, `[3] ${pag}: o fundo continua rolando`);
    c(aberto.legenda.length > 10,
      `[3] ${pag}: a tela grande saiu sem legenda — ela vem do alt`);

    /* [4] o total não conta a mesma tela duas vezes */
    const m = aberto.cont.match(/(\d+) de (\d+)/);
    c(!!m, `[4] ${pag}: contador ilegível ("${aberto.cont}")`);
    if (m) {
      /* sem a imagem da própria caixa, que depois de aberta também
         carrega o caminho de uma tela */
      const unicas = await p.evaluate(regra => {
        const QUE_E_TELA = new RegExp(regra.fonte, regra.marcas);
        return new Set([...document.images]
          .filter(i => !i.closest(".sv-amp") &&
                  QUE_E_TELA.test(i.getAttribute("src") || ""))
          .map(i => i.getAttribute("src"))).size;
      }, { fonte: QUE_E_TELA.source, marcas: QUE_E_TELA.flags });
      c(+m[2] === unicas,
        `[4] ${pag}: a caixa diz "de ${m[2]}" e a página tem ${unicas} ` +
        "telas diferentes — está contando repetida");
    }

    /* [5] abriu a que foi tocada */
    const tocada = await alvo.getAttribute("src");
    c((aberto.src || "").split("/").pop() === tocada.split("/").pop(),
      `[5] ${pag}: tocou em ${tocada.split("/").pop()} e abriu ` +
      `${(aberto.src || "").split("/").pop()}`);

    /* [7] a tela grande não está esticada, e é grande de verdade */
    const prop = aberto.larg / aberto.alt;
    c(Math.abs(prop - aberto.nat) / aberto.nat < 0.02,
      `[7] ${pag}: a tela grande saiu ${aberto.larg}x${aberto.alt}, ` +
      "esticada");
    c(aberto.alt >= 560,
      `[7] ${pag}: a tela grande tem ${aberto.alt}px de altura — pequena ` +
      "demais para ler o que está escrita nela");

    /* a seta anda */
    await p.keyboard.press("ArrowRight");
    await p.waitForTimeout(300);
    const dps = await p.evaluate(() =>
      document.querySelector(".sv-amp img").getAttribute("src"));
    c(dps !== aberto.src, `[6] ${pag}: a seta não troca de tela`);

    /* [6] Esc fecha e devolve a rolagem */
    await p.keyboard.press("Escape");
    await p.waitForTimeout(300);
    c(await p.evaluate(() =>
      !document.querySelector(".sv-amp").classList.contains("on") &&
      document.documentElement.style.overflow === ""),
      `[6] ${pag}: Esc não fechou, ou a página ficou travada sem rolar`);

    /* e clicar no fundo também fecha */
    await alvo.click();
    await p.waitForTimeout(300);
    await p.mouse.click(12, 12);
    await p.waitForTimeout(300);
    c(await p.evaluate(() =>
      !document.querySelector(".sv-amp").classList.contains("on")),
      `[6] ${pag}: clicar no fundo não fecha`);

    c(erros.length === 0, `[8] ${pag}: erro de console — ${erros[0]}`);
    await p.close();
  }

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram`);
  process.exit(falhas.length ? 1 : 0);
})();
