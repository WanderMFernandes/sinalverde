/* A porta de entrada: a primeira tela, e o que ela promete.
 *
 * Por que este arquivo existe. Em 8/12/2026 o mapa abria assim: barra com
 * "Sinal Verde", oito pílulas de "Ir para" de peso igual, um mapa de Minas
 * e, só no painel ao lado, "853 municípios. Nove estruturas." Nenhuma
 * frase dizia do que o site trata, nenhuma ação era a óbvia, e as fontes
 * -- que são a nossa única prova de credibilidade -- estavam em cinza de
 * 12 px no pé de um painel que no celular fica abaixo da dobra.
 *
 * Nada disso dá erro de console. Uma porta de entrada muda sozinha: basta
 * alguém mexer no CSS da barra, ou o dado da margem mudar e o número da
 * primeira tela virar mentira. Então o que este teste guarda é:
 *
 *   1. a frase que diz o que é o site aparece, nas duas páginas, no
 *      celular e no desktop;
 *   2. o número da porta é o MENOR do dado, e não um número escrito à mão;
 *   3. existe UMA ação principal, e clicar nela leva aonde ela diz;
 *   4. as fontes aparecem na primeira tela;
 *   5. a porta é porta: some quando a pessoa entra.
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const PROJ = path.resolve(__dirname, '..');
const RAIZ = 'file://' + PROJ + '/site/';

const PORTA = JSON.parse(
  fs.readFileSync(path.join(PROJ, 'dados', 'mapa', 'porta.json'), 'utf8'));
const FICHAS = JSON.parse(
  fs.readFileSync(path.join(PROJ, 'dados', 'mapa', 'fichas.json'), 'utf8'));

let falhas = 0, feitos = 0;
function ok(cond, nome, extra) {
  feitos++;
  if (cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}

/* WCAG 2.x: a razão de contraste entre duas cores. */
function lum(rgb) {
  return rgb.map(v => v / 255).map(v =>
    v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4))
    .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
}
function razao(a, b) {
  const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
}
const hexRGB = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));

