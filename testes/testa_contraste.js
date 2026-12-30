/* O CONTRASTE DE TODO TEXTO VISÍVEL, NAS DEZENOVE PÁGINAS.
 * ---------------------------------------------------------------------
 * Nasceu da troca de paleta de 28/12/2026. O verde saiu do app a pedido
 * do dono do projeto, e 456 cores mudaram de uma vez num conversor. O
 * conversor preservava a luminosidade de propósito -- justamente para
 * não estragar contraste -- e mesmo assim deixou passar seis pares
 * ruins, porque uma cor que era FUNDO DE BARRA virou uma que é COR DE
 * TEXTO, e a cor de texto é, por definição, mais clara.
 *
 * Nenhum deles aparecia num teste. Foram achados a olho, numa foto, o
 * que é exatamente o jeito de não achar o sétimo.
 *
 * O QUE ELE MEDE
 * Para cada elemento com texto próprio: a cor computada da letra contra
 * o primeiro ancestral que tem fundo de verdade. É a conta que a WCAG
 * manda fazer, com os limites dela:
 *      4,5:1  texto normal
 *      3,0:1  texto grande (>= 24px, ou >= 18.66px em negrito)
 *
 * O QUE ELE NÃO MEDE, e por quê
 *  - texto sobre imagem ou gradiente: o fundo não é uma cor só, e a
 *    conta não se aplica. Fica anotado, não reprovado.
 *  - texto transparente ou de tamanho zero: não é lido por ninguém.
 *  - o que está dentro de .tela e .celular: são FOTOS da maquete
 *    renderizadas em HTML, medidas pelo molde que as desenha.
 *
 * Rodar:  node testes/testa_contraste.js
 */
"use strict";
const path = require("path");
const { chromium } = require("/opt/node-tools/node_modules/playwright-core");

const RAIZ = "file://" + path.join(__dirname, "..", "site") + "/";
const PAGINAS = [
  "index.html", "ficha.html", "mapa.html", "lacunas.html", "escuta.html",
  "decisoes.html", "plano.html", "marca.html", "pauta.html", "apresentacao.html",
  "relatorio.html", "relatorio-pago.html", "aula/esquistossomose.html",
  "maquete/index.html", "maquete/fluxo.html", "maquete/dados.html",
  "maquete/mapas.html", "maquete/manuais.html", "maquete/referencia.html",
  "maquete/redesenho.html",
];

let ok = 0, mal = 0, semFundo = 0;
const falhas = [];

