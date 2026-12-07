"use strict";
/* Componente compartilhado: o balanço de cobertura dos 43 riscos.
   Usado pelo mapa (site/mapa.html) e pela ficha (site/index.html).
   Depende de dados/taxonomia.js, que define SV.camadas.cobertura. */
(function(){
var SV = window.SV || (window.SV = {});

/* ======================================================================
   O balanco de cobertura
   ----------------------------------------------------------------------
   A taxonomia tem 43 riscos em 5 categorias; o mapa desenha 4. Enquanto
   esses dois fatos moram em arquivos diferentes, a tela mente por omissao:
   mostra barragem e deslizamento e deixa o resto parecer inexistente,
   quando ele existe, tem fonte conhecida e so nao foi baixado.

   Entao a ausencia vira conteudo. Cada risco que nao esta no mapa aparece
   com UMA FRASE dizendo por que -- nao com silencio. E o mesmo principio da
   tela da Agua Fria: a lacuna e o produto.

   Tudo aqui vem de dados/mapa/cobertura-riscos.json, gerado por
   dados/cobertura.py. Nada e escrito a mao nesta funcao.
   ====================================================================== */
var CHIP = {
  desenhado:           "ok",
  desenhavel_sem_dado: "falta",
  so_relato:           "relato",
  so_ficha_por_grao:   "grao",
  nunca_publico:       "nunca",
  lacuna:              "lacuna",
  nao_se_aplica:       "na",
  fora_por_decisao:    "nunca"
};

function blocoCobertura(cb){
  if(!cb) return "";
  var r = cb.resumo;
  var h = '<div class="cobertura">';
  h += "<h3>As cinco categorias</h3>";
  h += "<p>A nossa taxonomia cataloga <b>" + r.total + " riscos</b> em cinco " +
       "categorias. O mapa desenha <b>" + r.desenhado + "</b>. " +
       "Os outros não sumiram: cada um aparece abaixo com o motivo.</p>";

  Object.keys(cb.categorias).forEach(function(c){
    var v = cb.categorias[c];
    var meus = cb.riscos.filter(function(x){ return x.categoria === c; });
    h += '<div class="cat" data-cat="' + c + '">';
    h += '<button class="cabeca" type="button">' +
           '<span class="nome">' + c + "</span>" +
           '<span class="prop' + (v.no_mapa ? " tem" : "") + '">' +
             v.no_mapa + "/" + v.total + " no mapa</span>" +
         "</button>";
    h += '<div class="corpo">';
    meus.forEach(function(x){
      h += '<div class="risco">' +
             '<span class="chip ' + CHIP[x.situacao] + '">' +
               cb.situacoes[x.situacao] + "</span>" +
             "<b>" + x.rotulo + "</b>" +
             (x.porque_nao_no_mapa
               ? '<span class="pq">' + x.porque_nao_no_mapa + "</span>" : "") +
           "</div>";
    });
    h += "</div></div>";
  });
  h += "</div>";
  return h;
}

/* Abre e fecha cada categoria. Ligado DEPOIS de escrever o painel, porque o
   painel e reescrito inteiro a cada vista e a cada clique. */
function ligaCobertura(raiz){
  var cats = raiz.querySelectorAll(".cobertura .cat");
  for(var i = 0; i < cats.length; i++){
    (function(c){
      c.querySelector(".cabeca").addEventListener("click", function(){
        c.classList.toggle("aberta");
      });
    })(cats[i]);
  }
}


SV.blocoCobertura = blocoCobertura;
SV.ligaCobertura  = ligaCobertura;
})();
