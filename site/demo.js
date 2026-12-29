/* O rodízio do demo: a tela do app anda, em vez de ser uma foto.
 *
 * A jornada vive AQUI e não no HTML de cada página porque é conteúdo,
 * não marcação: a ordem dos seis passos é a ordem real de uso do
 * produto, e as duas páginas que mostram o demo têm de contar a mesma
 * história. Mudar a ordem é mudar o que o site promete.
 *
 * A legenda diz o que a pessoa ACABOU DE FAZER, não o que o app
 * "oferece". É a diferença entre demonstrar e descrever.
 *
 * A página que quiser o demo põe:
 *     <div class="demo" id="demo" data-raiz="maquete/telas-novas/">
 *       <img id="demo-tela" src="...n6-busca.png" alt="...">
 *       <div class="demo-pe">
 *         <p class="demo-diz" id="demo-diz">Você digita para onde vai.</p>
 *         <div class="demo-barra" id="demo-barra"></div>
 *       </div>
 *     </div>
 * O src e a frase do primeiro passo ficam no HTML de propósito: sem
 * JS, a página mostra o passo 1 e não um buraco.
 */
(function () {
  "use strict";

  var PASSOS = [
    ["n6-busca",          "Você digita para onde vai."],
    ["n50-sua-viagem",    "O app monta a viagem — e já responde quatro coisas."],
    ["n2-ouro-preto",     "O cartão do lugar: cada risco com a sua resposta."],
    ["n15-a-mala",        "O que levar, com o porquê de cada item."],
    ["n25-as-barragens",  "O mapa: onde é a cidade, onde são as barragens."],
    ["n22-onde-tem-soro", "E onde tem socorro, se precisar."]
  ];
  var TEMPO = 2600;

  var caixa = document.getElementById("demo");
  var tela = document.getElementById("demo-tela");
  var diz = document.getElementById("demo-diz");
  var barra = document.getElementById("demo-barra");
  if (!caixa || !tela || !diz || !barra) return;

  /* A raiz vem do HTML: a porta está na raiz do site e a apresentação
     também, mas uma página dentro de maquete/ precisaria de "../". */
  var RAIZ = caixa.getAttribute("data-raiz") || "maquete/telas-novas/";

  var quieto = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var i = 0, relogio = null, carregou = false;

  PASSOS.forEach(function (p, n) {
    var b = document.createElement("button");
    b.type = "button";
    b.setAttribute("aria-label", "Passo " + (n + 1) + ": " + p[1]);
    b.appendChild(document.createElement("i"));
    b.addEventListener("click", function () { para(); vai(n); });
    barra.appendChild(b);
  });
  var tracos = [].slice.call(barra.children);

  function pinta() {
    tracos.forEach(function (b, n) {
      b.classList.toggle("foi", n < i || quieto);
      b.classList.remove("agora");
    });
    if (!quieto) {
      /* Reinicia a animação do traço: sem ler offsetWidth o navegador
         reusa a que já terminou e a barrinha não enche de novo. */
      var b = tracos[i];
      void b.offsetWidth;
      b.classList.add("agora");
    }
  }

  function vai(n) {
    i = (n + PASSOS.length) % PASSOS.length;
    diz.style.opacity = "0";
    tela.src = RAIZ + PASSOS[i][0] + ".png";
    diz.textContent = PASSOS[i][1];
    requestAnimationFrame(function () { diz.style.opacity = "1"; });
    pinta();
  }

  function para() {
    caixa.classList.add("parado");
    if (relogio) { clearInterval(relogio); relogio = null; }
  }

  /* Seis PNGs de ~180 KB, baixados de uma vez na primeira troca:
     baixá-los no load atrasaria a primeira pintura, e baixá-los na
     hora faria a tela piscar em branco. */
  function guarda() {
    if (carregou) return;
    carregou = true;
    PASSOS.forEach(function (p) { new Image().src = RAIZ + p[0] + ".png"; });
  }

  if (quieto) {
    diz.textContent = PASSOS[0][1] + " As seis telas estão na galeria.";
    pinta();
    return;
  }

  /* Só anda enquanto está na tela: um rodízio que roda atrás da
     rolagem gasta bateria e ninguém vê. */
  function anda() {
    if (relogio || caixa.classList.contains("parado")) return;
    guarda();
    relogio = setInterval(function () { vai(i + 1); }, TEMPO);
    pinta();
  }
  function cessa() { if (relogio) { clearInterval(relogio); relogio = null; } }

  if (window.IntersectionObserver) {
    new IntersectionObserver(function (es) {
      if (es[0] && es[0].isIntersecting) { anda(); } else { cessa(); }
    }, { threshold: .35 }).observe(caixa);
  } else {
    anda();
  }
})();
