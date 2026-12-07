/* Zoom e arrasto do mapa, estilo Google Earth.
 *
 * Testa o que a refatoracao quebraria em silencio. O risco desta mudanca nao
 * e "o zoom nao funciona" -- isso qualquer um ve. O risco e:
 *   - o ponto sob o cursor escorregar (zoom nao ancorado);
 *   - os marcadores e rotulos crescerem junto com o mapa, virando bolhas;
 *   - o arrasto ser lido como clique e abrir a ficha de quem passou por baixo.
 * Nenhum dos tres levanta erro no console.
 */
const { chromium } = require('playwright');

const path = require('path');
/* Raiz do repositorio, deduzida do proprio arquivo: assim o teste roda em
   qualquer clone, nao so na maquina onde foi escrito. */
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/';

/* Por omissao testa o site normal; passe um caminho para testar o arquivo
   unico do pendrive, que e empacotado por outro programa e pode quebrar
   sozinho:  node testa_zoom.js site/sinal-verde-offline.html             */
const ALVO = RAIZ + (process.argv[2] || 'site/mapa.html');

let falhas = 0, feitos = 0;
function ok(cond, nome, extra){
  feitos++;
  if(cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}
const perto = (a, b, tol) => Math.abs(a - b) <= tol;

(async () => {
  const navegador = await chromium.launch();
  const pag = await navegador.newPage({ viewport: { width: 1280, height: 820 } });
  const erros = [];
  pag.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  pag.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));

  console.log('alvo: ' + ALVO);
  await pag.goto(ALVO + '#regiao');
  await pag.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(), null, { timeout: 15000 });
  await pag.waitForTimeout(600);

  const caixa = await pag.locator('#mapa').boundingBox();
  const cx = Math.round(caixa.x + caixa.width / 2);
  const cy = Math.round(caixa.y + caixa.height / 2);

  // ---------------------------------------------------------------- 1. roda
  console.log('\n[1] roda do mouse');
  const antes = await pag.evaluate(() => SV.nav.vb());
  await pag.mouse.move(cx, cy);
  await pag.mouse.wheel(0, -400);
  await pag.waitForTimeout(150);
  const depois = await pag.evaluate(() => SV.nav.vb());
  ok(depois.w < antes.w * 0.95, 'rolar para cima aproxima',
     `w ${antes.w.toFixed(4)} -> ${depois.w.toFixed(4)}`);

  await pag.mouse.wheel(0, 400);
  await pag.waitForTimeout(150);
  const volta = await pag.evaluate(() => SV.nav.vb());
  ok(perto(volta.w, antes.w, antes.w * 0.02), 'rolar para baixo afasta de volta',
     `w ${antes.w.toFixed(4)} -> ${volta.w.toFixed(4)}`);

  // -------------------------------------------- 2. zoom ancorado no cursor
  console.log('\n[2] o ponto sob o cursor fica parado');
  const alvoX = Math.round(caixa.x + caixa.width * 0.72);
  const alvoY = Math.round(caixa.y + caixa.height * 0.30);
  await pag.mouse.move(alvoX, alvoY);
  const geoAntes = await pag.evaluate(([x, y]) => SV.nav.emVB(x, y), [alvoX, alvoY]);
  await pag.mouse.wheel(0, -600);
  await pag.waitForTimeout(150);
  const geoDepois = await pag.evaluate(([x, y]) => SV.nav.emVB(x, y), [alvoX, alvoY]);
  const vbz = await pag.evaluate(() => SV.nav.vb());
  // tolerancia: 0,5% da largura visivel, ou seja meio por cento da tela
  const tol = vbz.w * 0.005;
  ok(perto(geoAntes.x, geoDepois.x, tol) && perto(geoAntes.y, geoDepois.y, tol),
     'a coordenada sob o ponteiro nao escorrega',
     `dx=${(geoDepois.x - geoAntes.x).toExponential(2)} dy=${(geoDepois.y - geoAntes.y).toExponential(2)} tol=${tol.toExponential(2)}`);

  // ------------------------------- 3. marcadores e rotulos nao incham
  console.log('\n[3] marcadores e rotulos ficam do mesmo tamanho em pixel');
  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(200);
  const medir = () => pag.evaluate(() => {
    const svg = document.getElementById('mapa');
    const c = svg.querySelector('circle[data-rpx]');
    const t = svg.querySelector('text[data-fpx]');
    return {
      raio: c ? c.getBoundingClientRect().width : null,
      fonte: t ? parseFloat(getComputedStyle(t).fontSize) : null,
      rpx: c ? +c.dataset.rpx : null
    };
  });
  const m0 = await medir();
  await pag.evaluate(() => SV.nav.zoom(1 / 8, { x: SV.nav.vb().x + SV.nav.vb().w / 2,
                                                y: SV.nav.vb().y + SV.nav.vb().h / 2 }));
  await pag.waitForTimeout(200);
  const m1 = await medir();
  ok(m0.raio !== null && m1.raio !== null, 'ha marcador e rotulo para medir');
  ok(perto(m0.raio, m1.raio, 1.2), 'o raio do marcador nao muda com 8x de zoom',
     `${m0.raio && m0.raio.toFixed(2)}px -> ${m1.raio && m1.raio.toFixed(2)}px`);
  ok(perto(m0.fonte, m1.fonte, 1.2), 'o corpo da fonte do rotulo nao muda',
     `${m0.fonte && m0.fonte.toFixed(2)}px -> ${m1.fonte && m1.fonte.toFixed(2)}px`);
  ok(m0.raio !== null && perto(m0.raio, m0.rpx * 2, 2),
     'o raio desenhado bate com o declarado em pixel',
     `rpx=${m0.rpx} => esperado ~${m0.rpx * 2}px, medido ${m0.raio && m0.raio.toFixed(2)}px`);

  // ------------------------------------------------------- 4. limites
  console.log('\n[4] limites de zoom');
  for (let i = 0; i < 40; i++) await pag.evaluate(() => SV.nav.zoom(0.5, { x: SV.nav.vb().x, y: SV.nav.vb().y }));
  const fundo = await pag.evaluate(() => ({ vb: SV.nav.vb(), base: SV.nav.base(),
                                            max: SV.nav.ZOOM_MAX, min: SV.nav.ZOOM_MIN }));
  ok(fundo.vb.w > 0 && isFinite(fundo.vb.w), 'aproximar sem parar nao degenera o viewBox',
     `w=${fundo.vb.w}`);
  ok(fundo.vb.w >= fundo.base.w / fundo.max * 0.999,
     `o limite de aproximacao (${fundo.max}x) e respeitado`,
     `w=${fundo.vb.w.toExponential(3)} minimo=${(fundo.base.w / fundo.max).toExponential(3)}`);
  // a 200x a vista mais fechada ainda mostra dezenas de metros, nao
  // centimetros: e o que justifica o numero escolhido
  ok(fundo.base.w / fundo.max * 111320 > 25,
     'no limite ainda se enxergam dezenas de metros',
     `${(fundo.base.w / fundo.max * 111320).toFixed(1)} m de ponta a ponta`);
  await pag.evaluate(() => SV.nav.reenquadra());
  for (let i = 0; i < 40; i++) await pag.evaluate(() => SV.nav.zoom(2, { x: SV.nav.vb().x, y: SV.nav.vb().y }));
  const teto = await pag.evaluate(() => ({ vb: SV.nav.vb(), base: SV.nav.base(),
                                           min: SV.nav.ZOOM_MIN }));
  ok(teto.vb.w <= teto.base.w * teto.min * 1.001, 'o limite de afastamento e respeitado',
     `w=${teto.vb.w.toFixed(4)} maximo=${(teto.base.w * teto.min).toFixed(4)}`);

  // ------------------------------------------------- 5. botao reenquadrar
  console.log('\n[5] botao reenquadrar');
  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(250);
  ok(!(await pag.locator('#reset').evaluate(e => e.classList.contains('visivel'))),
     'escondido no enquadramento inicial');
  await pag.mouse.move(cx, cy);
  await pag.mouse.wheel(0, -500);
  await pag.waitForTimeout(250);
  ok(await pag.locator('#reset').evaluate(e => e.classList.contains('visivel')),
     'aparece depois do zoom');
  await pag.click('#reset');
  await pag.waitForTimeout(250);
  const reposto = await pag.evaluate(() => ({ vb: SV.nav.vb(), base: SV.nav.base() }));
  ok(perto(reposto.vb.w, reposto.base.w, 1e-9) && perto(reposto.vb.x, reposto.base.x, 1e-9),
     'o clique devolve o enquadramento exato');
  ok(!(await pag.locator('#reset').evaluate(e => e.classList.contains('visivel'))),
     'e o botao se esconde de novo');

  // ------------------------------------------------- 6. botoes + / - / teclado
  console.log('\n[6] botoes e teclado');
  const b0 = await pag.evaluate(() => SV.nav.vb().w);
  await pag.click('#maisperto');
  await pag.waitForTimeout(150);
  const b1 = await pag.evaluate(() => SV.nav.vb().w);
  ok(b1 < b0 * 0.95, 'o botao + aproxima', `${b0.toFixed(4)} -> ${b1.toFixed(4)}`);
  await pag.click('#maislonge');
  await pag.waitForTimeout(150);
  ok(perto(await pag.evaluate(() => SV.nav.vb().w), b0, b0 * 0.01), 'o botao - desfaz');
  await pag.keyboard.press('Equal');
  await pag.waitForTimeout(150);
  ok((await pag.evaluate(() => SV.nav.vb().w)) < b0 * 0.95, 'a tecla + aproxima');
  await pag.keyboard.press('Digit0');
  await pag.waitForTimeout(150);
  ok(perto(await pag.evaluate(() => SV.nav.vb().w), b0, b0 * 0.01), 'a tecla 0 reenquadra');
  const px0 = await pag.evaluate(() => SV.nav.vb().x);
  await pag.keyboard.press('ArrowRight');
  await pag.waitForTimeout(150);
  ok((await pag.evaluate(() => SV.nav.vb().x)) > px0, 'a seta direita move o mapa');

  // ------------------------------------------------------------ 7. arrasto
  console.log('\n[7] arrasto');
  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(200);
  const a0 = await pag.evaluate(() => SV.nav.vb());
  const esc = await pag.evaluate(() => SV.nav.escala());
  await pag.mouse.move(cx, cy);
  await pag.mouse.down();
  await pag.mouse.move(cx - 200, cy, { steps: 12 });
  await pag.mouse.up();
  await pag.waitForTimeout(200);
  const a1 = await pag.evaluate(() => SV.nav.vb());
  ok(a1.x > a0.x, 'arrastar para a esquerda revela o que esta a direita',
     `x ${a0.x.toFixed(4)} -> ${a1.x.toFixed(4)}`);
  ok(perto(a1.x - a0.x, 200 / esc, 200 / esc * 0.12),
     'o mapa acompanha o cursor 1:1',
     `deslocou ${(a1.x - a0.x).toFixed(4)}, esperado ~${(200 / esc).toFixed(4)}`);
  ok(perto(a1.w, a0.w, 1e-9), 'arrastar nao mexe no zoom');

  // ------------------------- 8. arrasto nao vira clique; clique ainda clica
  console.log('\n[8] arrasto sobre um marcador nao abre a ficha dele');
  /* Precisa ser um marcador CLICAVEL. Os clicaveis se marcam com
     cursor:pointer; os decorativos (vertices de rota, pontos de 3 px)
     herdam o `grab` do SVG. Medir num decorativo faria a primeira
     assercao passar sem querer: o painel nao mudaria de todo jeito. */
  const centroClicavel = () => pag.evaluate(() => {
    const svg = document.getElementById('mapa');
    const todos = [...svg.querySelectorAll('circle[data-rpx]')];
    const c = todos.find(e => getComputedStyle(e).cursor === 'pointer');
    if (!c) return null;
    const r = c.getBoundingClientRect();
    return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2),
             n: todos.length };
  });

  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(250);
  const alvo1 = await centroClicavel();
  ok(alvo1 !== null, 'existe marcador clicavel na vista');
  const tituloAntes = await pag.locator('#painel').innerText();

  await pag.mouse.move(alvo1.x, alvo1.y);
  await pag.mouse.down();
  await pag.mouse.move(alvo1.x - 150, alvo1.y + 40, { steps: 10 });
  await pag.mouse.up();
  await pag.waitForTimeout(250);
  ok((await pag.locator('#painel').innerText()) === tituloAntes,
     'o painel nao muda quando o gesto foi arrasto');

  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(250);
  const alvo2 = await centroClicavel();
  await pag.mouse.click(alvo2.x, alvo2.y);
  await pag.waitForTimeout(300);
  const painelDepois = await pag.locator('#painel').innerText();
  ok(painelDepois !== tituloAntes,
     'mas um clique parado ainda abre a ficha',
     'painel segue em: ' + JSON.stringify(painelDepois.slice(0, 60)));

  // e um micro-tremor de 2 px ainda conta como clique, nao como arrasto
  await pag.click('[data-vista="regiao"]');
  await pag.waitForTimeout(900);
  const alvo3 = await centroClicavel();
  const base3 = await pag.locator('#painel').innerText();
  await pag.mouse.move(alvo3.x, alvo3.y);
  await pag.mouse.down();
  await pag.mouse.move(alvo3.x + 2, alvo3.y + 1);
  await pag.mouse.up();
  await pag.waitForTimeout(300);
  ok((await pag.locator('#painel').innerText()) !== base3,
     'tremor de 2 px no dedo ainda abre a ficha');

  // ------------------------------------------------------------- 9. pinca
  console.log('\n[9] pinca de dois dedos');
  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(200);
  const p0 = await pag.evaluate(() => SV.nav.vb().w);
  await pag.evaluate(([x, y]) => {
    const svg = document.getElementById('mapa');
    const ev = (tipo, id, cx, cy) => svg.dispatchEvent(new PointerEvent(tipo, {
      pointerId: id, clientX: cx, clientY: cy, bubbles: true,
      pointerType: 'touch', isPrimary: id === 1
    }));
    ev('pointerdown', 1, x - 40, y); ev('pointerdown', 2, x + 40, y);
    for (let i = 1; i <= 10; i++) {
      ev('pointermove', 1, x - 40 - i * 12, y);
      ev('pointermove', 2, x + 40 + i * 12, y);
    }
    ev('pointerup', 1, x - 160, y); ev('pointerup', 2, x + 160, y);
  }, [cx, cy]);
  await pag.waitForTimeout(200);
  const p1 = await pag.evaluate(() => SV.nav.vb().w);
  ok(p1 < p0 * 0.9, 'afastar os dedos aproxima o mapa',
     `${p0.toFixed(4)} -> ${p1.toFixed(4)}`);

  // --------------------------------------- 10. as quatro vistas e a grade
  console.log('\n[10] as quatro vistas');
  for (const v of ['minas', 'regiao', 'antonio', 'aguafria']) {
    await pag.click(`[data-vista="${v}"]`);
    await pag.waitForTimeout(900);
    const est = await pag.evaluate(() => ({
      grade: document.getElementById('grade').classList.contains('ativa'),
      nav: getComputedStyle(document.getElementById('navmapa')).display,
      vb: SV.nav.vb()
    }));
    if (est.grade) {
      ok(est.nav === 'none', `${v}: controles escondidos na grade de cartoes`);
    } else {
      ok(est.nav !== 'none', `${v}: controles visiveis`);
      ok(est.vb && est.vb.w > 0 && est.vb.h > 0, `${v}: viewBox positivo`,
         est.vb && `w=${est.vb.w} h=${est.vb.h}`);
      await pag.mouse.move(cx, cy);
      await pag.mouse.wheel(0, -300);
      await pag.waitForTimeout(150);
      const z = await pag.evaluate(() => SV.nav.vb().w);
      ok(z < est.vb.w * 0.97, `${v}: a roda aproxima`);
      await pag.evaluate(() => SV.nav.reenquadra());
    }
  }

  // ----------------------------------------- 11. trocar de vista reenquadra
  console.log('\n[11] trocar de vista reenquadra');
  await pag.click('[data-vista="regiao"]');
  await pag.waitForTimeout(900);
  await pag.mouse.move(cx, cy);
  await pag.mouse.wheel(0, -700);
  await pag.waitForTimeout(200);
  await pag.click('[data-vista="antonio"]');
  await pag.waitForTimeout(900);
  const trocou = await pag.evaluate(() => ({ vb: SV.nav.vb(), base: SV.nav.base() }));
  ok(perto(trocou.vb.w, trocou.base.w, trocou.base.w * 1e-6),
     'a vista nova comeca no proprio enquadramento, nao no zoom da anterior');

  console.log('\nerros de console: ' + (erros.length ? '\n  ' + erros.join('\n  ') : 'nenhum'));
  if (erros.length) falhas += erros.length;

  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  await navegador.close();
  process.exit(falhas ? 1 : 0);
})();
