const { chromium } = require('playwright');

const path = require('path');
/* Raiz do repositorio, deduzida do proprio arquivo: assim o teste roda em
   qualquer clone, nao so na maquina onde foi escrito. */
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/';
(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 390, height: 844 } });
  const erros = [];
  pg.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  pg.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));

  await pg.goto(RAIZ + 'site/index.html', { waitUntil: 'load' });
  await pg.waitForTimeout(600);

  const botoes = await pg.$$eval('.vermapa', els =>
    els.map(e => ({ texto: e.textContent.trim(), href: e.getAttribute('href') })));
  console.log('botões "ver no mapa": ' + botoes.length);
  botoes.forEach(b => console.log('   ' + b.href + '  →  ' + b.texto));

  // rola até a seção de riscos e fotografa
  await pg.evaluate(() => document.getElementById('barragem').scrollIntoView({block:'start'}));
  await pg.waitForTimeout(400);
  await pg.screenshot({ path: '/tmp/claude-0/s/428906675735/scratchpad/ficha-riscos.png', scale: 'css' });

  // o botão leva mesmo ao mapa, na vista certa?
  await pg.click('#barragem .vermapa');
  await pg.waitForTimeout(1400);
  const destino = await pg.evaluate(() => ({
    url: location.pathname.split('/').pop() + location.hash,
    aba: (document.querySelector('nav button[aria-current="true"]')||{}).textContent,
    titulo: (document.querySelector('#painel h2')||{}).textContent,
    paths: document.querySelectorAll('#mapa path').length,
  }));
  console.log('\nclique no botão levou a: ' + destino.url);
  console.log('   aba ativa : ' + destino.aba);
  console.log('   painel    : ' + destino.titulo);
  console.log('   paths     : ' + destino.paths);

  // e o caminho de volta, pela aba "Ficha" (antes era um link .voltar
  // solto no cabecalho; virou aba quando o site passou a ter duas)
  await pg.click('header #paginas a[href="index.html"]');
  await pg.waitForTimeout(700);
  const volta = await pg.evaluate(() => ({
    url: location.pathname.split('/').pop(),
    h1: (document.querySelector('h1')||{}).textContent }));
  console.log('\nvolta: ' + volta.url + '  h1=' + volta.h1);

  console.log('\nerros: ' + erros.length);
  erros.slice(0,8).forEach(e => console.log('  ! ' + e));
  await nav.close();
})();
