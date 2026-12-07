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

/* Agora que o mapa e um so e as camadas acendem por faixa de zoom, um
   circulo pode existir no DOM dentro de um <g style="display:none">.
   getComputedStyle(ele).cursor ainda responde "pointer" nesse caso, e
   getBoundingClientRect() responde 0x0 -- entao o teste antigo escolhia
   uma bolha invisivel e clicava em (0,0). Dai duas assercoes falharem
   sem que o mapa tivesse defeito: a que esperava ficha aberta, e pior,
   a anterior, que passava "por sorte" porque nada era clicado nunca.
   checkVisibility() olha os ancestrais; o rect > 0 confirma que pintou. */
const VISIVEL = `(e => e.checkVisibility && e.checkVisibility() &&
                       e.getBoundingClientRect().width > 0)`;

/* A camera agora ANIMA entre os atalhos, e no inicio tambem: o #hash da
   url dispara um voo de 700ms. Medir zoom no meio do voo compara duas
   coisas em movimento -- foi o que fez "rolar para baixo afasta de volta"
   falhar por 6%. Esperar um timeout fixo seria aposta; esperar o viewBox
   parar e medida. */
async function assentou(pag){
  /* Zera a amostra DEPOIS da acao. Sem isto a primeira sondagem comparava
     o viewBox com o valor de antes do clique -- iguais, porque o voo ainda
     nao comecou -- e a espera voltava na hora, deixando a camera paralisada
     no meio do caminho. Exige duas sondagens iguais em sequencia. */
  await pag.evaluate(() => { window.__ultimo = null; });
  await pag.waitForFunction(() => {
    const v = SV.nav.vb();
    if(!v || SV.nav.voando()) return false;   // um voo pode nao mover nada
                                              // (atalho para onde ja se esta)
                                              // e ainda assim estar vivo
    const a = window.__ultimo;
    window.__ultimo = v.x + ',' + v.y + ',' + v.w;
    return a === window.__ultimo;
  }, null, { timeout: 8000, polling: 120 });
}

async function vaiNaVista(pag, nome){
  await pag.click(`[data-vista="${nome}"]`);
  await assentou(pag);
}

