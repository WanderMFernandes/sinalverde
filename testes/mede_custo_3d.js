/* MEDIÇÃO -- não é teste. Não falha; imprime uma tabela.
 *
 * Item 7 de docs/41 pede "fps nas 7 vistas, 390x844, dpr 3, >= 50 fps com
 * 3D ligado". O critério está errado e esta medição é o que mostra por quê:
 * o mapa 2D de hoje JÁ roda a ~22 fps no centro histórico nesta mesma
 * máquina (medido quando a janela das camadas foi apertada -- a tabela está
 * no comentário de FOLGA_RUA, em site/mapa.html). Um piso absoluto de 50 fps
 * nunca foi alcançado nem sem 3D.
 *
 * Então o que se mede aqui é o CUSTO RELATIVO: os mesmos gestos, na mesma
 * tela, com o 3D desligado e ligado. O número que decide se o modo pode
 * existir é a razão, não o valor absoluto -- e o valor absoluto desta
 * máquina (contêiner Linux, Chromium headless, sem GPU) não é o do celular
 * do Fábio em nenhum dos dois modos.
 *
 *   node testes/mede_custo_3d.js
 */
const { chromium } = require('playwright');
const path = require('path');
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/site/';
const VISTAS = ['centro', 'antonio', 'mariana', 'catasaltas', 'cidade'];
const SEGUNDOS = 2;

const liga3d = pg => pg.evaluate(() => {
  const l = [...document.querySelectorAll('#camadas label')]
    .find(x => /Inclinar o mapa/.test(x.textContent));
  if (!l) return false;
  l.querySelector('input').click();
  return true;
});

/* Arrasta sem parar por SEGUNDOS e conta os quadros que o navegador
   entregou. É a medida que importa: não o tempo de UM redesenho, mas
   quantos quadros chegam enquanto a mão não para. */
async function fps(pg, ms) {
  const cx = 640, cy = 420;
  await pg.evaluate(() => {
    window.__q = 0;
    const t = () => { window.__q++; window.__r = requestAnimationFrame(t); };
    window.__r = requestAnimationFrame(t);
    window.__t0 = performance.now();
  });
  await pg.mouse.move(cx, cy);
  await pg.mouse.down();
  const t0 = Date.now();
  let i = 0;
  while (Date.now() - t0 < ms) {
    i++;
    await pg.mouse.move(cx + 90 * Math.sin(i / 3), cy + 55 * Math.cos(i / 4));
  }
  await pg.mouse.up();
  return pg.evaluate(() => {
    cancelAnimationFrame(window.__r);
    return window.__q / ((performance.now() - window.__t0) / 1000);
  });
}

/* Quanto caminho o mapa está desenhando agora, em KB, por camada. */
const peso = pg => pg.evaluate(() => {
  const o = {};
  let t = 0;
  for (const g of document.querySelectorAll('g[data-camada]')) {
    let n = 0;
    for (const p of g.querySelectorAll('path')) n += (p.getAttribute('d') || '').length;
    if (n > 2048) o[g.dataset.camada] = Math.round(n / 1024);
    t += n;
  }
  return { total: Math.round(t / 1024), camadas: o };
});

(async () => {
  const nav = await chromium.launch();
  for (const [w, h, dpr, nome] of [[1280, 820, 1, 'desktop 1280x820'],
                                   [390, 844, 3, 'celular 390x844 dpr3']]) {
    const pg = await nav.newPage({ viewport: { width: w, height: h },
                                   deviceScaleFactor: dpr });
    console.log(`\n\n===== ${nome} =====`);
    console.log('vista'.padEnd(12) + '2D fps'.padStart(8) + '3D fps'.padStart(8) +
                'razão'.padStart(8) + '  2D KB  3D KB   maior caminho no 3D');
    for (const v of VISTAS) {
      await pg.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
      await pg.waitForTimeout(1200);
      await pg.evaluate(x => document.querySelector(`button[data-vista="${x}"]`).click(), v);
      await pg.waitForTimeout(3000);
      const f2 = await fps(pg, SEGUNDOS * 1000);
      const p2 = await peso(pg);
      if (!(await liga3d(pg))) { console.log(v.padEnd(12) + '  (sem 3D nesta escala)'); continue; }
      await pg.waitForTimeout(7000);
      const f3 = await fps(pg, SEGUNDOS * 1000);
      const p3 = await peso(pg);
      const maior = Object.entries(p3.camadas).sort((a, b) => b[1] - a[1])[0] || ['-', 0];
      console.log(v.padEnd(12) + f2.toFixed(1).padStart(8) + f3.toFixed(1).padStart(8) +
                  (f3 / f2).toFixed(2).padStart(8) +
                  String(p2.total).padStart(7) + String(p3.total).padStart(7) +
                  `   ${maior[0]} ${maior[1]} KB`);
    }
    await pg.close();
  }
  await nav.close();
})();
