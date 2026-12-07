/* O tempo de hoje, e o aviso oficial se houver.
 *
 * POR QUE ESTE ARQUIVO E PEQUENO E DESCONFIADO
 *
 * Todo o resto do projeto fala de coisas que nao mudam de semana para
 * semana: onde esta a mancha, quantos metros sobe a ladeira, onde fica o
 * ponto de encontro. Este arquivo e o unico que fala de HOJE, e por isso e
 * o unico que pode mentir so por estar velho.
 *
 * A defesa e uma so, e esta em `fresca()`: o dado carrega a hora em que foi
 * capturado, e passada a validade este modulo nao desenha NADA. Nao desenha
 * cinza, nao desenha "dado antigo", nao desenha caixa vazia -- some, e a
 * normal climatica de dez anos, que nunca envelhece, fica sozinha na tela
 * como era antes de isto existir.
 *
 * Previsao capturada na construcao e nao ao vivo porque a API do INMET nao
 * manda cabecalho CORS: navegador nenhum consegue chama-la de outra origem.
 * A explicacao longa esta em dados/previsao.py.
 */
(function () {
  "use strict";

  function dados() {
    var c = (window.SV && SV.camadas) || {};
    return c.previsao || null;
  }

  /* Horas desde a captura. Devolve Infinity quando nao da para saber --
     "nao sei quando isto foi medido" tem de se comportar como "e velho",
     nunca como "e novo". */
  function idadeH() {
    var d = dados();
    if (!d || !d.obtido_em) return Infinity;
    var t = Date.parse(d.obtido_em);
    if (isNaN(t)) return Infinity;
    return (Date.now() - t) / 3600000;
  }

  function fresca() {
    var d = dados();
    if (!d) return false;
    return idadeH() <= (d.validade_h || 36);
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  /* O primeiro dia do arquivo e hoje. Os dois primeiros dias vem partidos em
     manha/tarde/noite e os outros tres chapados (ver previsao.py): aqui a
     tarde ganha, porque e o turno em que a pessoa esta na rua e e quando a
     chuva de Ouro Preto cai. */
  function hoje(municipio) {
    var d = dados();
    if (!d || !d.previsao || !d.previsao[municipio]) return null;
    var dias = d.previsao[municipio];
    var chaves = Object.keys(dias);
    if (!chaves.length) return null;
    var dia = dias[chaves[0]];
    return dia.tarde || dia.manha || dia.dia || dia.noite || null;
  }

  function avisos(municipio) {
    var d = dados();
    if (!d || !d.avisos) return [];
    return d.avisos.filter(function (a) {
      return (a.municipios || []).indexOf(municipio) >= 0;
    });
  }

  function quando(a) {
    /* "2026-12-08 00:00" -> "8/12". Sem Date: o texto do INMET nao tem fuso
       e deixar o navegador adivinhar um e como um aviso de amanha vira
       aviso de hoje em quem esta a oeste. */
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(a.inicio || "");
    if (!m) return "";
    return +m[3] + "/" + +m[2];
  }

  /* O HTML do bloco, ou "" -- e "" e resposta legitima, nao falha.
   *
   * A primeira versao desenhava os tres avisos abertos, um cartao cada. Em
   * 7/12/2026 isso deu 900 px de aviso ANTES do nome da cidade: a pagina
   * cuja razao de existir e a primeira impressao abria com tres blocos
   * amarelos iguais, porque o texto de instrucao do INMET e o mesmo em
   * todos ("nao se abrigue debaixo de arvores..."). Tres copias do mesmo
   * paragrafo nao avisam tres vezes mais: avisam menos, porque a pessoa
   * aprende a pular.
   *
   * Entao: o aviso de HOJE aparece com o risco em uma frase, a instrucao
   * fica atras de um <details> e os avisos futuros viram uma linha so.
   */
  function bloco(municipio) {
    if (!fresca()) return "";
    var t = hoje(municipio), av = avisos(municipio);
    if (!t && !av.length) return "";
    var d = dados(), h = '<div class="previsao">';

    var agora = av.filter(function (a) { return a.quando === "hoje"; });
    var depois = av.filter(function (a) { return a.quando !== "hoje"; });

    agora.forEach(function (a) {
      var cor = /^#[0-9a-fA-F]{6}$/.test(a.cor || "") ? a.cor : "#FFB300";
      h += '<div class="aviso-inmet" style="border-left-color:' + cor + '">' +
        '<p class="aviso-topo"><b>' + esc(a.descricao) + "</b> · " +
        esc(a.severidade) + ' <span class="aviso-dia">hoje</span></p>' +
        (a.riscos ? "<p>" + esc(a.riscos) + "</p>" : "") +
        (a.instrucoes ? "<details><summary>o que fazer</summary><p>" +
                        esc(a.instrucoes) + "</p></details>" : "") +
        '<p class="fonte">Aviso do INMET. Em emergência, a sirene e a ' +
        "Defesa Civil mandam mais que esta tela.</p></div>";
    });

    if (depois.length) {
      h += '<p class="aviso-depois">Ainda previsto: ' +
        depois.map(function (a) {
          return "<b>" + esc(a.descricao) + "</b> " + quando(a);
        }).join(" · ") + "</p>";
    }

    if (t) {
      h += '<p class="hoje">Hoje em ' + esc(municipio) + ": <b>" +
        esc(t.resumo || "—") + "</b>" +
        (t.temp_min != null && t.temp_max != null
          ? ", de " + esc(t.temp_min) + "° a " + esc(t.temp_max) + "°" : "") +
        "</p>";
    }

    /* A hora da captura fica SEMPRE visivel, e nao atras de um clique: um
       numero sobre hoje sem a hora em que foi medido e a parte do projeto
       que mais facilmente vira mentira. */
    var cap = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(d.obtido_em || "");
    if (cap) h += '<p class="fonte">Previsão do INMET, obtida em ' +
      (+cap[3]) + "/" + (+cap[2]) + " às " + cap[4] + "h" + cap[5] +
      " (UTC). Não é leitura ao vivo.</p>";
    return h + "</div>";
  }

  function pinta(municipio) {
    var caixa = document.getElementById("previsao-hoje");
    if (!caixa) return;
    caixa.innerHTML = municipio ? bloco(municipio) : "";
    caixa.hidden = !caixa.innerHTML;
  }

  window.SV = window.SV || {};
  /* `esc` sai junto de proposito. O mapa nunca precisou escapar nada
     porque todo o texto dele e nosso -- escrito a mao ou gerado dos nossos
     proprios arquivos. O texto do INMET e o PRIMEIRO de fora, e vai parar
     num innerHTML. Expor o escapador aqui e melhor que o mapa inventar o
     dele: dois escapadores e um a mais do que precisa estar certo. */
  SV.previsao = { fresca: fresca, idadeH: idadeH, hoje: hoje,
                  avisos: avisos, bloco: bloco, pinta: pinta, esc: esc };

  /* O gancho que lugares.js chama a cada troca de lugar. Um distrito usa a
     previsao do MUNICIPIO dele: o INMET publica por municipio, e fingir
     resolucao de distrito seria inventar. */
  SV.aoTrocarLugar = function (f) {
    pinta(f ? (f.municipio || f.nome) : null);
  };
})();