(async () => {
  const navegador = await chromium.launch();
  const pag = await navegador.newPage({ viewport: { width: 1280, height: 820 } });
  const erros = [];
  pag.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  pag.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));

  console.log('alvo: ' + ALVO);
  await pag.goto(ALVO + '#regiao');
  await pag.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(), null, { timeout: 15000 });
  await assentou(pag);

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
  /* De Minas inteira os unicos circulos sao os cachos, e eles se apagam
     ao aproximar -- medir ali compararia 52px com um elemento escondido.
     De Ouro Preto/Mariana (97km) para 12km nenhuma camada de circulo se
     apaga, entao da para medir o MESMO elemento nas duas pontas. */
  await vaiNaVista(pag, 'regiao');
  const achou = await pag.evaluate(`(() => {
    const vis = ${VISIVEL};
    const svg = document.getElementById('mapa');
    window.__c = [...svg.querySelectorAll('circle[data-rpx]')].find(vis) || null;
    window.__t = [...svg.querySelectorAll('text[data-fpx]')].find(vis) || null;
    return !!(window.__c && window.__t);
  })()`);
  const medir = () => pag.evaluate(() => ({
    raio:  window.__c ? window.__c.getBoundingClientRect().width : null,
    fonte: window.__t ? parseFloat(getComputedStyle(window.__t).fontSize) : null,
    rpx:   window.__c ? +window.__c.dataset.rpx : null
  }));
  ok(achou, 'ha marcador e rotulo desenhados para medir');
  const m0 = await medir();
  await pag.evaluate(() => SV.nav.zoom(1 / 8, { x: SV.nav.vb().x + SV.nav.vb().w / 2,
                                                y: SV.nav.vb().y + SV.nav.vb().h / 2 }));
  await pag.waitForTimeout(200);
  const m1 = await medir();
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
  const centroClicavel = () => pag.evaluate(`(() => {
    const vis = ${VISIVEL};
    const svg = document.getElementById('mapa');
    const todos = [...svg.querySelectorAll('circle[data-rpx]')];
    const c = todos.find(e => vis(e) && getComputedStyle(e).cursor === 'pointer');
    if (!c) return null;
    const r = c.getBoundingClientRect();
    return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2),
             n: todos.length };
  })()`);

  /* Na vista de Minas o unico clicavel e o cacho, e clicar nele VOA a
     camera em vez de abrir ficha. Para testar ficha, estar perto. */
  await vaiNaVista(pag, 'regiao');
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

  await vaiNaVista(pag, 'regiao');
  const alvo2 = await centroClicavel();
  await pag.mouse.click(alvo2.x, alvo2.y);
  await pag.waitForTimeout(300);
  const painelDepois = await pag.locator('#painel').innerText();
  ok(painelDepois !== tituloAntes,
     'mas um clique parado ainda abre a ficha',
     'painel segue em: ' + JSON.stringify(painelDepois.slice(0, 60)));

  // e um micro-tremor de 2 px ainda conta como clique, nao como arrasto
  await vaiNaVista(pag, 'regiao');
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
  console.log('\n[10] os atalhos de camera');
  for (const v of ['minas', 'regiao', 'cidade', 'antonio', 'aguafria']) {
    await vaiNaVista(pag, v);
    /* #navmapa agora mora dentro de #canto, e a folha de comparacao
       esconde o PAI. O display proprio do filho continua "flex", entao
       perguntar por ele dava falso negativo: checkVisibility olha a
       linhagem toda, que e o que o olho faz. */
    const est = await pag.evaluate(() => {
      const n = document.getElementById('navmapa');
      return {
        grade: document.getElementById('grade').classList.contains('ativa'),
        navVisivel: n.checkVisibility(),
        vb: SV.nav.vb()
      };
    });
    if (est.grade) {
      ok(!est.navVisivel, `${v}: controles escondidos pela folha de comparacao`);
    } else {
      ok(est.navVisivel, `${v}: controles visiveis`);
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

  /* ------------------------------------- 11. o atalho sempre pousa igual
     O teste antigo comparava com SV.nav.base(), que era o enquadramento da
     vista de entao. Agora existe um mapa so e base() e Minas inteira para
     sempre, logo a comparacao perdeu sentido. O que importa agora: o atalho
     pousa no MESMO lugar vindo de onde for -- senao "Antonio Pereira" leva
     a um lugar diferente a cada apresentacao. */
  console.log('\n[11] o atalho pousa no mesmo quadro, venha de onde vier');
  await vaiNaVista(pag, 'minas');
  await vaiNaVista(pag, 'antonio');
  const pousoA = await pag.evaluate(() => SV.nav.vb());

  await vaiNaVista(pag, 'regiao');
  await pag.mouse.move(cx, cy);
  await pag.mouse.wheel(0, -700);            // longe do atalho, de proposito
  await pag.mouse.down();
  await pag.mouse.move(cx - 200, cy + 120, { steps: 8 });
  await pag.mouse.up();
  await pag.waitForTimeout(200);
  await vaiNaVista(pag, 'antonio');
  const pousoB = await pag.evaluate(() => SV.nav.vb());

  ok(perto(pousoA.w, pousoB.w, pousoA.w * 1e-6) &&
     perto(pousoA.x, pousoB.x, Math.abs(pousoA.w) * 1e-6) &&
     perto(pousoA.y, pousoB.y, Math.abs(pousoA.h) * 1e-6),
     'o atalho pousa no mesmo quadro vindo de Minas ou de um zoom qualquer',
     `w ${pousoA.w.toFixed(6)} vs ${pousoB.w.toFixed(6)}`);

  /* ================================================================
     12. O NIVEL DE DETALHE

     O mapa agora e um so, de Minas ate a rua, e o que aparece depende da
     largura da tela em km. Essa regra nao tem erro de console possivel:
     se um limiar sair do lugar, o mapa so fica errado -- cheio demais de
     longe, vazio demais de perto. Daqui para a frente ela tem teste.

     Os limiares vem do proprio mapa (SV.nav.limiares()), nao copiados
     aqui: se alguem mudar MUNIC de 80 para 60, este teste continua
     medindo a regra certa em vez de brigar com ela. */
  console.log('\n[12] o nivel de detalhe segue o zoom');
  const L = await pag.evaluate(() => SV.nav.limiares());

  async function emKm(pag, km){
    await pag.evaluate(k => {
      const v = SV.nav.vb();
      SV.nav.zoom(k / SV.nav.km(), { x: v.x + v.w / 2, y: v.y + v.h / 2 });
    }, km);
    // aproximar pode disparar a busca de um pacote; espera o desenho
    await pag.waitForFunction(
      () => !document.getElementById('carregando').classList.contains('ativo'),
      null, { timeout: 15000 });
    await pag.waitForTimeout(120);
    return pag.evaluate(() => SV.nav.camadas());
  }

  await vaiNaVista(pag, 'minas');
  const cLonge = await emKm(pag, L.estado * 1.4);
  ok(cLonge.includes('cacho') && !cLonge.includes('barragens'),
     'de longe: uma bolha por complexo, nenhum marcador solto',
     cLonge.join(' '));
  ok(cLonge.includes('piloto_destaque'),
     'de longe: o verde do piloto diz onde e o recorte');
  ok(!cLonge.includes('mancha') && !cLonge.includes('deslizamento'),
     'de longe: nenhum risco desenhado, que seria sujeira ilegivel',
     cLonge.join(' '));

  const cEstado = await emKm(pag, L.estado * 0.9);
  ok(!cEstado.includes('cacho') && cEstado.includes('barragens'),
     'passando de ' + L.estado + 'km a bolha se abre nos marcadores',
     cEstado.join(' '));
  ok(cEstado.includes('mancha') && cEstado.includes('zas'),
     'e a mancha e a zona de autossalvamento entram junto');

  const cMunic = await emKm(pag, L.municipio * 0.9);
  ok(cMunic.includes('deslizamento') && cMunic.includes('localidades'),
     'passando de ' + L.municipio + 'km entram os setores e as localidades',
     cMunic.join(' '));
  ok(!cMunic.includes('piloto_destaque'),
     'e o verde do piloto sai, senao pintaria a tela toda de verde');

  const cDist = await emKm(pag, L.distrito * 0.8);
  ['rotas', 'sirenes', 'encontro_publico', 'pinguela'].forEach(id => {
    ok(cDist.includes(id),
       'abaixo de ' + L.distrito + 'km aparece: ' + id, cDist.join(' '));
  });

  // ---- cada atalho pousa na sua propria faixa
  for (const [v, f] of [['minas', 'estado'], ['regiao', 'regiao'],
                        ['cidade', 'municipio'], ['antonio', 'distrito']]) {
    await vaiNaVista(pag, v);
    const r = await pag.evaluate(() => ({ f: SV.nav.faixa(), km: SV.nav.km() }));
    ok(r.f === f, `o atalho "${v}" pousa na faixa "${f}"`,
       `caiu em "${r.f}" com ${r.km.toFixed(1)}km`);
  }

  /* ---- a legenda nomeia so o que esta na tela
     Em Antonio Pereira nao existe um unico setor de deslizamento: os 429
     estao na sede e em Cachoeira do Campo. A camada fica acesa (o zoom
     permite), mas nada dela aparece ali -- e legenda que nomeia o que nao
     esta na tela e a primeira coisa que alguem aponta numa reuniao. */
  await vaiNaVista(pag, 'antonio');
  await pag.waitForTimeout(400);                   // a legenda espera a mao parar
  const leg = await pag.evaluate(() =>
    [...document.querySelectorAll('#legenda div')].map(d => d.textContent).join(' | '));
  ok(leg.length > 0, 'a legenda tem itens em Antonio Pereira');
  ok(!/eslizamento|queda de blocos|detritos/i.test(leg),
     'a legenda nao nomeia deslizamento onde nao ha setor nenhum', leg);
  ok(/sirene/i.test(leg) && /rota de fuga/i.test(leg),
     'mas nomeia a sirene e a rota, que estao na tela', leg);

  /* Duas cores moram na mesma camada de barragens, e a legenda tem de
     responder por ENTRADA. Em Antonio Pereira o unico ponto laranja na
     tela e a Cachoeira do Pinguela, que e uma trilha; a Agua Fria, que e
     a "barragem sem mapa", esta a 25 km dali. A legenda antiga renomeava
     a cachoeira de barragem. */
  ok(/Pinguela/i.test(leg) && !/sem mapa/i.test(leg),
     'em Antonio Pereira o laranja e a cachoeira, nao "barragem sem mapa"', leg);
  await vaiNaVista(pag, 'regiao');
  await pag.waitForTimeout(400);
  const legR = await pag.evaluate(() =>
    [...document.querySelectorAll('#legenda div')].map(d => d.textContent).join(' | '));
  ok(/sem mapa/i.test(legR) && !/Pinguela/i.test(legR),
     'e na regiao e o contrario: a Agua Fria aparece, a cachoeira nao', legR);

  /* ---- a legenda cabe na janela, em qualquer escala
     O painel do municipio traz o inventario dos 43 riscos e e longo. Enquanto
     a pagina inteira rolava, esse texto esticava a coluna, levava o mapa
     junto e empurrava a legenda para baixo da dobra -- na escala da cidade
     ela ficava cortada pela borda inferior. Agora quem rola e o painel. */
  for (const v of ['minas', 'regiao', 'cidade', 'antonio']) {
    await vaiNaVista(pag, v);
    await pag.waitForTimeout(400);
    const enq = await pag.evaluate(() => {
      const r = document.getElementById('legenda').getBoundingClientRect();
      return { fundo: r.bottom, topo: r.top, janela: innerHeight,
               rola: document.documentElement.scrollHeight > innerHeight + 1 };
    });
    ok(enq.fundo <= enq.janela && enq.topo >= 0 && !enq.rola,
       `${v}: a legenda inteira cabe na janela e a pagina nao rola`,
       `legenda ate ${Math.round(enq.fundo)}px, janela ${enq.janela}px` +
       (enq.rola ? ', e a pagina rola' : ''));
  }

  // ---- a folha de comparacao nao mexe na camera
  const antesFolha = await pag.evaluate(() => SV.nav.vb());
  await pag.click('[data-vista="aguafria"]');
  await pag.waitForTimeout(600);
  const comFolha = await pag.evaluate(() => ({
    aberta: document.getElementById('grade').classList.contains('ativa'),
    cartoes: document.querySelectorAll('#grade .grade-itens > *').length,
    vb: SV.nav.vb()
  }));
  ok(comFolha.aberta && comFolha.cartoes >= 6,
     'a comparacao abre como folha por cima, com os seis cartoes',
     'cartoes=' + comFolha.cartoes);
  await pag.click('#fecha-grade');
  await pag.waitForTimeout(300);
  const depoisFolha = await pag.evaluate(() => ({
    aberta: document.getElementById('grade').classList.contains('ativa'),
    vb: SV.nav.vb()
  }));
  ok(!depoisFolha.aberta, 'e fecha');
  ok(perto(antesFolha.w, depoisFolha.vb.w, Math.abs(antesFolha.w) * 1e-9) &&
     perto(antesFolha.x, depoisFolha.vb.x, Math.abs(antesFolha.w) * 1e-9) &&
     perto(antesFolha.w, comFolha.vb.w, Math.abs(antesFolha.w) * 1e-9),
     'abrir e fechar a comparacao deixa a camera exatamente onde estava',
     `w ${antesFolha.w} -> ${depoisFolha.vb.w}`);

  /* ---- e uma mao no mapa manda mais que a animacao */
  await vaiNaVista(pag, 'minas');
  await pag.click('[data-vista="antonio"]');
  await pag.waitForTimeout(120);                   // no meio do voo, de proposito
  await pag.mouse.move(cx, cy);
  await pag.mouse.wheel(0, -200);
  await pag.waitForTimeout(500);                   // o voo teria 700ms
  const assumiu = await pag.evaluate(() => ({ voando: SV.nav.voando(), km: SV.nav.km() }));
  ok(!assumiu.voando, 'girar a roda no meio do voo cancela o voo',
     'km=' + assumiu.km.toFixed(1));

  console.log('\nerros de console: ' + (erros.length ? '\n  ' + erros.join('\n  ') : 'nenhum'));
  if (erros.length) falhas += erros.length;

  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  await navegador.close();
  process.exit(falhas ? 1 : 0);
})();
