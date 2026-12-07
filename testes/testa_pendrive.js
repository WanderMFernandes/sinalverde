const { chromium } = require('playwright');
const fs = require('fs'), os = require('os'), path = require('path');

/* O teste copia o arquivo unico para uma pasta vazia e temporaria antes de
   abrir. E o ponto inteiro: no pendrive ele nao tem site/dados/ ao lado. Se
   abrisse de dentro do repositorio, um <script src> esquecido acharia o
   vizinho e o teste passaria mentindo. */
const ORIGEM = path.resolve(__dirname, '..', 'site', 'sinal-verde-offline.html');
const PENDRIVE = fs.mkdtempSync(path.join(os.tmpdir(), 'pendrive-'));
fs.copyFileSync(ORIGEM, path.join(PENDRIVE, 'sinal-verde-offline.html'));

/* Este arquivo era so impressao: media tudo, dizia "erros: 8" e saia com
   codigo 0. O roda.sh entao anunciava "tudo passou" com oito erros de
   console na tela do pendrive. Agora cada linha e uma checagem e o codigo
   de saida conta. */
let falhas = 0, feitos = 0;
function ok(cond, nome, extra){
  feitos++;
  if(cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}

(async () => {
  const nav = await chromium.launch();
  // offline de verdade: qualquer requisicao de rede e bloqueada
  const ctx = await nav.newContext({ viewport: { width: 1180, height: 820 }, offline: true });
  const pg = await ctx.newPage();
  const erros = [], rede = [];
  pg.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  pg.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));
  pg.on('request', r => { if (!r.url().startsWith('file:')) rede.push(r.url()); });

  console.log('\npendrive simulado em ' + PENDRIVE);
  await pg.goto('file://' + path.join(PENDRIVE, 'sinal-verde-offline.html'),
                { waitUntil: 'load' });
  await pg.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                           null, { timeout: 20000 });
  await pg.waitForTimeout(1200);

  console.log('\n[1] as seis vistas desenham');
  for (const v of ['minas','regiao','cidade','centro','antonio','aguafria']) {
    await pg.click('button[data-vista="' + v + '"]');
    await pg.waitForFunction(() => !SV.nav.voando(), null, { timeout: 9000 });
    await pg.waitForTimeout(900);
    const i = await pg.evaluate(() => ({
      paths: document.querySelectorAll('#mapa path').length,
      circles: document.querySelectorAll('#mapa circle').length,
      cartoes: document.querySelectorAll('#grade .cartao').length,
      painel: (document.querySelector('#painel h2')||{}).textContent }));
    ok(i.paths > 0 && !!i.painel, v + ': desenha e tem painel',
       JSON.stringify(i));
    console.log('       paths=%d circles=%d cartoes=%d | %s',
      i.paths, i.circles, i.cartoes, i.painel);
  }

  /* -------------------------------------------------------- [2] a HUD */
  /* A HUD vive do pacote "hud" (contornos, clima, altimetria). Esse
     pacote FALTAVA na lista do arquivo_unico.py: no pendrive a HUD abria
     muda -- nenhum erro de console, nenhuma pista de por que. Um pacote a
     menos nao levanta excecao; ele so nao aparece. Por isso a checagem
     olha o TEXTO, e nao a existencia da caixa. */
  console.log('\n[2] a HUD responde as tres perguntas, offline');
  for (const [v, cidade, chao] of [['centro', 'Ouro Preto', true],
                                   ['antonio', 'Antônio Pereira', true],
                                   ['mariana', 'Mariana', true]]) {
    await pg.click('button[data-vista="' + v + '"]');
    await pg.waitForFunction(() => !SV.nav.voando(), null, { timeout: 9000 });
    await pg.waitForTimeout(2200);
    const h = await pg.evaluate(() => {
      const e = document.getElementById('hud');
      return { escondida: e ? e.hidden : null,
               txt: e ? e.innerText.replace(/\s+/g, ' ').trim() : '',
               meses: e ? e.querySelectorAll('.tira .m').length : 0 };
    });
    ok(!h.escondida && h.txt.indexOf(cidade) >= 0,
       v + ': a HUD nomeia ' + cidade, h.txt.slice(0, 70));
    ok(h.meses === 12, v + ': e traz os 12 meses de chuva e frio',
       h.meses + ' células');
    if (chao) ok(/de [\d.]+ m a [\d.]+ m/.test(h.txt),
       v + ': e a altitude desta tela', h.txt.slice(0, 90));
    ok(!/undefined|NaN|\[object|null/.test(h.txt),
       v + ': sem valor cru na cara da pessoa', h.txt.slice(0, 90));
  }

  /* ---------------------------------------- [3] a ficha, dentro do arquivo */
  // Era um botao solto, #alternar; virou a aba "Ficha" quando o site
  // passou a ter duas paginas. No arquivo unico as duas barras de aba
  // (a do mapa e a da ficha) viram .ir-ficha / .ir-mapa.
  console.log('\n[3] a ficha embutida e a volta ao mapa');
  await pg.click('header .ir-ficha');
  await pg.waitForTimeout(600);
  const f = await pg.evaluate(() => ({
    visivel: !document.getElementById('pagina-ficha').hidden,
    h1: (document.querySelector('#pagina-ficha h1')||{}).textContent,
    botoes: document.querySelectorAll('#pagina-ficha .vermapa').length }));
  ok(f.visivel, 'a aba Ficha abre a seção da ficha');
  ok(f.h1 === 'Ouro Preto', 'com a ficha de Ouro Preto', f.h1);
  ok(f.botoes >= 3, 'e com botões "ver no mapa"', f.botoes + ' botões');
  await pg.screenshot({ path: '/tmp/claude-0/s/428906675735/scratchpad/offline-ficha.png', scale:'css' });

  await pg.click('#pagina-ficha #deslizamento .vermapa');
  await pg.waitForTimeout(1600);
  const d = await pg.evaluate(() => ({
    fichaEscondida: document.getElementById('pagina-ficha').hidden,
    paths: document.querySelectorAll('#mapa path').length,
    camadaLigada: (document.querySelector('#camadas input')||{}).checked }));
  ok(d.fichaEscondida && d.paths > 0,
     'o botão de deslizamento fecha a ficha e volta ao mapa', JSON.stringify(d));

  console.log('\n[4] e nada disso tocou a rede');
  ok(rede.length === 0, 'zero requisições de rede',
     rede.slice(0,3).join(', '));
  ok(erros.length === 0, 'zero erros de console',
     [...new Set(erros)].slice(0,5).join(' | '));

  await nav.close();
  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  process.exit(falhas ? 1 : 0);
})();
