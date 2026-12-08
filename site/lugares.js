"use strict";
/* ---------------------------------------------------------------------------
   Sinal Verde · o seletor de lugar e a ficha de distrito.

   POR QUE ESTA FICHA É GERADA E A DE OURO PRETO NÃO
   -------------------------------------------------
   A ficha de Ouro Preto tem oito frases escritas por nós, uma a uma, com
   fonte para cada. Escrever outras oito para Mariana e mais oito para cada
   um dos 23 distritos, numa noite, seria produzir exatamente aquilo que
   este projeto existe para combater: informação de risco sobre um lugar,
   dita com confiança, sem ninguém ter verificado.

   Então a ficha de distrito não é prosa: é o cruzamento, calculado em
   dados/fichas.py e conferível linha por linha. Cada ausência é dita em voz
   alta -- "não temos o levantamento de deslizamento de Mariana" é uma frase
   honesta e útil; "Mariana não tem risco de deslizamento" seria mentira
   construída a partir de um arquivo que só cobre Ouro Preto.

   REGRA QUE NÃO SE QUEBRA AQUI
   ----------------------------
   Toda ficha que cite rota, sirene ou ponto de encontro sai com o aviso de
   não-validação junto. Não é rodapé: é parte da informação.
   --------------------------------------------------------------------------- */

