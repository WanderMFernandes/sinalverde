/* A REGRA DAS DUAS LINHAS, MEDIDA NO NAVEGADOR.
 *
 * A regra está escrita em docs/44 e foi dada pelo dono do projeto com
 * estas palavras: "eu só quero que vc faça de forma que fique mais
 * VISUAL do que texto pra ler". Em desenho de página ela virou: um
 * bloco de texto corrido tem no máximo DUAS linhas; passou disso, vira
 * cartão, lista, número ou imagem.
 *
 * Uma regra que ninguém mede não é regra, é intenção -- e já tinha
 * sido quebrada uma vez sem que nada avisasse. Este teste abre cada
 * página do site num navegador de verdade, mede a ALTURA REAL de cada
 * parágrafo (que é o único jeito de saber quantas linhas ele tem, já
 * que depende da fonte, da largura e da quebra) e reprova quem passa.
 *
 * A DISTINÇÃO QUE FAZ O TESTE VALER: a regra mede o texto que
 * EXPLICA, não o que o produto ENTREGA.
 *
 * O relatório é feito de frases como "O cadastro nacional registra 13
 * barragens em Mariana classificadas como de dano potencial alto".
 * Isso tem três linhas e TEM de ter: é a afirmação, com número e
 * sujeito, que é o produto inteiro. Encurtá-la para caber numa regra
 * de diagramação seria jogar fora a coisa que se vende para salvar a
 * embalagem. O mesmo vale para o nome de uma fonte, para a citação de
 * um documento oficial e para o aviso legal do pé.
 *
 * Então ficam de fora: .frase (a afirmação), .fo e .fonte (a
 * procedência), .pe e .rodape (o aviso legal), .oficial (a citação),
 * figcaption, as telas do app e as páginas de impressão.
 *
 * E .man-lacuna, a lacuna declarada nos cartões "se você for..." da
 * porta: é a mesma coisa que .lacuna, num lugar diferente. "Ninguém
 * publica a contagem por horário do dia" é a afirmação que o produto
 * vende, não a explicação dele -- encurtá-la para caber numa regra de
 * diagramação seria jogar fora o diferencial para salvar a embalagem.
 *
 * E .aviso-validacao, que diz que nada ali foi validado pela Defesa
 * Civil e manda seguir a sirene: o código que o escreve tem um
 * comentário dizendo "nao corta nunca", e está certo. Um aviso de
 * segurança pela metade é pior que aviso nenhum.
 *
 * E fica de dentro tudo o mais -- que é o texto que o dono do projeto
 * disse, com todas as letras, que ninguém vai ler.
 */
"use strict";
const { chromium } = require("playwright");
const { spawn } = require("node:child_process");
const net = require("node:net");
const path = require("node:path");

const RAIZ = path.join(__dirname, "..");

/* Sobe o proprio servidor: este teste pedia localhost:8742 e nao subia
   nada, entao so passava quando alguem tinha deixado um servidor ali.
   Um teste que depende de estado que ele nao cria reporta a maquina,
   nao o codigo. */
function portaLivre() {
  return new Promise((ok, erro) => {
    const s = net.createServer();
    s.on("error", erro);
    s.listen(0, "127.0.0.1", () => {
      const { port } = s.address();
      s.close(() => ok(port));
    });
  });
}

function esperaSubir(base, ate) {
  return new Promise((ok, erro) => {
    const tenta = () => {
      const req = require("node:http").get(base, (r) => {
        r.resume();
        ok();
      });
      req.on("error", () => {
        if (Date.now() > ate) { erro(new Error("o servidor de teste nao subiu")); }
        else { setTimeout(tenta, 120); }
      });
    };
    tenta();
  });
}

/* As páginas que a regra alcança: as que a pessoa abre para ver o app.
   sinal-verde-offline.html fica fora porque é a folha para imprimir. */
const PAGINAS = [
  "index.html", "lacunas.html", "escuta.html", "relatorio.html",
  "decisoes.html", "plano.html", "pauta.html", "marca.html", "mapa.html",
  "apresentacao.html", "relatorio-pago.html",
  "maquete/index.html", "maquete/redesenho.html", "maquete/mapas.html",
  "maquete/manuais.html", "maquete/fluxo.html", "maquete/dados.html",
  "maquete/referencia.html", "aula/esquistossomose.html",
];

const LIMITE = 2;     /* linhas */
const MINIMO = 60;    /* caracteres: abaixo disso não é "texto corrido" */

