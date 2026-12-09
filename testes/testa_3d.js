/* O modo 3D: a projeção oblíqua e o interruptor que a liga.
 *
 * Por que este arquivo existe. Inclinar o mapa é mudar a projeção, e a
 * projeção é o funil por onde passam as 26 camadas. Um defeito aqui não dá
 * erro de console -- dá uma tela branca, ou um mapa achatado, ou uma camada
 * que some. Os dois defeitos reais desta implementação foram exatamente
 * assim, e nenhum dos dois apareceu no console:
 *
 *   1. a geometria foi para o espaço inclinado e a CÂMERA ficou no plano:
 *      tela vazia. Quem denunciou foi o selo do 3D, acusando "borda da área
 *      medida" no meio de Antônio Pereira;
 *   2. quatro caches de coordenada de tela sobreviveram à troca de
 *      projeção: a mancha e as ruas inclinaram e as CURVAS DE NÍVEL
 *      sumiram, porque a janela delas era comparada com caixas calculadas
 *      no espaço plano.
 *
 * Então o que este teste guarda é:
 *
 *   1. 2D é o padrão, e quem não liga não baixa a grade;
 *   2. o interruptor existe abaixo da escala de município e NÃO acima;
 *   3. ligando, o mapa continua na tela e todas as camadas continuam
 *      desenhadas -- é o defeito 1 e o defeito 2, juntos;
 *   4. o selo com o exagero está na tela em 100% dos quadros em que o modo
 *      está ligado. Isto é regra do plano, não estética: sem o exagero
 *      escrito o desenho mente sobre a inclinação da encosta;
 *   5. a projeção é a do plano: sx não muda, sy encolhe por sen(θ) e o
 *      terreno levanta;
 *   6. desligar devolve o mapa ao estado de antes;
 *   7. o dado continua honesto: alturaEm devolve null onde não há terreno,
 *      e nunca o remendo que o desenho usa.
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const PROJ = path.resolve(__dirname, '..');
const RAIZ = 'file://' + PROJ + '/site/';

let falhas = 0, feitos = 0;
function ok(cond, nome, extra) {
  feitos++;
  if (cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}
const liga3d = pg => pg.evaluate(() => {
  const l = [...document.querySelectorAll('#camadas label')]
    .find(x => /Inclinar o mapa/.test(x.textContent));
  if (!l) return false;
  l.querySelector('input').click();
  return true;
});
/* A fração do palco que tem mapa desenhado, contada em PIXEL. Tira uma
   foto do <svg>, devolve para dentro da própria página e conta no canvas os
   pixels que não são o branco do fundo. É o único jeito de distinguir
   "desenhou" de "desenhou fora da tela" -- e foi para pegar isso que esta
   função existe. */
async function tinta(pg) {
  const png = await pg.locator('#mapa').screenshot();
  return pg.evaluate(async b64 => {
    const img = new Image();
    await new Promise(r => { img.onload = r; img.src = 'data:image/png;base64,' + b64; });
    const cv = document.createElement('canvas');
    cv.width = img.naturalWidth; cv.height = img.naturalHeight;
    const cx = cv.getContext('2d');
    cx.drawImage(img, 0, 0);
    const d = cx.getImageData(0, 0, cv.width, cv.height).data;
    let n = 0, t = 0;
    for (let k = 0; k < d.length; k += 4) {
      t++;
      // o fundo do palco é claro e uniforme; qualquer traço se afasta dele
      if (d[k + 3] > 8 && (255 - d[k]) + (255 - d[k + 1]) + (255 - d[k + 2]) > 24) n++;
    }
    return n / t;
  }, png.toString('base64'));
}

const camadasDesenhadas = pg => pg.evaluate(() =>
  [...document.querySelectorAll('g[data-camada]')]
    .filter(g => g.childElementCount > 0 && getComputedStyle(g).display !== 'none')
    .map(g => g.dataset.camada).sort());