(function () {

  /* Lido na hora de usar, nao guardado aqui em cima. No arquivo de
     pendrive este script e embutido no corpo da ficha, que entra no
     documento em "</main>" -- ANTES do bloco de dados, que entra junto com
     o script do mapa. Guardando `C` na entrada, ele era {} para sempre e o
     seletor saia vazio: 23 lugares no arquivo, nenhum botao na tela, e
     nenhum erro de console para dizer por que. */
  function dados() { return (window.SV && SV.camadas) || {}; }

  /* ------------------------------------------------------------- utilidades */

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function num(n) { return String(n).replace(".", ","); }
  function plural(n, um, muitos) { return n + " " + (n === 1 ? um : muitos); }

  /* O identificador de um lugar na URL: sem acento, sem espaço. */
  function chaveDe(nome) {
    return nome.normalize("NFD").replace(/[̀-ͯ]/g, "")
      .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  }

  /* --------------------------------------------------------- o que desenhar */

  var AVISO =
    '<div class="demo"><p><b>Nada aqui foi validado pela Defesa Civil.</b> ' +
    "Rotas, sirenes e pontos de encontro são reprodução do que os planos de " +
    "emergência oficiais publicam. Em emergência real, siga a orientação da " +
    "Defesa Civil e a sirene. Em caso de risco, ligue 199.</p></div>";

  function cartao(classe, tag, titulo, corpo) {
    return '<article class="c' + (classe ? " " + classe : "") + '">' +
      (tag ? '<span class="tag">' + esc(tag) + "</span>" : "") +
      (titulo ? "<h3>" + titulo + "</h3>" : "") + corpo + "</article>";
  }

  /* No arquivo de pendrive nao existe mapa.html: as duas paginas sao
     secoes do mesmo documento, e o link tem de ser "#ir-<vista>", que e o
     formato que a navegacao interna daquele arquivo entende. A flag e
     posta por dados/arquivo_unico.py. */
  function verNoMapa(vista, texto) {
    /* O mapa nem sempre se chama mapa.html: no artefato publicado ele e a
       porta de entrada e se chama index.html, porque e esse o nome que o
       servico exige. Quem monta a pasta diz o nome em window.__MAPA__. */
    var arquivo = window.__MAPA__ || "mapa.html";
    var destino = window.__ARQUIVO_UNICO__ ? "#ir-" + vista
                                           : arquivo + "#" + vista;
    return '<a class="vermapa" href="' + destino + '">' + esc(texto) + "</a>";
  }

  /* Para qual atalho de câmera levar, por lugar. Só existem cinco quadros
     no mapa; os distritos sem quadro próprio caem no mais apertado que
     ainda os contém. Mandar Antônio Pereira para "regiao" -- que era o que
     acontecia -- é abrir um mapa de 60 km para quem pediu o lugar dele. */
  /* SO ENTRA AQUI QUEM TEM QUADRO PROPRIO, E CONFERIDO CONTRA O DADO.
     Em 8/12/2026 havia tres excecoes escritas a mao que erravam o lugar --
     medidas contra o ponto publicado em contornos.json, o mesmo que o mapa
     usa para nomear o distrito:

       passagem-de-mariana -> "centro"     3,6 km FORA do quadro
       santa-rita-durao    -> "antonio"    7,2 km FORA, e noutro municipio
       camargos            -> "mariana"    9,0 km FORA

     Os tres sao distritos de MARIANA, e nenhum cabe no quadro da sede de
     Mariana (5,5 km). Nenhum quadro estreito os contem: so "cidade" e
     "regiao" -- que e exatamente para onde a regra geral ja manda os
     outros 22 distritos. As excecoes eram excecoes ERRADAS a uma regra
     certa, entao sairam, e nada tomou o lugar delas.

     E a mesma falha de Catas Altas descrita abaixo: o link funciona, nao
     da erro de console, e pousa noutro lugar. Numa ficha que diz "ver ESTE
     lugar no mapa", ao lado de rota de fuga e ponto de encontro, pousar
     noutro lugar nao e imprecisao -- e apontar a saida errada. */
  var ATALHO = {
    "ouro-preto": "cidade", "mariana": "mariana",
    "antonio-pereira": "antonio",
    /* Catas Altas tem quadro proprio desde dez/2026. Antes mandava para
       "antonio", com o comentario "a sede dela fica ao norte de Antonio
       Pereira" -- verdade geografica que nao sobrevive a medicao: o quadro
       de Antonio Pereira tem 6,7 km e termina na latitude -20,265, e a
       sede de Catas Altas esta em -20,0748, 21 km ao norte. O link
       funcionava, nao dava erro, e mostrava outro municipio. */
    "catas-altas": "catasaltas", "morro-d-agua-quente": "catasaltas"
  };
  function atalhoDe(f) {
    return ATALHO[chaveDe(f.nome)] || (f.sede ? "cidade" : "regiao");
  }

  /* --- barragem ----------------------------------------------------------- */

  function blocoBarragem(f) {
    if (!f.barragens.length) {
      var d = f.km_ate_mancha;
      return cartao("", "barragem",
        "Nenhuma mancha de barragem alcança este lugar.",
        "<p>Das barragens cuja mancha de inundação é pública, a mais próxima " +
        (d == null
          ? "não alcança aqui."
          : "pára a <b>" + num(d) + " km</b> daqui.") +
        " Isso não quer dizer que não haja barragem perto — quer dizer que " +
        "o estudo de ruptura publicado não traz a lama até aqui.</p>");
    }
    var linhas = f.barragens.map(function (b) {
      var est = b.estruturas.map(function (e) {
        var partes = [];
        if (e.cri) partes.push("risco " + e.cri.toLowerCase());
        if (e.dpa) partes.push("dano potencial " + e.dpa.toLowerCase());
        if (e.nivel && e.nivel !== "Sem emergência")
          partes.push("<b>" + esc(e.nivel) + "</b>");
        if (e.estabilidade === "Nao Atestado")
          partes.push("<b>estabilidade não atestada</b>");
        else if (e.estabilidade === "Nao Enviado")
          partes.push("<b>declaração de estabilidade não enviada</b>");
        return "<li>" + esc(e.nome) +
          (partes.length ? " — " + partes.join(", ") : "") + "</li>";
      }).join("");
      /* Quando o complexo tem UMA estrutura com o mesmo nome dele, a
         sublista repetia o nome duas vezes seguidas ("Doutor — dentro da
         ZAS / · Doutor — risco baixo"). Nesses casos os dados da estrutura
         sobem para a propria linha. */
      var uma = b.estruturas.length === 1 &&
                b.estruturas[0].nome === b.nome;
      var e0 = b.estruturas[0];
      var detalhe = "";
      if (uma) {
        var ps = [];
        if (e0.cri) ps.push("risco " + e0.cri.toLowerCase());
        if (e0.dpa) ps.push("dano potencial " + e0.dpa.toLowerCase());
        if (e0.nivel && e0.nivel !== "Sem emergência")
          ps.push("<b>" + esc(e0.nivel) + "</b>");
        if (e0.estabilidade === "Nao Atestado")
          ps.push("<b>estabilidade não atestada</b>");
        else if (e0.estabilidade === "Nao Enviado")
          ps.push("<b>declaração de estabilidade não enviada</b>");
        detalhe = ps.length ? " (" + ps.join(", ") + ")" : "";
      }
      return "<li><b>" + esc(b.nome) + "</b>" + detalhe +
        (b.zas ? " — este lugar está <b>dentro da zona de autossalvamento</b>"
               : " — a mancha alcança este lugar") +
        (!uma && est ? "<ul>" + est + "</ul>" : "") + "</li>";
    }).join("");
    return cartao("perigo", "barragem",
      f.dentro_zas
        ? "Este lugar está dentro de uma zona de autossalvamento."
        : "A lama de uma barragem alcança este lugar.",
      "<ul>" + linhas + "</ul>" +
      (f.dentro_zas
        ? "<p>Zona de autossalvamento é o trecho onde <b>não dá tempo</b> de " +
          "esperar a Defesa Civil: quem está aqui sai por conta própria, pela " +
          "rota, até o ponto de encontro.</p>"
        : "") +
      verNoMapa(atalhoDe(f), "Ver no mapa"));
  }

  /* --- deslizamento ------------------------------------------------------- */

  function blocoDeslizamento(f) {
    var d = f.deslizamento;
    if (!d.setores) {
      /* A diferença que não pode ser perdida: o levantamento do Serviço
         Geológico que temos cobre Ouro Preto. Zero setor em Mariana é
         ausência de LEVANTAMENTO, não ausência de risco. */
      var semLevantamento = f.municipio !== "Ouro Preto";
      return cartao("aberto", "deslizamento",
        semLevantamento
          ? "Não temos o levantamento de deslizamento deste município."
          : "Nenhum setor de perigo geológico foi mapeado aqui.",
        "<p>" + (semLevantamento
          ? "O levantamento de setores de risco do Serviço Geológico que " +
            "temos cobre <b>Ouro Preto</b>. Para " + esc(f.municipio) +
            " ainda não o obtivemos — e não ter o dado é diferente de não " +
            "haver risco. Está registrado como lacuna, não como ausência."
          : "O Serviço Geológico mapeou 168 setores em Ouro Preto e nenhum " +
            "deles cai dentro deste distrito. O levantamento vai onde há " +
            "população exposta conhecida; não cobre cada encosta do " +
            "município.") + "</p>");
    }
    var niveis = ["Muito alto", "Alto", "Médio", "Baixo"]
      .filter(function (k) { return d.por_nivel[k]; })
      .map(function (k) {
        return "<li>" + esc(k) + ": " + plural(d.por_nivel[k], "área", "áreas") +
          "</li>";
      }).join("");
    var mAlto = d.por_nivel["Muito alto"] || 0;
    return cartao(mAlto ? "perigo" : "atencao", "deslizamento",
      "Aqui há " + plural(d.setores, "setor", "setores") +
      " de perigo geológico.",
      "<p>São " + plural(d.setores, "setor", "setores") + ", recortados em " +
      plural(d.areas, "área", "áreas") + " por nível de perigo — o Serviço " +
      "Geológico divide cada setor conforme o grau.</p><ul>" + niveis +
      "</ul>" + verNoMapa(atalhoDe(f), "Ver os setores no mapa"));
  }

  /* --- plano de fuga ------------------------------------------------------ */

  function blocoFuga(f) {
    if (!f.sirenes && !f.pontos_encontro.length && !f.rotas) return "";
    /* `publico` e booleano e `isolado` e a palavra "Sim"/"Não" -- dois
       campos de formatos diferentes no mesmo registro. Escrever os dois
       como se fossem texto imprimia "— true (fica isolado na emergência)"
       em todo ponto, inclusive nos 33 cujo dado diz "Não". Mentira direta,
       e numa frase sobre para onde correr. */
    var publicos = f.pontos_encontro.filter(function (p) {
      return p.publico === true;
    });
    var lista = (publicos.length ? publicos : f.pontos_encontro);
    var pts = lista.slice(0, 6).map(function (p) {
      var isolado = String(p.isolado || "").toLowerCase().indexOf("sim") === 0;
      return "<li>" + esc(p.referencia || "sem referência publicada") +
        (p.publico === true ? "" : " <i>(ponto de equipe, não do morador)</i>") +
        (isolado ? " <b>— fica isolado na emergência</b>" : "") + "</li>";
    }).join("");
    var mais = lista.length - 6;
    return cartao("atencao", "plano de fuga",
      "Este lugar tem plano de emergência de barragem.",
      "<p>" + [
        f.sirenes ? "<b>" + plural(f.sirenes, "sirene", "sirenes") + "</b>" : "",
        f.rotas ? "<b>" + plural(f.rotas, "trecho de rota",
                                 "trechos de rota") + "</b> de fuga" : "",
        f.pontos_encontro.length
          ? "<b>" + plural(f.pontos_encontro.length, "ponto de encontro",
                           "pontos de encontro") + "</b>" +
            (publicos.length && publicos.length !== f.pontos_encontro.length
              ? " (" + publicos.length + " para o morador, o resto é ponto " +
                "de equipe da mineradora)" : "")
          : ""
      ].filter(Boolean).join(", ") + ".</p>" +
      (pts ? "<ul>" + pts + "</ul>" : "") +
      (mais > 0 ? "<p>E mais " + mais + ".</p>" : "") +
      verNoMapa(atalhoDe(f), "Ver as rotas e os pontos no mapa"));
  }

  /* --- terreno ------------------------------------------------------------ */

  function blocoTerreno(f) {
    if (!f.altitude) return "";
    var a = f.altitude;
    var desnivel = a.max - a.min;
    return cartao("", "terreno",
      "O terreno vai de " + a.min + " a " + a.max + " metros.",
      "<p>Mediana de <b>" + a.mediana + " m</b>, desnível de <b>" +
      desnivel + " m</b> dentro do mesmo lugar. " +
      (desnivel > 500
        ? "Isso é montanha, não ladeira: muda o clima, muda o caminho e é o " +
          "que explica a encosta instável."
        : "Terreno de relevo moderado para a região.") +
      "</p><p class=\"fonte\">Medido no modelo de elevação público, " +
      "amostrado dentro do " + esc(f.limite) + ".</p>");
  }

  /* --- o que sabemos e o que não ------------------------------------------ */

  function blocoCobertura(f) {
    var temos = [], faltam = [];
    (f.altitude ? temos : faltam).push("altitude do terreno");
    (f.barragens.length ? temos : faltam).push("mancha e zona de barragem");
    (f.deslizamento.setores ? temos : faltam).push("setores de deslizamento");
    (f.rotas ? temos : faltam).push("rotas de fuga");
    (f.sirenes ? temos : faltam).push("sirenes");
    (f.tem_malha_viaria ? temos : faltam).push("ruas no mapa");
    return cartao("aberto", "cobertura",
      "O que temos sobre este lugar, e o que não temos.",
      "<p><b>Temos:</b> " + (temos.join(", ") || "nada ainda") + ".</p>" +
      "<p><b>Não temos:</b> " + (faltam.join(", ") || "—") + ". " +
      "Lacuna declarada é informação; lacuna escondida vira engano.</p>");
  }

  /* ------------------------------------------------------------ a ficha toda */

  function desenha(f) {
    var sub = f.sede ? "A sede do município."
                     : "Distrito de " + f.municipio + ".";
    return '<header class="hero">' +
      '<p class="kicker">' + esc(f.municipio) + " · Minas Gerais</p>" +
      "<h1>" + esc(f.nome) + "</h1>" +
      '<p class="resumo">' + esc(sub) + " " +
      (f.dentro_zas ? "Dentro de zona de autossalvamento de barragem."
       : f.deslizamento.setores ? "Com setores de perigo geológico mapeados."
       : "Sem risco de barragem ou deslizamento no que já levantamos.") +
      "</p>" +
      /* Toda ficha leva ao mapa, inclusive as que não têm nenhum cartão de
         risco: quem abre a de Mariana e lê "a mancha não chega aqui" é
         justamente quem vai querer ver onde ela chega. */
      '<p>' + verNoMapa(atalhoDe(f), "Ver este lugar no mapa") + "</p>" +
      "</header>" + AVISO +
      "<section><h2>O que o dado diz deste lugar</h2>" +
      '<div class="cards">' +
      blocoBarragem(f) + blocoDeslizamento(f) + blocoFuga(f) +
      blocoTerreno(f) + blocoCobertura(f) +
      "</div></section>" +
      (f.localidades.length
        ? "<section><h2>Localidades aqui dentro</h2>" +
          '<div class="cards">' + cartao("", "citadas nos planos",
            plural(f.localidades.length, "localidade nomeada",
                   "localidades nomeadas") + " nos planos de emergência.",
            "<p>" + f.localidades.map(esc).join(" · ") + "</p>") +
          "</div></section>"
        : "") +
      '<p class="fonte">Limites: IBGE (lista oficial) e OpenStreetMap ' +
      "(polígono). Barragens: ANM/SIGBM e PAEBM. Deslizamento: Serviço " +
      "Geológico do Brasil. Altitude: modelo de elevação público.</p>";
  }

  /* ------------------------------------------------------------- o seletor */

  function lista() {
    var C = dados();
    var d = (C.fichas && C.fichas.municipios) || {};
    var saida = [];
    Object.keys(d).forEach(function (mun) {
      d[mun].forEach(function (f) {
        saida.push(f);
      });
    });
    return saida;
  }

  function monta() {
    var alvo = document.getElementById("seletor-lugar");
    var painel = document.getElementById("ficha-gerada");
    var escrita = document.getElementById("ficha-ouro-preto");
    if (!alvo || !painel) return;

    var fichas = lista();
    if (!fichas.length) { alvo.innerHTML = ""; return; }
    var d = (dados().fichas && dados().fichas.municipios) || {};

    var porChave = {};
    fichas.forEach(function (f) { porChave[chaveDe(f.nome)] = f; });

    /* As cidades em cima, sempre visíveis; os distritos dentro de um
       <details> por município. A primeira versão punha os 23 botões
       abertos e empurrava o título da ficha para fora da primeira tela --
       numa página cuja razão de existir é a primeira impressão.
       A lista de municípios sai do DADO, e não daqui: quando Catas Altas
       entrou, a lista escrita à mão teria deixado os dois distritos dela
       no arquivo e fora da tela, sem erro nenhum para avisar. */
    var MUNS = Object.keys(d).sort(function (a, b) {
      var na = fichas.filter(function (f) { return f.municipio === a; }).length;
      var nb = fichas.filter(function (f) { return f.municipio === b; }).length;
      return nb - na;
    });
    var html = '<div class="linha-municipios">';
    MUNS.forEach(function (mun) {
      var sede = fichas.filter(function (f) {
        return f.municipio === mun && f.sede;
      })[0];
      if (sede) html += '<button type="button" class="municipio" ' +
        'data-lugar="' + chaveDe(sede.nome) + '">' + esc(mun) + "</button>";
    });
    html += "</div>";
    MUNS.forEach(function (mun) {
      var resto = fichas.filter(function (f) {
        return f.municipio === mun && !f.sede;
      });
      if (!resto.length) return;
      html += '<details class="grupo-lugar" data-municipio="' + esc(mun) +
        '"><summary>' + (resto.length === 1 ? "o outro distrito de "
                                       : "os outros " + resto.length +
                                         " distritos de ") +
        esc(mun) + "</summary><div>" + resto.map(function (f) {
          return '<button type="button" data-lugar="' + chaveDe(f.nome) +
            '">' + esc(f.nome) + "</button>";
        }).join("") + "</div></details>";
    });
    alvo.innerHTML = html;

    function mostra(chave, empurra) {
      var f = porChave[chave];
      /* Ouro Preto sede é a única com ficha escrita à mão. Ela ganha, e o
         bloco gerado fica de fora: duas fichas do mesmo lugar, uma em prosa
         e outra em cálculo, seria a pessoa lendo a mesma coisa duas vezes. */
      var escritaVale = (chave === "ouro-preto" && escrita);
      if (escrita) escrita.hidden = !escritaVale;
      painel.hidden = escritaVale;
      if (!escritaVale) painel.innerHTML = f ? desenha(f) : "";
      [].forEach.call(alvo.querySelectorAll("button"), function (b) {
        b.classList.toggle("atual", b.dataset.lugar === chave);
      });
      // O grupo do lugar escolhido abre sozinho: chegar por link num
      // distrito e nao ver onde ele esta na lista e perder o lugar.
      [].forEach.call(alvo.querySelectorAll("details"), function (g) {
        if (f && !f.sede && g.dataset.municipio === f.municipio) g.open = true;
      });
      var titulo = f ? (f.sede ? f.municipio : f.nome + " · " + f.municipio)
                     : "Ouro Preto";
      document.title = "Ficha de " + titulo + " · Sinal Verde";
      if (empurra) history.replaceState(null, "", "#lugar=" + chave);
      /* Gancho para quem desenha coisa que nao e a ficha em si -- hoje so a
         previsao. Fica aqui e nao dentro de desenha() porque a ficha
         escrita a mao de Ouro Preto nao passa por desenha(), e a previsao
         tem de aparecer nos 25 lugares, nao em 24. */
      if (window.SV && typeof SV.aoTrocarLugar === "function") SV.aoTrocarLugar(f);
      window.scrollTo(0, 0);
    }

    alvo.addEventListener("click", function (ev) {
      var b = ev.target.closest("button[data-lugar]");
      if (b) mostra(b.dataset.lugar, true);
    });

    function doHash(empurra) {
      var m = /#lugar=([a-z0-9-]+)/.exec(location.hash);
      mostra(m && porChave[m[1]] ? m[1] : "ouro-preto", empurra);
    }
    // Trocar so o #hash nao recarrega a pagina. Sem isto, um link de outra
    // aba para "#lugar=antonio-pereira" nao trocava nada: a ficha ficava
    // na de Ouro Preto e so a barra de enderecos mudava.
    window.addEventListener("hashchange", function () { doHash(false); });
    doHash(false);
  }

  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", monta);
  else monta();

  window.SV = window.SV || {};
  SV.lugares = { desenha: desenha, chaveDe: chaveDe };
})();
