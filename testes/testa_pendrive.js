const { chromium } = require('playwright');
const fs = require('fs'), os = require('os'), path = require('path');

/* O teste copia o arquivo unico para uma pasta vazia e temporaria antes de
   abrir. E o ponto inteiro: no pendrive ele nao tem site/dados/ ao lado. Se
   abrisse de dentro do repositorio, um <script src> esquecido acharia o
   vizinho e o teste passaria mentindo. */
const ORIGEM = path.resolve(__dirname, '..', 'site', 'sinal-verde-offline.html');
const PENDRIVE = fs.mkdtempSync(path.join(os.tmpdir(), 'pendrive-'));
fs.copyFileSync(ORIGEM, path.join(PENDRIVE, 'sinal-verde-offline.html'));

(async () => {
  const nav = await chromium.launch();
  // offline de verdade: qualquer requisicao de rede e bloqueada
  const ctx = await nav.newContext({ viewport: { width: 1180, height: 820 }, offline: true });
  const pg = await ctx.newPage();
  const erros = [], rede = [];
  pg.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  pg.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));
  pg.on('request', r => { if (!r.url().startsWith('file:')) rede.push(r.url()); });

  console.log('pendrive simulado em ' + PENDRIVE);
  await pg.goto('file://' + path.join(PENDRIVE, 'sinal-verde-offline.html'),
                { waitUntil: 'load' });
  await pg.waitForTimeout(1500);

  for (const v of ['minas','regiao','cidade','centro','antonio','aguafria']) {
    await pg.click('button[data-vista="' + v + '"]');
    await pg.waitForTimeout(1000);
    const i = await pg.evaluate(() => ({
      paths: document.querySelectorAll('#mapa path').length,
      circles: document.querySelectorAll('#mapa circle').length,
      cartoes: document.querySelectorAll('#grade .cartao').length,
      painel: (document.querySelector('#painel h2')||{}).textContent }));
    console.log('  %s → paths=%d circles=%d cartoes=%d | %s',
      v.padEnd(9), i.paths, i.circles, i.cartoes, i.painel);
  }

  // alternar para a ficha embutida e usar um botão dela.
  // Era um botao solto, #alternar; virou a aba "Ficha" quando o site
  // passou a ter duas paginas. No arquivo unico as duas barras de aba
  // (a do mapa e a da ficha) viram .ir-ficha / .ir-mapa.
  await pg.click('header .ir-ficha');
  await pg.waitForTimeout(600);
  const f = await pg.evaluate(() => ({
    visivel: !document.getElementById('pagina-ficha').hidden,
    h1: (document.querySelector('#pagina-ficha h1')||{}).textContent,
    botoes: document.querySelectorAll('#pagina-ficha .vermapa').length }));
  console.log('\n  ficha embutida: visível=%s  h1=%s  botões=%d', f.visivel, f.h1, f.botoes);
  await pg.screenshot({ path: '/tmp/claude-0/s/428906675735/scratchpad/offline-ficha.png', scale:'css' });

  await pg.click('#pagina-ficha #deslizamento .vermapa');
  await pg.waitForTimeout(1400);
  const d = await pg.evaluate(() => ({
    fichaEscondida: document.getElementById('pagina-ficha').hidden,
    aba: (document.querySelector('nav button[aria-current="true"]')||{}).textContent,
    paths: document.querySelectorAll('#mapa path').length,
    camadaLigada: (document.querySelector('#camadas input')||{}).checked }));
  console.log('  botão de deslizamento → aba=%s paths=%d camada=%s fichaEscondida=%s',
    d.aba, d.paths, d.camadaLigada, d.fichaEscondida);

  console.log('\n  requisições de rede: ' + rede.length + (rede.length ? ' → ' + rede.slice(0,3) : ' (nenhuma)'));
  console.log('  erros: ' + erros.length);
  [...new Set(erros)].slice(0,8).forEach(e => console.log('    ! ' + e));
  await nav.close();
})();
