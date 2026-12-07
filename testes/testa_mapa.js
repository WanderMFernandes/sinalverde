const { chromium } = require('playwright');

const path = require('path');
/* Raiz do repositorio, deduzida do proprio arquivo: assim o teste roda em
   qualquer clone, nao so na maquina onde foi escrito. */
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/';
(async () => {
  const navegador = await chromium.launch();
  const erros = [];

  for (const alvo of [
    { nome: 'celular', viewport: { width: 390, height: 844 } },
    { nome: 'desktop', viewport: { width: 1280, height: 900 } },
  ]) {
    const pagina = await navegador.newPage({ viewport: alvo.viewport });
    pagina.on('console', m => { if (m.type() === 'error') erros.push(alvo.nome + ': ' + m.text()); });
    pagina.on('pageerror', e => erros.push(alvo.nome + ' PAGEERROR: ' + e.message));
    await pagina.goto(RAIZ + 'site/mapa.html', { waitUntil: 'load' });
    await pagina.waitForTimeout(900);

    console.log('===== ' + alvo.nome + ' (' + alvo.viewport.width + 'px)');
    for (const vista of ['minas', 'regiao', 'cidade', 'centro', 'antonio', 'aguafria']) {
      await pagina.click('button[data-vista="' + vista + '"]');
      await pagina.waitForTimeout(950);
      const i = await pagina.evaluate(() => {
        const svg = document.getElementById('mapa');
        const g = document.getElementById('grade');
        const vb = (svg.getAttribute('viewBox') || '').split(' ').map(Number);
        return {
          vb: vb.map(n => n.toFixed(3)).join(' '),
          larg: vb[2], alt: vb[3],
          paths: svg.querySelectorAll('path').length,
          circles: svg.querySelectorAll('circle').length,
          texts: svg.querySelectorAll('text').length,
          cartoes: g.querySelectorAll('.cartao').length,
          ausentes: g.querySelectorAll('.cartao.ausente').length,
          painel: (document.querySelector('#painel h2') || {}).textContent,
          legendaItens: document.querySelectorAll('#legenda div').length,
        };
      });
      const sinal = (i.larg > 0 && i.alt > 0) ? 'ok ' : 'RUIM';
      // Node so entende %s/%d/%o: '%-9s' sai literal e desalinha os
      // argumentos seguintes. Alinhamento com padEnd, no proprio valor.
      console.log('  %s %s vb[%s] paths=%s circles=%s texts=%s cartoes=%s(%s vazios) leg=%s',
        sinal, String(vista).padEnd(9), i.vb, String(i.paths).padEnd(4), String(i.circles).padEnd(4), String(i.texts).padEnd(2), i.cartoes, i.ausentes, i.legendaItens);
      console.log('       painel: ' + i.painel);
      if (alvo.nome === 'celular') {
        await pagina.screenshot({
          path: '/tmp/claude-0/s/428906675735/scratchpad/cel-' + vista + '.png', scale: 'css' });
      } else {
        await pagina.screenshot({
          path: '/tmp/claude-0/s/428906675735/scratchpad/desk-' + vista + '.png', scale: 'css' });
      }
    }
    await pagina.close();
  }

  console.log('\nerros de console: ' + erros.length);
  [...new Set(erros)].slice(0, 15).forEach(e => console.log('  ! ' + e));
  await navegador.close();
})();