(async () => {
  const nav = await chromium.launch();
  const erros = [];

  /* ================================================================
     [1] A FRASE QUE DIZ O QUE É O SITE, NAS DUAS PÁGINAS
     ----------------------------------------------------------------
     Em celular ela pode ser o ÚNICO texto lido antes de a pessoa
     decidir ficar ou sair, porque o painel fica abaixo do mapa. */
  console.log('\n[1] a frase que diz o que é o site, nas duas páginas');
  const LUGARES = ['Ouro Preto', 'Mariana', 'Catas Altas'];
  for (const [arq, nome] of [['mapa.html', 'mapa'], ['ficha.html', 'ficha']]) {
    for (const [tela, w, h] of [['celular', 390, 844], ['desktop', 1280, 800]]) {
      const pg = await nav.newPage({ viewport: { width: w, height: h } });
      pg.on('pageerror', e => erros.push(`${arq} ${tela}: ${e.message}`));
      await pg.goto(RAIZ + arq, { waitUntil: 'load' });
      await pg.waitForTimeout(2500);
      const r = await pg.evaluate(() => {
        const e = document.querySelector('.lema');
        if (!e) return { tem: false };
        const c = e.getBoundingClientRect(), s = getComputedStyle(e);
        return { tem: true, texto: e.innerText.trim(),
                 visivel: e.offsetParent !== null && s.visibility !== 'hidden' &&
                          c.width > 60 && c.height > 6,
                 topo: Math.round(c.top), alto: Math.round(c.height),
                 cor: s.color, fundo: s.backgroundColor };
      });
      ok(r.tem && r.visivel, `${nome}/${tela}: a frase está na tela`,
         JSON.stringify(r));
      ok(r.tem && LUGARES.every(l => r.texto.includes(l)),
         `${nome}/${tela}: e nomeia os três municípios`, r.texto);
      /* Ela tem de caber na primeira tela sem rolar: uma frase que
         explica o site e que só aparece ao rolar não explica nada. */
      ok(r.tem && r.topo + r.alto < h,
         `${nome}/${tela}: e aparece sem rolar a página`,
         `fim em ${r.topo + r.alto} px de ${h}`);
      await pg.close();
    }
  }

  /* ================================================================
     [2] O NÚMERO DA PORTA É O NÚMERO DO DADO
     ----------------------------------------------------------------
     O menor "acima da lama" entre os distritos que têm número. Se a
     página escrever este número à mão, no dia em que o plano de
     emergência de uma barragem mudar a PRIMEIRA tela do site passa a
     mentir -- e a primeira tela é a que ninguém relê. */
  console.log('\n[2] o número da porta sai do dado, não do HTML');
  const comNumero = [];
  for (const lista of Object.values(FICHAS.municipios))
    for (const f of lista) {
      const m = (f.margem || {}).pior;
      if (m && m.margem_m != null) comNumero.push({ f: f, m: m });
    }
  comNumero.sort((a, b) => a.m.margem_m - b.m.margem_m);
  const menor = comNumero[0];
  ok(menor && PORTA.menor_margem &&
     PORTA.menor_margem.metros === menor.m.margem_m,
     'porta.json traz a MENOR margem calculada',
     menor ? `${PORTA.menor_margem && PORTA.menor_margem.metros} vs ${menor.m.margem_m}` : 'nenhuma');
  ok(PORTA.contagem && PORTA.contagem.lugares ===
     Object.values(FICHAS.municipios).reduce((n, l) => n + l.length, 0),
     'e a contagem de lugares bate com as fichas',
     JSON.stringify(PORTA.contagem));

  const pg = await nav.newPage({ viewport: { width: 1280, height: 900 } });
  pg.on('pageerror', e => erros.push('mapa: ' + e.message));
  pg.on('console', m => { if (m.type() === 'error') erros.push('console: ' + m.text()); });
  await pg.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
  await pg.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                           null, { timeout: 30000 });
  await pg.waitForTimeout(3500);

  /* Lê ELEMENTO por elemento, não o texto do bloco inteiro. A primeira
     versão deste teste procurava o número com uma expressão regular
     sobre todo o texto da porta -- e passava verde com o número escrito
     à mão na página, porque "9" também aparecia em "9 barragens" logo
     abaixo. Foi uma mutação de propósito que mostrou isso. */
  const porta = await pg.evaluate(() => {
    const e = document.querySelector('#painel .porta');
    if (!e) return { tem: false };
    const p = document.getElementById('painel');
    const n = e.querySelector('.numerao');
    return { tem: true, texto: e.innerText,
             primeiro: p.firstElementChild === e,
             // o número grande, isolado do resto
             numerao: n ? n.innerText.trim() : null,
             // cada quadradinho do inventário: o número e o rótulo dele
             tiles: [...e.querySelectorAll('.numeros li')].map(li => ({
               valor: (li.querySelector('b') || {}).innerText || '',
               rotulo: li.innerText.replace(
                 (li.querySelector('b') || {}).innerText || '', '').trim() })),
             acoes: document.querySelectorAll('.acao').length,
             acao: (document.querySelector('.acao') || {}).innerText || '',
             vista: (document.querySelector('.acao') || { dataset: {} }).dataset.vista,
             marca: getComputedStyle(document.documentElement)
                      .getPropertyValue('--marca').trim(),
             marcaTexto: getComputedStyle(document.documentElement)
                      .getPropertyValue('--marca-esc').trim(),
             /* a tinta que o desenho põe POR CIMA da cor viva, nos
                lugares onde ela é preenchimento: aba ativa da barra */
             sobreMarca: (function () {
               const a = document.querySelector('.barra nav a[aria-current]');
               return a ? getComputedStyle(a).color : '';
             })() };
  });
  ok(porta.tem, 'a porta de entrada está no painel da vista de Minas');
  ok(porta.primeiro, 'e é a PRIMEIRA coisa do painel, não um rodapé');

  const m = PORTA.menor_margem;
  const virg = v => String(v).replace('.', ',');
  ok(m && porta.numerao != null &&
     porta.numerao.replace(/\s+/g, ' ').startsWith(virg(m.metros) + ' '),
     `o número grande da porta é ${m && m.metros}, o do dado`,
     `a tela diz "${porta.numerao}"`);
  ok(m && porta.texto.includes(m.lugar) && porta.texto.includes(m.barragem),
     'junto com o lugar e a barragem a que ele se refere');

  /* A contagem toda: seis números, cada um conferido no quadradinho que
     o mostra. Conferir contra o texto do bloco inteiro não serve -- um
     número errado passa despercebido se o mesmo algarismo aparecer em
     qualquer outro lugar da porta. */
  const c = PORTA.contagem;
  const ESPERADO = [['lugares', /ficha/i], ['barragens', /barragem|barragens/i],
                    ['sirenes', /sirene/i], ['pontos_encontro', /encontro/i],
                    ['rotas', /rota/i], ['em_zas', /zas/i]];
  const tortos = [];
  for (const [campo, rotulo] of ESPERADO) {
    const t = porta.tiles.filter(x => rotulo.test(x.rotulo));
    if (t.length !== 1) { tortos.push(`${campo}: ${t.length} quadros`); continue; }
    if (t[0].valor.trim() !== String(c[campo]))
      tortos.push(`${campo}: tela "${t[0].valor.trim()}" ≠ dado ${c[campo]}`);
  }
  ok(tortos.length === 0,
     'e os seis números do inventário são os do dado, um a um',
     tortos.join(' · '));

  /* ================================================================
     [3] UMA AÇÃO PRINCIPAL, E SÓ UMA
     ----------------------------------------------------------------
     Ter oito chamadas de peso igual é não ter nenhuma. */
  console.log('\n[3] uma ação principal, e ela leva aonde diz');
  ok(porta.acoes === 1, 'há exatamente UMA ação principal na tela',
     porta.acoes + ' encontradas');
  ok(/ver /i.test(porta.acao) && porta.acao.length < 42,
     'o rótulo dela diz o que vai acontecer', `"${porta.acao}"`);

  const antes = await pg.evaluate(() => +(SV.nav.vb().w * 111.32).toFixed(1));
  await pg.click('.acao');
  await pg.waitForTimeout(3000);
  const depois = await pg.evaluate(() => ({
    km: +(SV.nav.vb().w * 111.32).toFixed(1),
    hash: location.hash,
    hud: (document.getElementById('hud') || {}).innerText || '',
    porta: !!document.querySelector('#painel .porta') }));
  ok(depois.km < antes / 10,
     'clicar nela aproxima o mapa de verdade',
     `${antes} km -> ${depois.km} km`);
  /* O rótulo promete um lugar. A HUD diz em que lugar a câmera pousou.
     Se as duas discordarem, o botão mente -- e foi exatamente essa a
     falha que o teste [10] de testa_lugares pegou nas fichas. */
  const prometido = porta.acao.replace(/^ver\s+/i, '').replace(/\s+no mapa$/i, '');
  ok(depois.hud.includes(prometido),
     'e pousa no lugar que o rótulo prometeu',
     `prometeu "${prometido}", a HUD diz "${depois.hud.split('\n')[1] || ''}"`);

  /* ================================================================
     [4] PORTA É PORTA: SOME QUANDO A PESSOA ENTRA
     ---------------------------------------------------------------- */
  console.log('\n[4] a porta some depois que a pessoa entra');
  ok(!depois.porta,
     'fora da vista de Minas o painel volta a ser o painel do lugar');
  const devolta = await pg.evaluate(async () => {
    document.querySelector('nav#abas button[data-vista="minas"]').click();
    await new Promise(r => setTimeout(r, 2600));
    return !!document.querySelector('#painel .porta');
  });
  ok(devolta, 'e volta quando a pessoa afasta até Minas de novo');

  /* ================================================================
     [5] AS FONTES, QUE SÃO A NOSSA PROVA
     ----------------------------------------------------------------
     Não temos patrocinador para mostrar. Temos órgão: quem publicou o
     dado. Isso é mais forte, e por isso fica na primeira tela e não no
     pé de página. */
  console.log('\n[5] as fontes aparecem na primeira tela');
  const textoPorta = await pg.evaluate(() =>
    (document.querySelector('#painel .porta') || {}).innerText || '');
  const ORGAOS = ['ANM', 'SNISB', 'PAEBM', 'IBGE', 'INMET', 'OpenStreetMap'];
  const semOrgao = ORGAOS.filter(o => !textoPorta.includes(o));
  ok(semOrgao.length === 0, 'os órgãos que publicam o dado estão nomeados',
     semOrgao.join(' · '));
  ok(/prot[óo]tipo/i.test(textoPorta),
     'e a tela se declara protótipo, sem esperar a pessoa rolar');
  /* A palavra proibida vale aqui também: a porta fala dos mesmos metros
     que a ficha, e com menos espaço para ressalva. */
  ok(!/\b(seguro|segura|a salvo|sem risco)\b/i.test(textoPorta),
     'e não promete segurança em lugar nenhum');

  /* ================================================================
     [7] "O QUE ISTO FAZ": CADA ITEM FAZ O QUE DIZ
     ----------------------------------------------------------------
     O guia turístico que serviu de referência enche a página de telas
     do app -- e PRECISA, porque os dois botões de loja dele dizem
     "disponível em breve". Nós temos produto, então a nossa versão de
     "mostre, não descreva" é o produto fazendo a coisa: cada item leva
     a uma vista em que aquilo está na tela.

     Uma promessa dessas quebra calada. Basta a camada nascer desligada
     (a mancha nasce) e o botão "Ver as manchas" leva a um mapa sem
     mancha nenhuma -- sem erro de console, sem nada vermelho. Então o
     teste CLICA em cada um e confere que a camada prometida desenhou. */
  console.log('\n[7] "o que isto faz": cada item leva ao que promete');
  await pg.evaluate(async () => {
    document.querySelector('nav#abas button[data-vista="minas"]').click();
    await new Promise(r => setTimeout(r, 2600));
  });
  const secao = await pg.evaluate(() => {
    const e = document.querySelector('#painel .faz');
    if (!e) return { tem: false };
    return { tem: true,
             itens: [...e.querySelectorAll('li')].map(li => ({
               titulo: (li.querySelector('b') || {}).innerText || '',
               corpo: (li.querySelector('p') || {}).innerText || '',
               numero: getComputedStyle(li, '::before').content })),
             acoes: [...e.querySelectorAll('.ver')].map(a => ({
               tag: a.tagName, texto: a.innerText.trim(),
               vista: a.dataset.vista || null,
               camada: a.dataset.camada || null,
               href: a.getAttribute('href') })) };
  });
  ok(secao.tem, 'a seção "o que isto faz" está na primeira tela');
  ok(secao.tem && secao.itens.length >= 6,
     'e nomeia pelo menos seis coisas que o produto faz',
     secao.tem ? secao.itens.length + ' itens' : '');
  const mudos = (secao.itens || []).filter(i => !i.titulo || i.corpo.length < 40)
    .map(i => i.titulo || '(sem título)');
  ok(mudos.length === 0, 'cada item tem nome e uma frase que o explica',
     mudos.join(' · '));

  /* Os números desta seção também saem do dado. Confere-se contra o
     texto do item que os cita, não contra o bloco inteiro. */
  const cc = PORTA.contagem;
  const CITA = [[/plano de fuga/i, ['rotas', 'pontos_encontro', 'sirenes']],
                [/deslizamento/i, ['setores_deslizamento', 'areas_deslizamento']],
                [/ficha por distrito/i, ['lugares']],
                [/o que falta/i, ['riscos_catalogados', 'riscos_no_mapa']],
                [/autossalvamento/i, ['em_zas', 'lugares']]];
  const semNumero = [];
  for (const [quem, campos] of CITA) {
    const it = (secao.itens || []).filter(i => quem.test(i.titulo))[0];
    if (!it) { semNumero.push(`sumiu o item ${quem}`); continue; }
    const texto = it.corpo.replace(/\./g, '');   // 1.234 -> 1234
    for (const campo of campos)
      if (!new RegExp('\\b' + cc[campo] + '\\b').test(texto))
        semNumero.push(`${it.titulo}: falta ${campo}=${cc[campo]}`);
  }
  ok(semNumero.length === 0, 'e os números que ela cita vêm do dado',
     semNumero.join(' · '));

  /* A contagem de escalas é a dos ALVOS DE CÂMERA que têm botão, não a
     dos botões da barra: nem tudo que mora ali é uma escala ("O que o
     morador acha" abre uma folha, "Três decisões" conduz o cenário). O
     teste espelhava o seletor da página, com a mesma exceção escrita à
     mão nos dois lugares -- e no dia em que o nono botão entrou, a página
     passou a dizer 7 e o teste a exigir 8. Agora os dois perguntam a
     mesma coisa ao mapa. */
  const escalas = await pg.evaluate(() => SV.nav.vistas().length);
  const itEscala = (secao.itens || []).filter(i => /escalas/.test(i.titulo))[0];
  ok(itEscala && new RegExp('\\b' + escalas + ' escalas\\b').test(itEscala.titulo),
     `o item das escalas diz ${escalas}, que é quantas a barra tem`,
     itEscala ? itEscala.titulo : 'sumiu');

  /* E agora o que importa: clicar.

     O que se exige de cada item sai do que o ITEM PROMETE -- do título
     dele --, e não do atributo data-camada que ele carrega. A primeira
     versão deste trecho lia o próprio atributo do botão, e por isso
     passou verde numa mutação que simplesmente APAGOU o data-camada de
     "Ver as manchas": sem atributo, não havia o que conferir, e o botão
     passou a levar a uma tela sem mancha nenhuma. Testar a promessa, e
     não a implementação, é a mesma lição do teste [10] de
     testa_lugares.js. */
  const PROMETE = [
    [/lama chega/i, 'mancha', 'a mancha das barragens'],
    [/autossalvamento/i, 'zas', 'a zona de autossalvamento'],
    [/plano de fuga/i, 'rotas', 'as rotas de fuga'],
    [/deslizamento/i, 'deslizamento', 'os setores de deslizamento']];
  const quebrados = [];
  for (let i = 0; i < (secao.itens || []).length; i++) {
    const it = secao.itens[i];
    const promessa = PROMETE.filter(pr => pr[0].test(it.titulo))[0];
    /* Volta a Minas ANTES de olhar o item: fora de Minas o painel é
       outro e a seção nem existe no DOM. */
    await pg.evaluate(async () => {
      document.querySelector('nav#abas button[data-vista="minas"]').click();
      await new Promise(r => setTimeout(r, 2400));
    });
    const tem = await pg.evaluate(n => {
      const li = document.querySelectorAll('#painel .faz li')[n];
      return !!(li && li.querySelector('button.ver'));
    }, i);
    if (!tem) {
      if (promessa)
        quebrados.push(`"${it.titulo}" promete ${promessa[2]} e não tem botão`);
      continue;
    }
    await pg.evaluate(
      n => document.querySelectorAll('#painel .faz li')[n]
             .querySelector('button.ver').click(), i);
    await pg.waitForTimeout(4000);
    const r = await pg.evaluate(g => {
      const km = +(SV.nav.vb().w * 111.32).toFixed(1);
      if (!g) return { km: km, pintou: null };
      const el = document.querySelector('#mapa [data-camada="' + g + '"]');
      return { km: km,
               pintou: !!el && getComputedStyle(el).display !== 'none' &&
                       el.querySelectorAll('*').length > 0 };
    }, promessa ? promessa[1] : null);
    if (r.km > 300)
      quebrados.push(`"${it.titulo}": não saiu de Minas (${r.km} km)`);
    if (promessa && r.pintou === false)
      quebrados.push(`"${it.titulo}": ${promessa[2]} não apareceu na tela`);
  }
  ok(quebrados.length === 0,
     'clicar em cada item leva à vista e acende o que ele promete',
     quebrados.join(' · '));

  /* O link para a ficha é o único que sai do mapa. Ele tem de apontar
     para um arquivo que existe -- e os dois empacotadores reescrevem
     esse href, então um erro aqui só apareceria no produto publicado. */
  const paraFicha = (secao.acoes || []).filter(a => a.tag === 'A')[0];
  ok(paraFicha && /\.html$|^#/.test(paraFicha.href || ''),
     'o item das fichas leva à página de fichas',
     paraFicha ? paraFicha.href : 'não existe');

  /* ================================================================
     [8] A COR DA MARCA PASSA NO CONTRASTE
     ----------------------------------------------------------------
     Medido em 8/12/2026: #1F8A4C sobre branco dava 4,38:1, abaixo do
     mínimo de 4,5 da WCAG para texto pequeno.

     Em 28/12/2026 o redesenho separou as duas funções da cor, e este
     teste passou a medir as duas. Uma PREENCHE -- pinta selo, aba ativa
     e botão, e leva tinta escura por cima; a outra ESCREVE. Medir a de
     preenchimento como cor de texto reprovava 2,28:1, e a pergunta
     estava certa, só apontada para a cor errada.

     No mesmo dia a marca deixou de ser verde e virou âmbar, a pedido
     do dono do projeto. O teste não mudou de pergunta: leu as
     variáveis novas. O âmbar #F59E0B sobre branco dá 2,33:1 e também
     reprovaria se alguém o pusesse para escrever. */
  console.log('\n[8] a cor da marca passa no contraste, nas duas funções');

  /* 8a. a cor que ESCREVE */
  const marcaTexto = (porta.marcaTexto || '').trim();
  ok(/^#[0-9a-f]{6}$/i.test(marcaTexto),
     '--marca-esc é um hex legível', marcaTexto);
  if (/^#[0-9a-f]{6}$/i.test(marcaTexto)) {
    const branco = razao(hexRGB(marcaTexto), [255, 255, 255]);
    const papel = razao(hexRGB(marcaTexto), hexRGB('#FBFAF7'));
    ok(branco >= 4.5, `texto ${marcaTexto} sobre branco passa de 4,5:1`,
       branco.toFixed(2) + ':1');
    ok(papel >= 4.5, `texto ${marcaTexto} sobre o papel passa de 4,5:1`,
       papel.toFixed(2) + ':1');
  }

  /* 8b. o par que o PREENCHIMENTO forma: tinta sobre a cor viva.
         Se o desenho puser texto claro sobre ela, cai aqui -- e cairia:
         branco sobre o âmbar #F59E0B dá 2,15:1. */
  const verde = (porta.marca || '').trim();
  const sobre = (porta.sobreMarca || '').trim();
  const rgbDe = (c) => {
    const m = c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
    return m ? [ +m[1], +m[2], +m[3] ] : null;
  };
  const tinta = rgbDe(sobre);
  if (/^#[0-9a-f]{6}$/i.test(verde) && tinta) {
    const par = razao(tinta, hexRGB(verde));
    ok(par >= 4.5,
       `a tinta da aba ativa sobre ${verde} passa de 4,5:1`,
       par.toFixed(2) + ':1');
  } else {
    ok(false, 'dá para medir a tinta que vai sobre o verde vivo',
       'verde=' + verde + ' tinta=' + sobre);
  }

  console.log('\nerros de console: ' +
              (erros.length ? '\n  ' + erros.join('\n  ') : 'nenhum'));
  if (erros.length) falhas += erros.length;
  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  await nav.close();
  process.exit(falhas ? 1 : 0);
})();
