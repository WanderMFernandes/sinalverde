/* NENHUMA PÁGINA ARRASTA DE LADO NO TELEFONE.
 *
 * Quase todo mundo vai abrir isto no celular. Uma página que passa da
 * largura da tela obriga a pessoa a arrastar de lado para ler cada linha
 * -- e ninguém faz isso: fecha.
 *
 * Em 24/12/2026 duas estavam assim e ninguém tinha visto, porque todos os
 * testes olhavam em janela de computador:
 *   apresentacao.html   124px de sobra (duas telas de 310px lado a lado)
 *   relatorio-pago.html 420px de sobra (a folha A4 tem 794px de largura)
 *
 * Mede scrollWidth contra clientWidth: é a barra de rolagem horizontal da
 * página, que é o que a pessoa sente. Um elemento que vaza dentro de um
 * quadro que rola de propósito (a fileira de telas) não conta, e um path
 * de SVG fora do viewBox também não, porque o <svg> corta.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const SITE = path.join(RAIZ, "site");
const SOBRA = 2;        // px: arredondamento de layout, não vazamento
const LARGURAS = [320, 390, 768];   // o menor telefone em uso, o comum, o tablet

function paginas(dir) {
  let r = [];
  for (const f of fs.readdirSync(path.join(SITE, dir || ""))) {
    const rel = (dir ? dir + "/" : "") + f;
    if (fs.statSync(path.join(SITE, rel)).isDirectory()) {
      if (!["telas", "dados", "img"].includes(f)) r = r.concat(paginas(rel));
    } else if (f.endsWith(".html")) r.push(rel);
  }
  return r;
}

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const lista = paginas("").sort();
  c(lista.length >= 15, `[0] só ${lista.length} páginas encontradas`);
  const b = await chromium.launch();

  for (const pag of lista) {
    for (const w of LARGURAS) {
      const p = await b.newPage({ viewport: { width: w, height: 844 } });
      await p.goto("file://" + path.join(SITE, pag), { waitUntil: "load" });
      await p.waitForTimeout(400);
      const r = await p.evaluate(() => {
        const d = document.documentElement;
        const sobra = d.scrollWidth - d.clientWidth;
        if (sobra < 2) return { sobra };
        const culpado = [...document.querySelectorAll("body *")]
          .map(e => [e, e.getBoundingClientRect()])
          .filter(([, b]) => b.width > 0 && b.right > d.clientWidth + 1 &&
                  b.left < d.clientWidth)
          .sort((a, b) => b[1].right - a[1].right)[0];
        return { sobra, quem: culpado
          ? culpado[0].tagName.toLowerCase() +
            (typeof culpado[0].className === "string" && culpado[0].className
              ? "." + culpado[0].className.split(" ")[0] : "")
          : "?" };
      });
      c(r.sobra <= SOBRA,
        `[1] ${pag} em ${w}px: a página arrasta ${r.sobra}px de lado ` +
        `(o mais largo é ${r.quem})`);
      await p.close();
    }
  }

  /* [2] nada de texto miúdo demais para ler no telefone.
   *
   * Dois contextos têm piso próprio, e não é para deixá-los passar: ali o
   * tamanho não é medido contra a tela do telefone.
   *   .folha  -- é uma folha A4 desenhada, de 210mm. Quem lê de verdade
   *              é o papel: 9,3px numa folha desse tamanho são os 7pt de
   *              um rodapé de fonte, normais em documento impresso.
   *   .celular/.fone -- é o aparelho desenhado, na largura real de um
   *              iPhone. A etiqueta de 9,5px é o que apareceria no app;
   *              aumentá-la mentiria sobre como a tela fica.
   * Nos dois o piso é 8px, abaixo do qual ninguém lê em lugar nenhum. */
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  for (const pag of lista) {
    await p.goto("file://" + path.join(SITE, pag), { waitUntil: "load" });
    await p.waitForTimeout(300);
    const r = await p.evaluate(() => {
      const tela = new Set(), desenho = new Set();
      [...document.querySelectorAll("body *")].forEach(e => {
        if (!e.offsetHeight || !e.textContent.trim()) return;
        /* só quem tem texto próprio, não o contêiner que o envolve */
        const proprio = [...e.childNodes].some(n =>
          n.nodeType === 3 && n.textContent.trim().length > 12);
        if (!proprio) return;
        const px = parseFloat(getComputedStyle(e).fontSize);
        const dentro = e.closest(".folha, .celular, .fone");
        const marca = e.tagName.toLowerCase() + " " + px.toFixed(1) + "px";
        if (dentro) { if (px < 8) desenho.add(marca); }
        else if (px < 10.5) tela.add(marca);
      });
      return { tela: [...tela].slice(0, 3), desenho: [...desenho].slice(0, 3) };
    });
    c(r.tela.length === 0,
      `[2] ${pag}: texto abaixo de 10,5px no telefone — ${r.tela.join(", ")}`);
    c(r.desenho.length === 0,
      `[2] ${pag}: texto abaixo de 8px dentro da folha ou do aparelho ` +
      `desenhado, que ninguém lê nem no papel — ${r.desenho.join(", ")}`);
  }
  await p.close();

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram (${lista.length} páginas)`);
  process.exit(falhas.length ? 1 : 0);
})();