(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 800 } });
  const erros = [], baixados = [];
  pg.on('pageerror', e => erros.push(e.message));
  pg.on('console', m => m.type() === 'error' && erros.push('console: ' + m.text()));
  pg.on('request', r => { if (/relevo3d\.js/.test(r.url())) baixados.push(r.url()); });

  await pg.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
  await pg.waitForTimeout(1500);

  /* ================================================================
     [1] 2D É O PADRÃO, E QUEM NÃO LIGA NÃO PAGA
     ----------------------------------------------------------------
     "normal é 2d para evitar travamento" -- é a primeira das três regras
     de docs/41 A.1, e a terceira é esta linha de `baixados`. */
  console.log('\n[1] 2D é o padrão e quem não liga não baixa a grade');
  const ini = await pg.evaluate(() => SV.nav.tresD());
  ok(ini.ligado === false && ini.pronto === false, 'o mapa abre em 2D',
     JSON.stringify(ini));
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(2500);
  ok(baixados.length === 0,
     'nenhum pedido de relevo3d.js antes de alguém ligar', baixados.join(' '));

  /* ================================================================
     [2] O INTERRUPTOR APARECE ONDE DEVE, E SÓ ALI
     ---------------------------------------------------------------- */
  console.log('\n[2] o interruptor aparece abaixo da escala de município');
  const temSwitch = () => pg.evaluate(() => !![...document.querySelectorAll('#camadas label')]
    .find(x => /Inclinar o mapa/.test(x.textContent)));
  const km = () => pg.evaluate(() => SV.nav.km());
  ok(await temSwitch(), 'em Antônio Pereira (' + Math.round(await km()) + ' km) o interruptor está lá');
  for (const [vista, espera] of [['minas', false], ['regiao', false], ['cidade', true]]) {
    await pg.evaluate(v => document.querySelector('button[data-vista="' + v + '"]').click(), vista);
    await pg.waitForTimeout(2500);
    const k = Math.round(await km());
    ok(await temSwitch() === espera,
       `em "${vista}" (${k} km) o interruptor ${espera ? 'está' : 'NÃO está'} lá`);
  }

  /* ================================================================
     [3] LIGANDO, O MAPA CONTINUA NA TELA E AS CAMADAS CONTINUAM LÁ
     ----------------------------------------------------------------
     Este é o teste que teria pegado os dois defeitos. Compara o conjunto
     de camadas desenhadas antes e depois: a lista tem de ser a MESMA, a
     menos do sombreado, que é imagem e não drapeja. */
  console.log('\n[3] ligando, o mapa continua na tela e as camadas também');
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(2500);
  const antes = await camadasDesenhadas(pg);
  const basePintado = await tinta(pg);
  const vbAntes = await pg.evaluate(() => document.getElementById('mapa').getAttribute('viewBox'));
  ok(await liga3d(pg), 'o interruptor foi clicado');
  await pg.waitForTimeout(7000);
  const d = await pg.evaluate(() => SV.nav.tresD());
  ok(d.ligado && d.pronto && !d.erro, 'a grade chegou e o modo está ativo', JSON.stringify(d));
  ok(baixados.length === 1, 'relevo3d.js foi baixado UMA vez', String(baixados.length));
  const depois = await camadasDesenhadas(pg);
  const sumiram = antes.filter(c => depois.indexOf(c) < 0);
  ok(sumiram.length === 0 || (sumiram.length === 1 && sumiram[0] === 'relevo'),
     'nenhuma camada sumiu ao inclinar (o sombreado pode sair: é imagem)',
     'sumiram: ' + JSON.stringify(sumiram));
  ok(depois.indexOf('curvas') >= 0,
     'as curvas de nível continuam desenhadas (o defeito dos caches)');
  /* E o mapa está NA TELA. Esta é a verificação que teria pegado o defeito
     1, e ela conta PIXEL, não caixa envolvente: a geometria pode ter caixa
     perto do quadro e mesmo assim não desenhar um traço visível, e foi
     exatamente nesse vão que a tela branca se escondeu.

     "Pintado" é o pixel que difere do branco do palco. Em 2D este mesmo
     recorte dá a linha de base: o 3D não pode cair para perto de zero. */
  const pintado = Math.round(await tinta(pg) * 1000) / 10;
  ok(pintado > basePintado * 0.5,
     'o mapa está na tela depois de inclinar (contagem de pixel)',
     `pintado 2D ${(basePintado * 100).toFixed(1)}%, 3D ${pintado}%`);
  /* E a câmera mudou de espaço: o y do viewBox encolhe por sen(31°). */
  const vbDepois = await pg.evaluate(() => document.getElementById('mapa').getAttribute('viewBox'));
  const yA = +vbAntes.split(/\s+/)[1], yD = +vbDepois.split(/\s+/)[1];
  ok(Math.abs(yD / yA - d.sen) < 0.02,
     'o eixo y da câmera passou a valer sen(θ) do que valia',
     `${yA.toFixed(3)} -> ${yD.toFixed(3)}, razão ${(yD / yA).toFixed(4)}, sen ${d.sen.toFixed(4)}`);

  /* ================================================================
     [4] O EXAGERO ESTÁ NA TELA. SEMPRE.
     ----------------------------------------------------------------
     docs/41: "exagero vertical ... TEM de estar escrito na tela. Sem isso
     o desenho mente sobre a inclinação da encosta." Então o teste visita
     várias telas e exige o selo em todas, e exige que o número do selo
     seja o número que a projeção usa -- não um texto escrito à mão. */
  console.log('\n[4] o exagero está escrito na tela, em todas as telas');
  const selo = () => pg.evaluate(() => {
    const s = document.getElementById('selo3d');
    if (!s || s.hidden) return null;
    const c = s.getBoundingClientRect(), hd = document.getElementById('hud');
    const b = hd && !hd.hidden ? hd.getBoundingClientRect() : null;
    return { txt: s.innerText,
             visivel: c.width > 40 && c.height > 8 && c.top >= 0 &&
                      c.bottom <= innerHeight,
             /* Um aviso que cobre a resposta da HUD troca um defeito por
                outro. Aconteceu a 390 px, com o selo absoluto no palco. */
             cobreHud: !!b && !(c.right < b.left || c.left > b.right ||
                                c.bottom < b.top || c.top > b.bottom) };
  });
  for (const vista of ['antonio', 'centro', 'mariana', 'catasaltas', 'cidade']) {
    await pg.evaluate(v => document.querySelector('button[data-vista="' + v + '"]').click(), vista);
    await pg.waitForTimeout(2200);
    const s = await selo();
    const k = Math.round(await km());
    ok(!!s && s.visivel, `"${vista}" (${k} km): o selo está visível`, JSON.stringify(s));
    ok(!!s && s.txt.indexOf(String(d.exagero).replace('.', ',')) >= 0,
       `"${vista}": o selo diz o exagero que a projeção usa (${d.exagero})`,
       s ? s.txt.split('\n')[0] : '(sem selo)');
    ok(!!s && s.txt.indexOf(String(d.angulo)) >= 0,
       `"${vista}": o selo diz o ângulo da câmera (${d.angulo}°)`);
    ok(!!s && !s.cobreHud, `"${vista}": o selo não cobre a HUD`);
  }

  /* E no celular, que é onde o palco é pequeno e as caixas disputam o
     mesmo canto. Foi ali que o selo tapou o nome do lugar. */
  {
    const cel = await nav.newPage({ viewport: { width: 390, height: 844 } });
    await cel.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
    await cel.waitForTimeout(1800);
    await cel.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
    await cel.waitForTimeout(2500);
    await liga3d(cel);
    await cel.waitForTimeout(7000);
    const r = await cel.evaluate(() => {
      const s = document.getElementById('selo3d'), hd = document.getElementById('hud');
      if (!s || s.hidden) return { tem: false };
      const c = s.getBoundingClientRect();
      const b = hd && !hd.hidden ? hd.getBoundingClientRect() : null;
      return { tem: true, dentro: c.left >= 0 && c.right <= innerWidth && c.top >= 0,
               cobreHud: !!b && !(c.right < b.left || c.left > b.right ||
                                  c.bottom < b.top || c.top > b.bottom),
               txt: s.innerText.split('\n')[0] };
    });
    ok(r.tem && r.dentro, 'celular (390px): o selo está na tela inteiro', JSON.stringify(r));
    ok(r.tem && !r.cobreHud, 'celular (390px): o selo não cobre a HUD', JSON.stringify(r));
    await cel.close();
  }

  /* ================================================================
     [5] A PROJEÇÃO É A DO PLANO
     ----------------------------------------------------------------
     sx = px(lon)                          -- não muda
     sy = py(lat)·sen(θ) − h·exagero·cos(θ)/111320
     Conferido contra a própria grade, em dois pontos de altura MUITO
     diferente: se alguém trocar o sinal, o exagero ou o ângulo, a conta
     deixa de fechar. */
  console.log('\n[5] a projeção é a do plano, conferida contra a grade');
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(2200);
  const proj = await pg.evaluate(() => {
    const pts = [[-43.47476, -20.4304], [-43.5035, -20.3856], [-43.4283, -20.2694]];
    return pts.map(p => ({ lon: p[0], lat: p[1],
      y: SV.nav.yDe(p[0], p[1]), h: SV.nav.alturaDesenho(p[0], p[1]) }));
  });
  const hRefEstimado = proj.map(p =>
    // y = -lat·sen − (h − hRef)·exag·cos/111320  ->  hRef sai igual nos três
    p.h + (p.y + p.lat * d.sen) * 111320 / (d.exagero * d.cos));
  const espalha = Math.max.apply(null, hRefEstimado) - Math.min.apply(null, hRefEstimado);
  ok(espalha < 1,
     'a conta da projeção fecha nos três pontos com o mesmo plano de referência',
     'plano implícito: ' + hRefEstimado.map(v => v.toFixed(1)).join(' / ') + ' m');
  ok(hRefEstimado[0] > 400 && hRefEstimado[0] < 2100,
     'o plano de referência é uma altura real do terreno daqui',
     hRefEstimado[0].toFixed(0) + ' m');
  /* E o terreno mais alto fica ACIMA na tela que o mais baixo, na mesma
     latitude. Se o sinal estiver trocado o mapa vira de cabeça para baixo
     e nada mais no teste percebe. */
  const sobe = await pg.evaluate(() => {
    const lat = -20.30;
    let alto = null, baixo = null;
    for (let lon = -43.56; lon < -43.40; lon += 0.002) {
      const h = SV.nav.alturaEm(lon, lat);
      if (h === null) continue;
      if (!alto || h > alto.h) alto = { lon: lon, h: h, y: SV.nav.yDe(lon, lat) };
      if (!baixo || h < baixo.h) baixo = { lon: lon, h: h, y: SV.nav.yDe(lon, lat) };
    }
    return { alto: alto, baixo: baixo };
  });
  ok(sobe.alto && sobe.baixo && sobe.alto.y < sobe.baixo.y,
     'na mesma latitude, o terreno mais alto é desenhado mais acima',
     JSON.stringify(sobe));

  /* ================================================================
     [6] DESLIGAR DEVOLVE O MAPA
     ---------------------------------------------------------------- */
  console.log('\n[6] desligar devolve o mapa ao que era');
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(2200);
  await liga3d(pg);
  await pg.waitForTimeout(2500);
  const fim = await pg.evaluate(() => SV.nav.tresD());
  ok(fim.ligado === false, 'o modo desligou');
  ok((await selo()) === null, 'o selo sumiu junto');
  const voltou = await camadasDesenhadas(pg);
  /* Não "o sombreado voltou": a 7 km o sombreado NÃO desenha nem em 2D --
     a imagem entrega o turno à curva de nível por volta de 30 km, e quem
     decide isso é trocaRelevoKm(), medido do próprio pixel da imagem. A
     pergunta certa é se o conjunto voltou a ser o de antes. */
  const faltam = antes.filter(c => voltou.indexOf(c) < 0);
  const sobram = voltou.filter(c => antes.indexOf(c) < 0);
  ok(faltam.length === 0 && sobram.length === 0,
     'o conjunto de camadas desenhadas voltou a ser o de antes de inclinar',
     'faltam ' + JSON.stringify(faltam) + ', sobram ' + JSON.stringify(sobram));
  ok(Math.abs(await tinta(pg) - basePintado) < 0.03,
     'e a tela voltou a ter a mesma quantidade de mapa pintado');
  const vbFim = await pg.evaluate(() => document.getElementById('mapa').getAttribute('viewBox'));
  ok(Math.abs(+vbFim.split(/\s+/)[1] / yA - 1) < 0.05,
     'a câmera voltou ao espaço plano',
     `${yA.toFixed(3)} -> ${(+vbFim.split(/\s+/)[1]).toFixed(3)}`);

  /* ================================================================
     [7] O DADO CONTINUA HONESTO
     ----------------------------------------------------------------
     alturaEm é o DADO: null onde a grade não tem terreno. alturaDesenho é
     o DESENHO: interpola e, na falta, remenda. As duas não podem virar a
     mesma coisa -- se virarem, o mapa passa a afirmar altura onde não
     mediu nada, que é o defeito que o recorte existe para não cometer. */
  console.log('\n[7] o dado continua separado do desenho');
  await liga3d(pg);
  await pg.waitForTimeout(2500);
  const h = await pg.evaluate(() => {
    const fora = [-43.8008, -20.2535];   // sede de Itabirito: fora do recorte
    const dentro = [-43.5035, -20.3856]; // Praça Tiradentes
    return { foraDado: SV.nav.alturaEm(fora[0], fora[1]),
             foraDesenho: SV.nav.alturaDesenho(fora[0], fora[1]),
             dentroDado: SV.nav.alturaEm(dentro[0], dentro[1]),
             dentroDesenho: SV.nav.alturaDesenho(dentro[0], dentro[1]) };
  });
  ok(h.foraDado === null,
     'fora do recorte, o DADO diz que não sabe', String(h.foraDado));
  ok(typeof h.foraDesenho === 'number',
     'fora do recorte, o DESENHO ainda põe o traço em algum lugar',
     String(h.foraDesenho));
  ok(typeof h.dentroDado === 'number' && Math.abs(h.dentroDado - h.dentroDesenho) < 30,
     'dentro, dado e desenho concordam (a interpolação não desloca o terreno)',
     JSON.stringify(h));

  ok(erros.length === 0, 'nenhum erro de página em todo o percurso',
     erros.slice(0, 3).join(' | '));
  await nav.close();
  console.log(`\n${feitos - falhas}/${feitos} verificações passaram`);
  process.exit(falhas ? 1 : 0);
})();
