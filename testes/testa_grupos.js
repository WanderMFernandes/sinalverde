const { chromium } = require('playwright');

const path = require('path');
/* Raiz do repositorio, deduzida do proprio arquivo: assim o teste roda em
   qualquer clone, nao so na maquina onde foi escrito. */
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/';
(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1180, height: 820 } });
  const erros = [];
  pg.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));
  pg.on('console', m => { if (m.type()==='error') erros.push(m.text()); });
  await pg.goto(RAIZ + 'site/mapa.html', { waitUntil: 'load' });
  await pg.waitForTimeout(900);

  for (const v of ['minas','regiao']) {
    await pg.click('button[data-vista="'+v+'"]');
    await pg.waitForTimeout(900);
    const i = await pg.evaluate(() => {
      const cs = [...document.querySelectorAll('#mapa > circle')];
      return { marcadores: cs.length,
               numeros: [...document.querySelectorAll('#mapa > text')].map(t=>t.textContent)
                          .filter(t=>/^\d+$/.test(t)) };
    });
    console.log('%s: %d marcadores de grupo, rótulos numéricos %s',
      v.padEnd(7), i.marcadores, JSON.stringify(i.numeros));
  }

  // clicar no grupo Forquilhas e abrir a ficha de uma estrutura
  await pg.click('button[data-vista="regiao"]');
  await pg.waitForTimeout(900);
  const alvos = await pg.$$('#mapa > circle');
  for (const a of alvos) {
    await a.click({ force: true });
    await pg.waitForTimeout(250);
    const t = await pg.evaluate(() => (document.querySelector('#painel h2')||{}).textContent);
    if (/Complexo/.test(t)) {
      console.log('\ngrupo aberto: ' + t);
      const linhas = await pg.$$eval('#painel table.ficha tr', rs =>
        rs.map(r => r.children[0].textContent + ' → ' + r.children[1].textContent.trim().split('\n')[0]));
      linhas.forEach(l => console.log('   ' + l));
      const links = await pg.$$eval('#painel a[data-estrutura]', as => as.map(a=>a.textContent));
      console.log('   links: ' + JSON.stringify(links));
      await pg.click('#painel a[data-estrutura]');
      await pg.waitForTimeout(300);
      const t2 = await pg.evaluate(() => (document.querySelector('#painel h2')||{}).textContent);
      console.log('   clicou no primeiro → ' + t2);
      break;
    }
  }

  // o aviso sobrevive a tudo isso?
  const aviso = await pg.evaluate(() => {
    const e = document.querySelector('.aviso-validacao');
    return !!e && e.offsetParent !== null && /Defesa Civil/.test(e.textContent); });
  console.log('\naviso de não-validação visível após reescrever o painel: ' + aviso);
  console.log('erros: ' + erros.length);
  [...new Set(erros)].slice(0,6).forEach(e=>console.log('  ! '+e));
  await nav.close();
})();
