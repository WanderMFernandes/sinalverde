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
     de camadas desenhadas antes e depois.

     O que SAI é fechado: só o sombreado (é imagem, não drapeja) e as
     curvas de nível. Uma representação do relevo por vez -- curva por cima
     de perfil, sem oclusão, vira uma malha que atravessa os morros e apaga
     a forma que o perfil acabou de construir. Qualquer outra camada que
     suma é defeito, e é o defeito dos caches.

     O que ENTRA é aberto, e a razão está medida: além do terreno, inclinar
     pode trazer conteúdo novo para o quadro, porque o relevo LEVANTA a
     geometria -- o que está acima do plano de referência sobe para dentro
     da tela. Em Antônio Pereira é a camada de deslizamento que aparece
     assim. Exigir "entra exatamente o terreno" seria exigir que a projeção
     não levantasse nada, que é o contrário do que ela faz. */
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
  const sumiram = antes.filter(c => depois.indexOf(c) < 0).sort();
  const chegaram = depois.filter(c => antes.indexOf(c) < 0).sort();
  ok(sumiram.every(c => c === 'curvas' || c === 'relevo'),
     'ao inclinar não some nada além do sombreado e das curvas',
     'sumiram: ' + JSON.stringify(sumiram));
  ok(sumiram.indexOf('curvas') >= 0,
     'as curvas saem (uma representação do relevo por vez)',
     'sumiram: ' + JSON.stringify(sumiram));
  ok(chegaram.indexOf('terreno') >= 0,
     'e entra o terreno em perfis',
     'chegaram: ' + JSON.stringify(chegaram));
  /* As outras continuam desenhadas. Era aqui que o defeito dos caches
     aparecia: mancha, ruas e fuga inclinavam e as curvas sumiam porque a
     janela delas era comparada com caixa calculada no espaço plano. Hoje
     as curvas saem de propósito, então quem guarda o defeito é a lista
     inteira que SOBROU. */
  for (const c of ['mancha', 'ruas', 'fuga', 'pontos'])
    if (antes.indexOf(c) >= 0)
      ok(depois.indexOf(c) >= 0, `"${c}" continua desenhada depois de inclinar`);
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

  /* ================================================================
     [8] A ROSA DOS VENTOS
     ----------------------------------------------------------------
     docs/41 (A.3) pede a rosa no 3D. O motivo que o plano dá ("o norte
     deixa de ser para cima") não vale para a projeção que foi construída
     -- ela não gira. O que a rosa tem de dizer é o que de fato muda: a
     ISOMETRIA acaba. Então o teste é esse: os dois braços carregam a MESMA
     distância e o braço norte tem de ser sen(31°) do braço leste. Se
     alguém desenhar os dois iguais, a rosa vira enfeite e passa a mentir.
     E a rosa não pode cobrir controle nenhum -- já cobriu o "Reenquadrar"
     na tela de 390 px, e é por isso que ela foi para dentro da coluna. */
  console.log('\n[8] a rosa dos ventos: os dois braços e a mesma distância');
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(2500);
  /* A seção [7] deixa o 3D LIGADO. Desliga explicitamente em vez de supor
     o estado: um teste que herda estado da seção de cima falha pelo motivo
     errado -- foi o que aconteceu na primeira execução deste bloco. */
  if ((await pg.evaluate(() => SV.nav.tresD().ligado))) {
    await liga3d(pg);
    await pg.waitForTimeout(1500);
  }
  const roseta = () => pg.evaluate(() => {
    const el = document.getElementById('rosa');
    if (el.hidden) return { visivel: false };
    const d = el.querySelector('path').getAttribute('d');
    // "M3.5 8.5V41.3H58.6M58.6 37.8v7"
    const m = d.match(/^M([\d.]+) ([\d.]+)V([\d.]+)H([\d.]+)/);
    const [x0, yTopo, yBase, xFim] = m.slice(1).map(Number);
    const r = el.getBoundingClientRect();
    const txt = [...el.querySelectorAll('text')].map(t => t.textContent);
    return {
      visivel: true, norte: yBase - yTopo, leste: xFim - x0, txt,
      caixa: { x: r.x, y: r.y, w: r.width, h: r.height },
      outros: ['#navmapa', '#camadas', '#canto-esquerdo', '#palco']
        .map(q => { const b = document.querySelector(q).getBoundingClientRect();
                    return { q, x: b.x, y: b.y, w: b.width, h: b.height }; }),
      aria: el.getAttribute('aria-label'), sen: SV.nav.tresD().sen, km: SV.nav.km()
    };
  });
  const semRosa = await roseta();
  ok(semRosa.visivel === false, 'em 2D não há rosa (a projeção é isométrica)');
  await liga3d(pg);
  await pg.waitForTimeout(3000);
  const r8 = await roseta();
  ok(r8.visivel === true, 'ligado o 3D, a rosa aparece');
  ok(r8.txt.length === 3 && r8.txt[0] === 'N' && r8.txt[1] === r8.txt[2],
     'o mesmo número nos dois braços -- é a comparação que a rosa existe para fazer',
     JSON.stringify(r8.txt));
  const razao = r8.norte / r8.leste;
  ok(Math.abs(razao - r8.sen) < 0.01,
     `o braço norte é sen(31°) do braço leste (${razao.toFixed(3)} vs ${r8.sen.toFixed(3)})`);
  ok(r8.leste > 38 && r8.leste < 92,
     'o braço leste fica na faixa que a escada 1-2-5 promete (40 a 90 px)',
     String(Math.round(r8.leste)));
  /* A distância escrita é a distância real? Converte o braço de volta a km
     pela mesma régua que a HUD usa, e compara com o rótulo. */
  const kmRotulo = r8.txt[2].endsWith('km')
    ? parseFloat(r8.txt[2].replace(',', '.'))
    : parseFloat(r8.txt[2]) / 1000;
  /* A régua: px por unidade de viewBox. NÃO é largura/vbw -- o <svg> é
     "xMidYMid meet", então a escala é o MENOR dos dois lados, e aqui quem
     manda é a altura. Medir pela largura dava 9% de erro e acusava a rosa
     de mentir; a rosa estava certa e a régua do teste é que estava errada.
     Refeita aqui a partir do atributo viewBox, sem usar nada do mapa. */
  const kmBraco = await pg.evaluate(l => {
    const el = document.querySelector('#mapa');
    const r = el.getBoundingClientRect();
    const [, , vw, vh] = el.getAttribute('viewBox').split(/\s+/).map(Number);
    const s = Math.min(r.width / vw, r.height / vh);
    return l / s * 111.320;
  }, r8.leste);
  ok(Math.abs(kmBraco - kmRotulo) / kmRotulo < 0.02,
     `o braço mede o que o rótulo diz (${kmBraco.toFixed(3)} km vs ${kmRotulo} km)`);
  ok(/norte é para cima/.test(r8.aria) && /1,9 vezes/.test(r8.aria),
     'a rosa se explica por extenso para quem não vê o desenho', r8.aria);
  const palco8 = r8.outros.find(o => o.q === '#palco');
  const dentro = r8.caixa.x >= palco8.x && r8.caixa.y >= palco8.y &&
                 r8.caixa.x + r8.caixa.w <= palco8.x + palco8.w + 1 &&
                 r8.caixa.y + r8.caixa.h <= palco8.y + palco8.h + 1;
  ok(dentro, 'a rosa inteira está dentro do palco', JSON.stringify(r8.caixa));

  /* ================================================================
     [9] A ROSA NÃO COBRE CONTROLE, NEM NA TELA DE 390 px
     ----------------------------------------------------------------
     É a regressão do acidente real: absoluta no canto, ela caía em cima
     do "Reenquadrar" quando a lista de camadas empurrava os botões para
     baixo. Testa nas duas larguras. */
  console.log('\n[9] a rosa não cobre nenhum controle');
  for (const [w, hh] of [[1280, 800], [390, 760]]) {
    await pg.setViewportSize({ width: w, height: hh });
    await pg.waitForTimeout(1200);
    const r = await roseta();
    if (!r.visivel) { ok(false, `em ${w} px a rosa sumiu`); continue; }
    for (const o of r.outros) {
      if (o.q === '#palco') continue;
      const bate = r.caixa.x < o.x + o.w && o.x < r.caixa.x + r.caixa.w &&
                   r.caixa.y < o.y + o.h && o.y < r.caixa.y + r.caixa.h;
      ok(!bate, `em ${w} px a rosa não encosta em ${o.q}`,
         JSON.stringify([r.caixa, o]));
    }
    const p = r.outros.find(o => o.q === '#palco');
    ok(r.caixa.y + r.caixa.h <= p.y + p.h + 1,
       `em ${w} px a rosa não passa do pé do palco`);
  }
  await pg.setViewportSize({ width: 1280, height: 800 });
  await pg.waitForTimeout(1500);

  /* ================================================================
     [10] OS RÓTULOS FICAM RETOS
     ----------------------------------------------------------------
     Regra de docs/41: "texto cisalhado é ilegível". A inclinação entra em
     py(), que move o PONTO; o texto é desenhado reto a partir dele. O
     jeito de garantir isso para sempre não é ler o código -- é medir a
     matriz de tela de cada <text>: b e c nulos significam nem rotação nem
     cisalhamento, venha a transformação de onde vier na árvore. */
  console.log('\n[10] os rótulos são desenhados retos');
  const retos = await pg.evaluate(() => {
    const t = [...document.querySelectorAll('#mapa text')];
    const tortos = t.map(e => {
      const m = e.getScreenCTM();
      return m && (Math.abs(m.b) > 1e-6 || Math.abs(m.c) > 1e-6 || m.a <= 0 || m.d <= 0)
        ? { txt: e.textContent.slice(0, 20), b: m.b, c: m.c, a: m.a, d: m.d } : null;
    }).filter(Boolean);
    return { total: t.length, tortos };
  });
  ok(retos.total > 20, `há rótulos na tela para conferir (${retos.total})`);
  ok(retos.tortos.length === 0,
     'nenhum rótulo está girado ou cisalhado pela projeção',
     JSON.stringify(retos.tortos.slice(0, 3)));

  /* ================================================================
     [11] O TERRENO NÃO INVENTA CHÃO ONDE A GRADE NÃO MEDIU
     ----------------------------------------------------------------
     Este é o defeito que o recorte existe para não cometer, e que a
     primeira versão desta camada cometia: o perfil era uma linha inteira
     de ponta a ponta da janela, então ao encostar na borda do recorte ele
     pintava chão liso sobre Itabirito e Barra Longa -- terreno inventado
     com cara de dado.

     O teste RECONSTRÓI os perfis a partir dos sete data- do grupo,
     pergunta à grade (SV.nav.alturaEm, que é o DADO) onde há terreno, conta
     as corridas contíguas e compara com o número de polígonos desenhados.
     Os dois números têm de ser o mesmo. */
  console.log('\n[11] o terreno quebra exatamente onde a grade acaba');
  async function confereTerreno(nome) {
    const r = await pg.evaluate(() => {
      const g = document.querySelector('g[data-camada="terreno"]');
      if (!g) return null;
      const n = a => Number(g.getAttribute(a));
      const perfis = n('data-perfis'), amostras = n('data-amostras');
      const lat0 = n('data-lat0'), dlat = n('data-dlat');
      const lon0 = n('data-lon0'), lon1 = n('data-lon1');
      const passo = (lon1 - lon0) / Math.max(1, amostras - 1);
      let esperados = 0, comDado = 0, total = 0;
      for (let k = 0; k < perfis; k++) {
        const lat = lat0 - k * dlat;
        let corrida = 0;
        for (let i = 0; i <= amostras; i++) {
          const tem = i < amostras &&
                      SV.nav.alturaEm(lon0 + i * passo, lat) !== null;
          if (i < amostras) { total++; if (tem) comDado++; }
          if (tem) corrida++;
          else { if (corrida > 1) esperados++; corrida = 0; }
        }
      }
      const xs = [...g.querySelectorAll('path')].map(p => {
        const m = p.getAttribute('d').match(/^M([-\d.]+)/);
        return Number(m[1]);
      });
      return { esperados, desenhados: n('data-trechos'), perfis, amostras,
               fracaoComDado: total ? comDado / total : 0,
               xMin: Math.min(...xs), xMax: Math.max(...xs),
               caixa: SV.nav.tresD() && null };
    });
    return r;
  }
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(3000);
  const t11a = await confereTerreno('antonio');
  ok(t11a && t11a.perfis > 40 && t11a.amostras > 80,
     `em Antônio Pereira há perfis para conferir (${t11a && t11a.perfis} perfis × ${t11a && t11a.amostras} amostras)`);
  ok(t11a.desenhados === t11a.esperados,
     `o desenho tem exatamente os trechos que a grade permite (${t11a.desenhados} = ${t11a.esperados})`);
  ok(t11a.fracaoComDado > 0.99,
     'Antônio Pereira está inteiro dentro do recorte',
     t11a.fracaoComDado.toFixed(4));
  ok(t11a.desenhados === t11a.perfis,
     'dentro do recorte, um polígono por perfil -- nenhuma quebra inventada',
     `${t11a.desenhados} vs ${t11a.perfis}`);

  /* Agora uma janela que ATRAVESSA a borda do recorte. A oeste de Ouro
     Preto a grade acaba; os perfis têm de quebrar, e o número de quebras
     tem de continuar batendo com o que a grade diz. */
  await pg.evaluate(() => SV.nav.vaiCaixa(-43.90, -20.30, -43.66, -20.46, 0));
  await pg.waitForTimeout(3000);
  const t11b = await confereTerreno('borda');
  ok(t11b.fracaoComDado > 0.02 && t11b.fracaoComDado < 0.98,
     `a janela escolhida realmente atravessa a borda (${(t11b.fracaoComDado * 100).toFixed(0)}% com dado)`);
  ok(t11b.desenhados === t11b.esperados,
     `na borda o desenho também para onde a grade para (${t11b.desenhados} = ${t11b.esperados})`);
  ok(t11b.desenhados !== t11b.perfis,
     'na borda os perfis de fato quebraram (senão o teste acima não provaria nada)',
     `${t11b.desenhados} vs ${t11b.perfis}`);

  /* ================================================================
     [12] O AVISO DE LENTIDÃO -- e o modo continua ligado
     ----------------------------------------------------------------
     docs/41: "ao ligar, se o desenho ficar abaixo de 50 fps, o aviso
     aparece e o modo continua ligado -- a pessoa decide, não nós". As duas
     metades são a promessa: o aviso TEM de aparecer, e o modo NÃO pode se
     desligar sozinho. Um modo que se desliga sozinho deixa a pessoa sem
     saber por quê, que é o contrário de decidir.

     O número entra por SV.nav.simulaArrasto, que entrega quadros e
     milissegundos ao MESMO caminho que um arrasto de verdade percorre. A
     primeira versão escrevia o fps direto e perguntava "continua ligado?",
     e a mutação mostrou o buraco: um produto que se desligasse sozinho
     dentro do medidor passava no teste, porque o atalho pulava o medidor.
     (A alternativa -- deixar a máquina de teste lenta de propósito --
     mediria o contêiner, não o produto.) */
  console.log('\n[12] o aviso de lentidão aparece, e o 3D continua ligado');
  await pg.evaluate(() => document.querySelector('button[data-vista="antonio"]').click());
  await pg.waitForTimeout(2500);
  if (!(await pg.evaluate(() => SV.nav.tresD().ligado))) {
    await liga3d(pg); await pg.waitForTimeout(6000);
  }
  const seloTxt = () => pg.evaluate(() => document.getElementById('selo3d').textContent);
  ok(!/quadros por segundo/.test(await seloTxt()),
     'sem medição, o selo não fala de fps');
  /* Um arrasto de verdade, e LONGO: o medidor descarta gesto de menos de
     meio segundo, porque dois ou três quadros dão qualquer número. Um laço
     por contagem de passos não garante o tempo; este é por relógio. */
  await pg.mouse.move(640, 420); await pg.mouse.down();
  for (let t = Date.now(), i = 0; Date.now() - t < 1200; i++)
    await pg.mouse.move(640 + 60 * Math.sin(i / 3), 420 + 40 * Math.cos(i / 4));
  await pg.mouse.up();
  await pg.waitForTimeout(500);
  const medido = await pg.evaluate(() => SV.nav.tresD().fps);
  ok(typeof medido === 'number' && medido > 0,
     `um arrasto de verdade produz uma medição (${medido && medido.toFixed(1)} fps)`,
     String(medido));
  const limiar = await pg.evaluate(() => SV.nav.tresD().limiarFps);
  ok(limiar === 50, 'o limiar é o do plano (50)', String(limiar));
  /* Arrasto curto não mede: dois ou três quadros dão qualquer número. */
  const curto = await pg.evaluate(() => SV.nav.simulaArrasto(6, 200));
  ok(curto === medido,
     'um arrasto de menos de meio segundo é descartado, não vira medição');
  await pg.evaluate(() => SV.nav.simulaArrasto(31, 1000));
  const lento = await seloTxt();
  ok(/31 quadros por segundo/.test(lento),
     'abaixo do limiar o selo diz o número medido', lento);
  ok(/continua\s+inclinado/.test(lento),
     'e diz que o modo continua ligado -- quem decide é a pessoa', lento);
  ok(await pg.evaluate(() => SV.nav.tresD().ligado),
     'o modo de fato NÃO se desligou sozinho');
  await pg.evaluate(() => SV.nav.simulaArrasto(58, 1000));
  ok(!/quadros por segundo/.test(await seloTxt()),
     'acima do limiar o aviso some');
  /* Desligar esquece a medição: um fps tirado de outro enquadramento, dez
     minutos atrás, não descreve o que a pessoa vai ver ao ligar de novo. */
  await pg.evaluate(() => SV.nav.simulaArrasto(31, 1000));
  await liga3d(pg); await pg.waitForTimeout(1500);
  await liga3d(pg); await pg.waitForTimeout(3000);
  ok((await pg.evaluate(() => SV.nav.tresD().fps)) === null,
     'desligar e religar esquece a medição antiga');
  ok(!/quadros por segundo/.test(await seloTxt()),
     'e o aviso velho não volta junto');

  /* ================================================================
     [13] CONTINUA NÍTIDO: A PROJEÇÃO NÃO TOCA NO EIXO X
     ----------------------------------------------------------------
     docs/41 (A.2): inclinar é mexer em py, não em px -- e por isso as 26
     camadas não precisaram ser tocadas. A consequência que a pessoa vê é
     esta: o metro por pixel no sentido LESTE-OESTE é o mesmo nos dois
     modos, então o zoom máximo continua tão nítido quanto o do 2D, e
     continua sendo vetor (nenhuma imagem é esticada no 3D).

     No sentido norte-sul ele MUDA, e muda de propósito: é a compressão que
     a rosa declara. Exigir que os dois fossem iguais seria exigir que a
     inclinação não acontecesse. */
  console.log('\n[13] a nitidez do eixo x não muda com a inclinação');
  await pg.evaluate(() => document.querySelector('button[data-vista="centro"]').click());
  await pg.waitForTimeout(2500);
  const mpx = () => pg.evaluate(() => {
    const el = document.querySelector('#mapa');
    const r = el.getBoundingClientRect();
    const [, , vw, vh] = el.getAttribute('viewBox').split(/\s+/).map(Number);
    const s = Math.min(r.width / vw, r.height / vh);
    // metros por pixel de tela no sentido leste-oeste
    return { x: 111320 / s, imagens: document.querySelectorAll('#mapa image').length };
  });
  if (await pg.evaluate(() => SV.nav.tresD().ligado)) { await liga3d(pg); await pg.waitForTimeout(2000); }
  const n2 = await mpx();
  await liga3d(pg); await pg.waitForTimeout(6000);
  const n3 = await mpx();
  ok(Math.abs(n3.x / n2.x - 1) < 0.001,
     `o metro por pixel leste-oeste é o mesmo (${n2.x.toFixed(2)} vs ${n3.x.toFixed(2)} m/px)`);
  ok(n3.imagens === 0,
     'no 3D não há imagem nenhuma sendo esticada: é tudo vetor',
     String(n3.imagens));

  ok(erros.length === 0, 'nenhum erro de página em todo o percurso',
     erros.slice(0, 3).join(' | '));
  await nav.close();
  console.log(`\n${feitos - falhas}/${feitos} verificações passaram`);
  process.exit(falhas ? 1 : 0);
})();
