const { chromium } = require('playwright');
/* Os atalhos de camera. Nao sao vistas que se substituem -- e um mapa so --
   mas o aviso de nao-validacao tem de sobreviver a todos eles. */
const VISTAS = ['minas', 'regiao', 'cidade', 'centro', 'antonio', 'aguafria'];

const path = require('path');
/* Raiz do repositorio, deduzida do proprio arquivo: assim o teste roda em
   qualquer clone, nao so na maquina onde foi escrito. */
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/';
(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1180, height: 820 } });
  const erros = [];
  pg.on('pageerror', e => erros.push(e.message));
  for (const arq of ['mapa.html', 'sinal-verde-offline.html']) {
    await pg.goto(RAIZ + 'site/' + arq, { waitUntil: 'load' });
    await pg.waitForTimeout(900);
    let todas = true;
    for (const v of VISTAS) {
      await pg.click('button[data-vista="' + v + '"]');
      await pg.waitForTimeout(800);
      // clica algo que reescreve o painel, para ver se o aviso sobrevive
      const alvo = await pg.$("#mapa > circle, #grade .cartao");
      if (alvo) { await alvo.click({force:true}); await pg.waitForTimeout(350); }
      const vis = await pg.evaluate(() => {
        const e = document.querySelector('.aviso-validacao');
        return !!e && e.offsetParent !== null && /Defesa Civil/.test(e.textContent);
      });
      if (!vis) { todas = false; console.log('  AVISO SUMIU em ' + v + ' (' + arq + ')'); }
    }
    console.log((todas ? '  ok   ' : '  FALHA ') + arq + ': aviso presente nos ' + VISTAS.length + ' atalhos, inclusive após clique');
  }
  /* Imprimir o NUMERO de erros e esconder a mensagem fez este teste passar
     por verde com dois erros de pagina dentro. Numero nao se investiga. */
  console.log('erros: ' + (erros.length ? '\n  ' + erros.join('\n  ') : '0'));
  if (erros.length) process.exitCode = 1;
  await nav.close();
})();