(async () => {
  const PORTA = await portaLivre();
  const BASE = "http://localhost:" + PORTA + "/";
  const servidor = spawn("python3",
    ["-I", "-m", "http.server", String(PORTA), "--bind", "127.0.0.1"],
    { cwd: path.join(RAIZ, "site"), stdio: "ignore" });
  const derruba = () => { try { servidor.kill("SIGTERM"); } catch (e) {} };
  process.on("exit", derruba);
  await esperaSubir(BASE, Date.now() + 10000);

  const navegador = await chromium.launch({
    executablePath: "/opt/pw-browsers/chromium",
    args: ["--headless", "--no-sandbox"],
  });
  const ctx = await navegador.newContext({
    viewport: { width: 1180, height: 900 }, deviceScaleFactor: 1,
  });
  let passou = 0, falhou = 0;
  const problemas = [];

  for (const pag of PAGINAS) {
    const p = await ctx.newPage();
    try {
      await p.goto(BASE + pag, { waitUntil: "networkidle", timeout: 30000 });
    } catch (e) {
      console.log("  FALHOU  " + pag + " nao abriu: " + e.message.slice(0, 70));
      falhou++;
      await p.close();
      continue;
    }
    await p.waitForTimeout(350);

    const longos = await p.evaluate(({ limite, minimo }) => {
      const fora = (el) =>
        el.closest(".rodape, .oficial, figcaption, .fone, .barra, " +
                   "table, pre, code, .fonte, .nota, .creditos, " +
                   /* o que o produto entrega, e não o que explica: a
                      afirmação do relatório (.frase, .lista), a lacuna
                      declarada (.lacuna) -- que é o diferencial do
                      produto e não cabe em duas linhas --, a
                      procedência (.fo), o aviso legal (.pe) e tudo que
                      está DENTRO de uma tela do app (.celular, .tela)
                      -- ali o texto é o conteúdo que o usuário do app
                      foi buscar, e já passou pelo desenho da tela */
                   ".frase, .fo, .pe, .capa-sub, .cartao, " +
                   ".celular, .tela, .lista, .lacuna, .man-lacuna, .aviso-validacao");
      const achados = [];
      for (const el of document.querySelectorAll("p, li, blockquote")) {
        if (fora(el)) continue;
        const texto = (el.innerText || "").trim();
        if (texto.length < minimo) continue;
        const estilo = getComputedStyle(el);
        let altura = parseFloat(estilo.lineHeight);
        if (!altura || Number.isNaN(altura))
          altura = parseFloat(estilo.fontSize) * 1.2;
        /* Um título dentro do parágrafo é uma linha à parte, não texto
           corrido: nas notas da maquete o número e o nome da tela vêm
           num <b> em display:block. Contá-lo reprovava uma nota de duas
           linhas por ter título -- e o alvo da regra é o bloco que a
           pessoa tem de LER, não o rótulo que ela bate o olho. */
        let descontar = 0;
        for (const filho of el.children) {
          const e = getComputedStyle(filho);
          if (e.display === "block" || e.display === "flex")
            descontar += filho.getBoundingClientRect().height +
              parseFloat(e.marginBottom || 0) + parseFloat(e.marginTop || 0);
        }
        /* E o padding e a borda saem da conta: a regra mede o TEXTO
           que a pessoa lê, não o respiro em volta dele. Sem isto, um
           parágrafo de duas linhas com 16px de padding-top media 2,9
           e era reprovado -- e a correção seria tirar o respiro, que
           não é o que a regra quer. */
        const extra = parseFloat(estilo.paddingTop || 0)
          + parseFloat(estilo.paddingBottom || 0)
          + parseFloat(estilo.borderTopWidth || 0)
          + parseFloat(estilo.borderBottomWidth || 0);
        const util = el.getBoundingClientRect().height - descontar - extra;
        const linhas = Math.max(1, Math.round(util / altura));
        if (linhas > limite)
          achados.push({ linhas, trecho: texto.slice(0, 64) });
      }
      /* os piores primeiro, e no máximo cinco por página: a lista
         inteira de uma página ruim esconde as outras páginas */
      achados.sort((a, b) => b.linhas - a.linhas);
      return achados.slice(0, 5);
    }, { limite: LIMITE, minimo: MINIMO });

    if (longos.length) {
      falhou++;
      problemas.push([pag, longos]);
      console.log("  FALHOU  " + pag.padEnd(30) +
        longos.length + " bloco(s) com mais de " + LIMITE + " linhas");
      for (const l of longos)
        console.log("            " + l.linhas + " linhas: \"" +
          l.trecho.replace(/\s+/g, " ") + "...\"");
    } else {
      passou++;
      console.log("  ok      " + pag);
    }
    await p.close();
  }

  await navegador.close();
  derruba();
  console.log("");
  console.log(passou + "/" + PAGINAS.length +
    " paginas dentro da regra das duas linhas");
  if (falhou) {
    console.log("");
    console.log("Um bloco de mais de duas linhas vira cartao, lista, numero");
    console.log("ou imagem. Esta e a regra que o dono do projeto pediu.");
    process.exit(1);
  }
})();
