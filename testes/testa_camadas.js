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
    paths: [...document.querySelectorAll('#mapa g[data-camada]')]
             .filter(g => g.style.display !== 'none')
             .reduce((n, g) => n + g.querySelectorAll('path').length, 0),
    marcadas: [...document.querySelectorAll('#camadas input')].map(x => x.checked),
    rotulos: [...document.querySelectorAll('#camadas label')].map(x => x.textContent.trim()),
    leg: document.querySelectorAll('#legenda div').length,
    temDeslizamento: !!window.SV.camadas.deslizamento,
  }));
  console.log('botão de deslizamento da ficha → ' + i.url);
  console.log('   camadas: ' + JSON.stringify(i.rotulos) + ' marcadas=' + JSON.stringify(i.marcadas));
  console.log('   paths=' + i.paths + '  legenda=' + i.leg + '  pacote carregado=' + i.temDeslizamento);
  await pg.screenshot({ path: '/tmp/claude-0/s/428906675735/scratchpad/desk-deslizamento.png', scale: 'css' });

  /* 2. desligar a camada volta ao estado base
     Escolhe pelo NOME, nao pelo indice: o conjunto de interruptores agora
     depende da escala (um interruptor so aparece quando alguma camada que
     ele comanda cabe na tela), entao "o primeiro da lista" nao e uma
     identidade estavel. */
  const liga = n => pg.locator('#camadas label', { hasText: n }).locator('input');
  await liga('Deslizamento').uncheck();
  await pg.waitForTimeout(900);
  /* Contar `#mapa path` incluiria os paths dentro de camadas escondidas --
     o grupo some, os paths ficam no DOM. A conta antiga dava o mesmo numero
     com a camada ligada e desligada, isto e, nao media nada. */
  const visiveis = () => pg.evaluate(() =>
    [...document.querySelectorAll('#mapa g[data-camada]')]
      .filter(g => g.style.display !== 'none')
      .reduce((n, g) => n + g.querySelectorAll('path').length, 0));
  let j = { paths: await visiveis(),
            leg: await pg.evaluate(() => document.querySelectorAll('#legenda div').length) };
  console.log('   desligando → paths=' + j.paths + ' legenda=' + j.leg);

  // 3. ligar a zona secundária
  await liga('Zona secundária').check();
  await pg.waitForTimeout(1500);
  let k = { paths: await visiveis(),
            leg: await pg.evaluate(() => document.querySelectorAll('#legenda div').length),
            zss: await pg.evaluate(() => !!window.SV.camadas.zss) };
  console.log('   zona secundária → paths=' + k.paths + ' legenda=' + k.leg + ' pacote=' + k.zss);

  /* 4. onde o controle aparece
     Em Minas inteira nao ha nada para ligar (nenhuma camada comandada cabe
     naquela escala), entao o controle se esconde. Em Antonio Pereira ele
     aparece -- e deve: la a mancha cobre as ruas, e poder desliga-la para
     ver o arruamento por baixo e uso real, nao enfeite. */
  for (const v of ['minas', 'cidade', 'antonio', 'aguafria']) {
    await pg.click('button[data-vista="' + v + '"]');
    await pg.waitForTimeout(1200);          // o voo da camera leva 700ms
    const vis = await pg.evaluate(() => ({
      ativo: document.getElementById('camadas').classList.contains('ativo'),
      quais: [...document.querySelectorAll('#camadas label')]
               .map(l => l.textContent.trim())
    }));
    console.log('   controle em ' + v + '? ' + vis.ativo +
                (vis.quais.length ? ' → ' + vis.quais.join(' / ') : ''));
    if (v === 'minas' && vis.ativo) {
      console.log('   ! em Minas nao ha camada comandada: nao deveria aparecer');
      process.exitCode = 1;
    }
    if (v === 'antonio' && !vis.ativo) {
      console.log('   ! em Antonio Pereira ha mancha e plano de fuga para ligar');
      process.exitCode = 1;
    }
  }

  console.log('\nerros: ' + erros.length);
  [...new Set(erros)].slice(0,8).forEach(e => console.log('  ! ' + e));
  await nav.close();
})();