const lum = (c) => {
  const a = c.map((v) => {
    v /= 255;
    return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2];
};
const razao = (x, y) => {
  let a = lum(x), b = lum(y);
  if (a < b) [a, b] = [b, a];
  return (a + 0.05) / (b + 0.05);
};

(async () => {
  const navegador = await chromium.launch({
    executablePath: "/opt/pw-browsers/chromium",
    args: ["--headless", "--no-sandbox"],
  });
  const ctx = await navegador.newContext({ viewport: { width: 1180, height: 900 } });

  for (const pag of PAGINAS) {
    const pg = await ctx.newPage();
    try {
      await pg.goto(RAIZ + pag, { waitUntil: "load", timeout: 30000 });
    } catch (e) {
      falhas.push(`${pag}: não abriu (${e.message.slice(0, 60)})`);
      mal++; await pg.close(); continue;
    }
    await pg.waitForTimeout(1200);

    const casos = await pg.evaluate(() => {
      const rgb = (s) => {
        const m = String(s).match(/rgba?\(([\d.]+),\s*([\d.]+),\s*([\d.]+)(?:,\s*([\d.]+))?/);
        return m ? { c: [ +m[1], +m[2], +m[3] ], a: m[4] === undefined ? 1 : +m[4] } : null;
      };
      /* o primeiro ancestral com fundo opaco de verdade. Devolve
         null quando encontra imagem ou gradiente pelo caminho: aí a
         conta de dois números não vale. */
      const fundoReal = (el) => {
        let e = el;
        while (e && e !== document.documentElement) {
          const s = getComputedStyle(e);
          if (s.backgroundImage && s.backgroundImage !== "none") return null;
          const f = rgb(s.backgroundColor);
          if (f && f.a >= 0.95) return f.c;
          if (f && f.a > 0.05) return null;        // translúcido: não dá
          e = e.parentElement;
        }
        const b = rgb(getComputedStyle(document.body).backgroundColor);
        return b && b.a >= 0.95 ? b.c : [255, 255, 255];
      };
      const fora = (el) => el.closest(".tela, .celular, svg, .fo, .pe");
      const saida = [];
      document.querySelectorAll("body *").forEach((el) => {
        if (fora(el)) return;
        // só o texto PRÓPRIO do elemento, não o dos filhos
        const proprio = [...el.childNodes]
          .filter((n) => n.nodeType === 3).map((n) => n.textContent)
          .join("").trim();
        if (proprio.length < 2) return;
        const s = getComputedStyle(el);
        if (s.visibility === "hidden" || s.display === "none") return;
        if (parseFloat(s.opacity) < 0.3) return;
        const r = el.getBoundingClientRect();
        if (r.width < 4 || r.height < 4) return;
        const cor = rgb(s.color);
        if (!cor || cor.a < 0.5) return;
        const fundo = fundoReal(el);
        const px = parseFloat(s.fontSize);
        const peso = parseInt(s.fontWeight, 10) || 400;
        saida.push({
          texto: proprio.slice(0, 40), cor: cor.c, fundo,
          grande: px >= 24 || (px >= 18.66 && peso >= 700),
          px: Math.round(px), tag: el.tagName.toLowerCase(),
          classe: (el.className || "").toString().slice(0, 30),
        });
      });
      return saida;
    });

    let malAqui = 0;
    for (const c of casos) {
      if (!c.fundo) { semFundo++; continue; }
      const limite = c.grande ? 3 : 4.5;
      const v = razao(c.cor, c.fundo);
      if (v + 0.005 >= limite) { ok++; continue; }
      mal++; malAqui++;
      const hx = (a) => "#" + a.map((n) => Math.round(n).toString(16)
        .padStart(2, "0")).join("");
      falhas.push(`${pag}  ${v.toFixed(2)}:1 (precisa ${limite})  ` +
        `${hx(c.cor)} sobre ${hx(c.fundo)}  ${c.px}px  ` +
        `<${c.tag}${c.classe ? " ." + c.classe : ""}>  ` +
        `"${c.texto.replace(/\s+/g, " ")}"`);
    }
    console.log(`  ${malAqui ? "MAL " : "ok  "} ${pag.padEnd(30)} ` +
      `${casos.length} blocos de texto` + (malAqui ? `, ${malAqui} abaixo` : ""));
    await pg.close();
  }
  await navegador.close();

  console.log("");
  if (falhas.length) {
    /* Agrupado por par de cores: um par é uma regra de CSS, e consertar
       a regra apaga todas as suas ocorrências de uma vez. Uma lista
       corrida de centenas de linhas não se conserta, se ignora. */
    const grupos = new Map();
    for (const f of falhas) {
      const m = f.match(/(#[0-9a-f]{6}) sobre (#[0-9a-f]{6})/);
      const chave = m ? m[1] + " sobre " + m[2] : "sem par";
      if (!grupos.has(chave)) grupos.set(chave, { n: 0, exemplos: [], razao: "" });
      const g = grupos.get(chave);
      g.n++;
      if (!g.razao) {
        const r = f.match(/([\d.]+):1 \(precisa ([\d.]+)\)/);
        if (r) g.razao = r[1] + ":1, precisa " + r[2];
      }
      if (g.exemplos.length < 2) {
        const e = f.match(/<[^>]+>\s+"([^"]*)"/);
        const pg = f.split(/\s{2,}/)[0];
        if (e) g.exemplos.push(`${pg}: "${e[1]}"`);
      }
    }
    console.log("ABAIXO DO MÍNIMO, por par de cores:\n");
    [...grupos.entries()].sort((a, b) => b[1].n - a[1].n)
      .forEach(([par, g]) => {
        console.log(`   ${String(g.n).padStart(4)}x  ${par}  ${g.razao}`);
        g.exemplos.forEach((e) => console.log(`         ${e}`));
      });
  }
  if (semFundo) {
    console.log(`\n   (${semFundo} sobre imagem, gradiente ou fundo ` +
                `translúcido: a conta de dois números não se aplica)`);
  }
  console.log(`\n${ok} passaram, ${mal} FALHARAM`);
  process.exit(mal ? 1 : 0);
})();
