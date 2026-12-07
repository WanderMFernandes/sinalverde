const { chromium } = require('playwright');

const path = require('path');
/* Raiz do repositorio, deduzida do proprio arquivo: assim o teste roda em
   qualquer clone, nao so na maquina onde foi escrito. */
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/';
(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 900 } });
  const erros = [];
  pg.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  pg.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));
  const base = RAIZ + 'site/';

  // 1. link da ficha que pede a camada ligada
  await pg.goto(base + 'index.html', { waitUntil: 'load' });
  await pg.click('#deslizamento .vermapa');
  await pg.waitForTimeout(2000);
  let i = await pg.evaluate(() => ({
    url: location.search + location.hash,
    paths: document.querySelectorAll('#mapa path').length,
    marcadas: [...document.querySelectorAll('#camadas input')].map(x => x.checked),
    rotulos: [...document.querySelectorAll('#camadas label')].map(x => x.textContent.trim()),
    leg: document.querySelectorAll('#legenda div').length,
    temDeslizamento: !!window.SV.camadas.deslizamento,
  }));
  console.log('botão de deslizamento da ficha → ' + i.url);
  console.log('   camadas: ' + JSON.stringify(i.rotulos) + ' marcadas=' + JSON.stringify(i.marcadas));
  console.log('   paths=' + i.paths + '  legenda=' + i.leg + '  pacote carregado=' + i.temDeslizamento);
  await pg.screenshot({ path: '/tmp/claude-0/s/428906675735/scratchpad/desk-deslizamento.png', scale: 'css' });

  // 2. desligar a camada volta ao estado base
  await pg.uncheck('#camadas input >> nth=0');
  await pg.waitForTimeout(900);
  let j = await pg.evaluate(() => ({ paths: document.querySelectorAll('#mapa path').length,
    leg: document.querySelectorAll('#legenda div').length }));
  console.log('   desligando → paths=' + j.paths + ' legenda=' + j.leg);

  // 3. ligar a zona secundária
  await pg.check('#camadas input >> nth=1');
  await pg.waitForTimeout(1500);
  let k = await pg.evaluate(() => ({ paths: document.querySelectorAll('#mapa path').length,
    leg: document.querySelectorAll('#legenda div').length,
    zss: !!window.SV.camadas.zss }));
  console.log('   zona secundária → paths=' + k.paths + ' legenda=' + k.leg + ' pacote=' + k.zss);

  // 4. o controle não deve aparecer nas vistas sem camadas opcionais
  for (const v of ['minas', 'antonio', 'aguafria']) {
    await pg.click('button[data-vista="' + v + '"]');
    await pg.waitForTimeout(700);
    const vis = await pg.evaluate(() =>
      document.getElementById('camadas').classList.contains('ativo'));
    console.log('   controle visível em ' + v + '? ' + vis);
  }

  console.log('\nerros: ' + erros.length);
  [...new Set(erros)].slice(0,8).forEach(e => console.log('  ! ' + e));
  await nav.close();
})();
