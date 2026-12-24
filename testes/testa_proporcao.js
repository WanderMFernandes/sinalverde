/* NENHUMA TELA ESTICADA.
 *
 * As 30 telas são PNGs de 780x1688 e as tags trazem width/height como
 * atributos HTML -- o que é certo: o navegador reserva o espaço antes de
 * a imagem carregar, e a página não pula. Mas um CSS que muda só a
 * LARGURA deixa a altura presa no atributo, e a tela estica.
 *
 * Foi o que aconteceu na galeria em 24/12/2026: 216 de largura por 1688
 * de altura, uma tela esticada seis vezes, no ar, e nenhum teste viu --
 * porque todos olhavam o que a página DIZ, e nenhum olhava o que ela
 * PARECE. Este olha a forma.
 *
 * Mede com offsetWidth/offsetHeight e não com getBoundingClientRect: a
 * caixa envolvente de um elemento girado é maior que ele, e o leque da
 * galeria gira 5 graus.
 */
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

const RAIZ = path.resolve(__dirname, "..");
const SITE = path.join(RAIZ, "site");

/* Toda página que mostra tela de celular. */
const PAGINAS = ["index.html", "apresentacao.html", "maquete/index.html",
                 "maquete/referencia.html"];
const TOLERANCIA = 0.02;   // 2%: arredondamento de layout, não distorção

let ok = 0, falhas = [];
const c = (cond, msg) => cond ? ok++ : falhas.push(msg);

(async () => {
  const b = await chromium.launch();
  let vistas = 0;

  for (const pag of PAGINAS) {
    const arq = path.join(SITE, pag);
    if (!fs.existsSync(arq)) continue;
    /* duas larguras: o bug só aparece quando o CSS encolhe a imagem, e
       encolhe de forma diferente no telefone e no computador */
    for (const largura of [1280, 420]) {
      const p = await b.newPage({ viewport: { width: largura, height: 900 } });
      await p.goto("file://" + arq, { waitUntil: "load" });
      await p.waitForTimeout(500);
      /* rola até o fim: imagens com loading="lazy" só carregam à vista */
      await p.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += 700) {
          window.scrollTo(0, y);
          await new Promise(r => setTimeout(r, 60));
        }
        window.scrollTo(0, 0);
      });
      await p.waitForTimeout(400);

      const imgs = await p.evaluate(() =>
        [...document.querySelectorAll("img")]
          .filter(i => i.naturalWidth > 0 && i.offsetHeight > 0)
          .map(i => ({
            src: (i.getAttribute("src") || "").split("/").slice(-1)[0],
            mostrada: i.offsetWidth / i.offsetHeight,
            real: i.naturalWidth / i.naturalHeight,
            px: i.offsetWidth + "x" + i.offsetHeight,
            fit: getComputedStyle(i).objectFit })));

      imgs.forEach(i => {
        vistas++;
        /* object-fit: cover corta de propósito; aí a proporção pode mudar */
        if (i.fit === "cover" || i.fit === "contain") { ok++; return; }
        const erro = Math.abs(i.mostrada - i.real) / i.real;
        c(erro <= TOLERANCIA,
          `[1] ${pag} @${largura}px: "${i.src}" aparece ${i.px} ` +
          `(proporção ${i.mostrada.toFixed(3)}), e o arquivo é ` +
          `${i.real.toFixed(3)} — ${(erro * 100).toFixed(0)}% esticada`);
      });
      await p.close();
    }
  }

  /* [2] e as telas no disco são todas do mesmo tamanho: uma fora da medida
     desalinha a fileira inteira da galeria */
  const dir = path.join(SITE, "maquete", "telas");
  const telas = fs.readdirSync(dir).filter(f => f.endsWith(".png"));
  const medidas = telas.map(f => {
    const d = fs.readFileSync(path.join(dir, f)).subarray(16, 24);
    return [f, d.readUInt32BE(0), d.readUInt32BE(4)];
  });
  const [, w0, h0] = medidas[0];
  medidas.forEach(([f, w, h]) => c(w === w0 && h === h0,
    `[2] ${f} é ${w}x${h} e as outras são ${w0}x${h0}`));
  c(telas.length >= 28, `[2] só ${telas.length} telas na maquete`);
  c(Math.abs(w0 / h0 - 390 / 844) < 0.01,
    `[2] as telas são ${w0}x${h0}, que não é a proporção de um telefone`);

  await b.close();
  console.log(falhas.length
    ? falhas.join("\n") + `\n\n${ok} passaram, ${falhas.length} FALHARAM`
    : `${ok}/${ok} checagens passaram (${vistas} imagens medidas)`);
  process.exit(falhas.length ? 1 : 0);
})();
