/* AMPLIAR: toda tela do site abre em tamanho grande ao ser tocada.
 *
 * As telas aparecem pequenas em toda parte -- 152px na faixa da porta de
 * entrada, 216px na galeria -- e quem quer LER o que está nelas não
 * consegue. O produto inteiro está escrito dentro dessas imagens: o
 * número, a fonte, o que fazer. Mostrá-las pequenas e sem ampliar é
 * esconder o produto.
 *
 * COMO FUNCIONA, e por que assim:
 *
 *  - uma <img> entra sozinha, sem ninguém marcar nada: o script procura
 *    as telas pelo caminho (maquete/telas/) e também aceita qualquer
 *    imagem com data-ampliar. Uma tela nova passa a ampliar sem que
 *    alguém lembre de ligá-la;
 *  - a legenda vem do alt, que já existe e já descreve a tela. Não há
 *    texto novo para manter em dois lugares;
 *  - setas, Home/End e Esc; arrastar o dedo para o lado no telefone;
 *  - o foco volta para a imagem de onde se saiu, e o fundo não rola
 *    enquanto está aberto;
 *  - nada de biblioteca e nada de fetch: as páginas abrem por file://,
 *    de pendrive, e lá fetch() é bloqueado.
 */
(function () {
"use strict";

/* "maquete/telas/01.png" na porta de entrada, "telas/01.png" dentro da
   galeria: o caminho muda com a pasta de onde a página é servida.
   "telas-novas/" é a pasta do redesenho; sem ela, seis das sete telas
   daquela página não abriam. */
var TELAS = /(^|\/)telas(-novas)?\/[^/]+\.(png|jpg|jpeg|webp)(\?.*)?$/i;
var alvo = null, atual = -1, lista = [], caixa = null, voltarPara = null;

function ampliaveis() {
  return [].slice.call(document.images).filter(function (i) {
    /* não a imagem da própria caixa: depois da primeira abertura ela
       também carrega o caminho de uma tela, e entrava na conta ("de 10"
       numa página de 9) e na navegação */
    if (i.closest(".sv-amp")) return false;
    return i.hasAttribute("data-ampliar") ||
      (TELAS.test(i.getAttribute("src") || "") &&
       !i.hasAttribute("data-sem-ampliar"));
  });
}

function monta() {
  caixa = document.createElement("div");
  caixa.className = "sv-amp";
  caixa.setAttribute("role", "dialog");
  caixa.setAttribute("aria-modal", "true");
  caixa.setAttribute("aria-label", "Tela ampliada");
  caixa.innerHTML =
    '<button class="sv-amp-x" aria-label="Fechar">&times;</button>' +
    '<button class="sv-amp-a sv-amp-ant" aria-label="Anterior">&#8249;</button>' +
    '<button class="sv-amp-a sv-amp-prox" aria-label="Pr&oacute;xima">&#8250;</button>' +
    '<figure><img alt=""><figcaption>' +
    '<span class="sv-amp-leg"></span>' +
    '<span class="sv-amp-cont"></span></figcaption></figure>';
  document.body.appendChild(caixa);

  caixa.addEventListener("click", function (e) {
    /* clicar no fundo fecha; clicar na imagem, não */
    if (e.target === caixa || e.target.tagName === "FIGURE") fecha();
  });
  caixa.querySelector(".sv-amp-x").addEventListener("click", fecha);
  caixa.querySelector(".sv-amp-ant").addEventListener("click", function (e) {
    e.stopPropagation(); vai(-1); });
  caixa.querySelector(".sv-amp-prox").addEventListener("click", function (e) {
    e.stopPropagation(); vai(1); });

  /* arrastar o dedo para o lado, no telefone */
  var x0 = null;
  caixa.addEventListener("touchstart", function (e) {
    x0 = e.changedTouches[0].clientX; }, { passive: true });
  caixa.addEventListener("touchend", function (e) {
    if (x0 === null) return;
    var d = e.changedTouches[0].clientX - x0;
    if (Math.abs(d) > 45) vai(d < 0 ? 1 : -1);
    x0 = null;
  }, { passive: true });
}

function abre(img) {
  if (!caixa) monta();
  /* Sem tirar as repetidas, a galeria dizia "1 de 33" e tem 30 telas: as
     três do leque do topo também estão na fileira abaixo, e quem fosse
     passando veria a mesma tela duas vezes.
     Fica a PRIMEIRA de cada. Se a tocada não for a primeira, abre na
     gêmea dela, que é a mesma imagem -- guardar as duas para que a tocada
     sobrevivesse só devolvia a duplicata ("6 de 31" numa maquete de 30). */
  var vistos = {}, chave = img.currentSrc || img.src;
  lista = ampliaveis().filter(function (i) {
    var k = i.currentSrc || i.src;
    if (vistos[k]) return false;
    vistos[k] = 1;
    return true;
  });
  atual = lista.indexOf(img);
  if (atual < 0) atual = lista.findIndex(function (i) {
    return (i.currentSrc || i.src) === chave; });
  if (atual < 0) { lista = [img]; atual = 0; }
  voltarPara = img;
  mostra();
  document.documentElement.style.overflow = "hidden";
  caixa.classList.add("on");
  caixa.querySelector(".sv-amp-x").focus();
  document.addEventListener("keydown", tecla);
}

function mostra() {
  var img = lista[atual];
  var g = caixa.querySelector("img");
  g.src = img.currentSrc || img.src;
  g.alt = img.alt || "";
  caixa.querySelector(".sv-amp-leg").textContent = img.alt || "";
  caixa.querySelector(".sv-amp-cont").textContent =
    lista.length > 1 ? atual + 1 + " de " + lista.length : "";
  var so = lista.length < 2;
  caixa.querySelector(".sv-amp-ant").hidden = so;
  caixa.querySelector(".sv-amp-prox").hidden = so;
}

function vai(d) {
  if (lista.length < 2) return;
  atual = (atual + d + lista.length) % lista.length;
  mostra();
}

function fecha() {
  caixa.classList.remove("on");
  document.documentElement.style.overflow = "";
  document.removeEventListener("keydown", tecla);
  if (voltarPara && voltarPara.focus) voltarPara.focus();
}

function tecla(e) {
  if (e.key === "Escape") fecha();
  else if (e.key === "ArrowRight") vai(1);
  else if (e.key === "ArrowLeft") vai(-1);
  else if (e.key === "Home") { atual = 0; mostra(); }
  else if (e.key === "End") { atual = lista.length - 1; mostra(); }
  else if (e.key === "Tab") {
    /* o foco não escapa da caixa enquanto ela está aberta */
    var f = [].slice.call(caixa.querySelectorAll("button:not([hidden])"));
    var i = f.indexOf(document.activeElement);
    e.preventDefault();
    f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
  }
}

function liga() {
  ampliaveis().forEach(function (img) {
    if (img.dataset.svAmp) return;
    img.dataset.svAmp = "1";
    /* uma tela dentro de um link continua sendo link: o link ganha; o
       ampliador não sequestra a navegação de quem clicou para ir a algum
       lugar. */
    if (img.closest("a")) return;
    img.style.cursor = "zoom-in";
    if (!img.hasAttribute("tabindex")) img.tabIndex = 0;
    if (!img.getAttribute("role")) img.setAttribute("role", "button");
    img.addEventListener("click", function () { abre(img); });
    img.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); abre(img); }
    });
  });
}

if (document.readyState === "loading")
  document.addEventListener("DOMContentLoaded", liga);
else liga();
/* telas que chegam depois (a galeria monta a fileira por JS) */
if (window.MutationObserver)
  new MutationObserver(liga).observe(document.documentElement,
    { childList: true, subtree: true });
})();
