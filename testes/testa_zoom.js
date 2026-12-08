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
const fs = require('fs');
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
  /* De Minas inteira os unicos marcadores sao os cachos, e eles se apagam
     ao aproximar -- medir ali compararia 52px com um elemento escondido.
     De Ouro Preto/Mariana (97km) para 12km nenhuma camada de marcador se
     apaga, entao da para medir o MESMO elemento nas duas pontas.

     O marcador nao e mais necessariamente um <circle>: a barragem virou
     alfinete, que e um <g> com translate+scale. O teste pergunta pelo
     TAMANHO DECLARADO EM PIXEL, que e a regra, e nao pela tag, que e
     detalhe de desenho -- quando ela mudou, este teste quebrou dizendo
     "nao ha marcador", o que era falso. */
  await vaiNaVista(pag, 'regiao');
  const achou = await pag.evaluate(`(() => {
    const vis = ${VISIVEL};
    const svg = document.getElementById('mapa');
    window.__c = [...svg.querySelectorAll('circle[data-rpx],[data-ipx]')].find(vis) || null;
    window.__t = [...svg.querySelectorAll('text[data-fpx]')].find(vis) || null;
    return !!(window.__c && window.__t);
  })()`);
  const medir = () => pag.evaluate(() => {
    const c = window.__c;
    if (!c) return { raio: null, fonte: null, px: null };
    /* Circulo: a largura E 2r, exato. Icone: a caixa autorada tem 24x24 e
       o desenho nao a preenche toda -- o alfinete ocupa 18 de 24 na
       horizontal e 23,5 na vertical. Entao o tamanho declarado e um TETO,
       nao uma igualdade, e medir a largura de um alfinete contra o ipx
       falharia sempre, por desenho e nao por defeito. */
    const r = c.getBoundingClientRect();
    return {
      raio: Math.max(r.width, r.height),
      fonte: window.__t ? parseFloat(getComputedStyle(window.__t).fontSize) : null,
      px: c.dataset.rpx ? +c.dataset.rpx * 2 : +c.dataset.ipx,
      exato: !!c.dataset.rpx
    };
  });
  ok(achou, 'ha marcador e rotulo desenhados para medir');
  const m0 = await medir();
  await pag.evaluate(() => SV.nav.zoom(1 / 8, { x: SV.nav.vb().x + SV.nav.vb().w / 2,
                                                y: SV.nav.vb().y + SV.nav.vb().h / 2 }));
  await pag.waitForTimeout(200);
  const m1 = await medir();
  ok(perto(m0.raio, m1.raio, 1.2), 'o marcador nao muda de tamanho com 8x de zoom',
     `${m0.raio && m0.raio.toFixed(2)}px -> ${m1.raio && m1.raio.toFixed(2)}px`);
  ok(perto(m0.fonte, m1.fonte, 1.2), 'o corpo da fonte do rotulo nao muda',
     `${m0.fonte && m0.fonte.toFixed(2)}px -> ${m1.fonte && m1.fonte.toFixed(2)}px`);
  ok(m0.raio !== null && (m0.exato
       ? perto(m0.raio, m0.px, 2)
       : m0.raio <= m0.px + 2 && m0.raio >= m0.px * 0.5),
     'o tamanho desenhado cabe no declarado em pixel',
     `declarado ${m0.px}px, medido ${m0.raio && m0.raio.toFixed(2)}px` +
     (m0.exato ? '' : ' (icone: o declarado e o teto da caixa)'));

  // ------------------------------------------------------- 4. limites
  console.log('\n[4] limites de zoom');
  for (let i = 0; i < 40; i++) await pag.evaluate(() => SV.nav.zoom(0.5, { x: SV.nav.vb().x, y: SV.nav.vb().y }));
  const fundo = await pag.evaluate(() => {
    const r = document.getElementById('mapa').getBoundingClientRect();
    const vb = SV.nav.vb();
    // px por unidade de viewBox, ja com a margem do "meet" descontada
    const s = Math.min(r.width / vb.w, r.height / vb.h);
    return { vb, base: SV.nav.base(), minW: SV.nav.larguraMinVB(),
             alvo: SV.nav.M_POR_PX_MIN, mPorPx: 111320 / s,
             telaM: vb.w * 111320, min: SV.nav.ZOOM_MIN };
  });
  ok(fundo.vb.w > 0 && isFinite(fundo.vb.w), 'aproximar sem parar nao degenera o viewBox',
     `w=${fundo.vb.w}`);
  ok(fundo.vb.w >= fundo.minW * 0.999, 'o fundo do zoom e respeitado',
     `w=${fundo.vb.w.toExponential(3)} minimo=${fundo.minW.toExponential(3)}`);
  /* O piso e em METRO POR PIXEL, e e essa a grandeza que tem de bater --
     nao uma largura de tela. Um teto escrito como multiplo do quadro de
     Minas dava a mesma tela de 306 m no monitor e no celular, isto e, dois
     metros por pixel diferentes para a mesma promessa. Abaixo de 1 m/px o
     mapa so ampliava: no fundo do zoom antigo sobravam 11 formas e ZERO
     rotulos na tela inteira, as mesmas 11 de uma tela tres vezes mais
     larga. */
  ok(Math.abs(fundo.mPorPx - fundo.alvo) <= fundo.alvo * 0.02,
     `no fundo do zoom um pixel de tela vale ${fundo.alvo} m de chao`,
     `${fundo.mPorPx.toFixed(3)} m por pixel, tela de ${fundo.telaM.toFixed(0)} m`);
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
    const todos = [...svg.querySelectorAll('circle[data-rpx],[data-ipx]')];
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
  for (const v of ['minas', 'regiao', 'cidade', 'centro', 'antonio', 'aguafria']) {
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
  /* Nem a mancha nem a zona de autossalvamento entram sozinhas, e esta e a
     regra que o pedido mudou: o que a lama alcanca e opcao, nao abertura.
     O mapa abre como cidade -- relevo, pontos, alfinetes de barragem; quem
     perguntar "ate onde?" liga o interruptor. */
  ok(!cEstado.includes('mancha') && !cEstado.includes('zas'),
     'o alcance da lama nao se acende sozinho: e opcao, nao abertura',
     cEstado.join(' '));
  const comMancha = await pag.evaluate(async () => {
    const r = [...document.querySelectorAll('#camadas label')]
      .find(l => /lama/i.test(l.textContent));
    if (!r) return null;
    r.querySelector('input').click();
    await new Promise(f => setTimeout(f, 400));
    return SV.nav.camadas();
  });
  ok(comMancha && comMancha.includes('mancha'),
     'e quando a pessoa liga o interruptor, ela entra',
     comMancha ? comMancha.join(' ') : 'nao achei o interruptor da lama');
  await pag.evaluate(async () => {
    const r = [...document.querySelectorAll('#camadas label')]
      .find(l => /lama/i.test(l.textContent));
    if (r) { r.querySelector('input').click(); await new Promise(f => setTimeout(f, 400)); }
  });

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

  /* ---- cada atalho pousa no proprio nome

     O mapa deixou de nomear o lugar pela ESCALA e passou a nomear pelo
     LUGAR: nao ha mais "faixa do municipio", ha "Ouro Preto". A diferenca
     nao e de vocabulario -- o centro historico e Antonio Pereira vivem na
     mesma escala em lugares diferentes, e uma regra de escala acenderia
     "Antonio Pereira" com a camera em cima da Praca Tiradentes.

     Entao a assercao e exatamente esta: o atalho X pousa em X. Qualquer
     outro resultado e o mapa dizendo a pessoa que ela esta noutro lugar. */
  for (const v of ['minas', 'regiao', 'cidade', 'centro', 'antonio']) {
    await vaiNaVista(pag, v);
    const r = await pag.evaluate(() => ({ f: SV.nav.faixa(), km: SV.nav.km() }));
    ok(r.f === v, `o atalho "${v}" pousa no lugar "${v}"`,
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
  for (const v of ['minas', 'regiao', 'cidade', 'centro', 'antonio']) {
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

  // --------------------------------- 13. a base de orientacao
  console.log('\n[13] a base que faz a pessoa se achar');

  /* ---- o alfinete da barragem nao se apaga nunca

     E o item 3 do pedido: "que fique claro onde tem barragem". Antes ele
     era um circulo vermelho debaixo da mancha vermelha. Agora e alfinete,
     pintado por ultimo e sem interruptor -- e nenhuma camada de risco pode
     cobri-lo. Teste: acenda TUDO o que o mapa oferece e ele continua la,
     inteiro, do mesmo tamanho. */
  await vaiNaVista(pag, 'regiao');
  const pinoAntes = await pag.evaluate(() => {
    const g = document.querySelector('g[data-camada="barragens"] [data-ipx]');
    const r = g.getBoundingClientRect();
    return { px: +g.dataset.ipx, h: r.height, n:
      document.querySelectorAll('g[data-camada="barragens"] [data-ipx]').length };
  });
  await pag.evaluate(async () => {
    for (const l of document.querySelectorAll('#camadas input')) {
      if (!l.checked) { l.click(); await new Promise(f => setTimeout(f, 250)); }
    }
  });
  await pag.waitForTimeout(600);
  const pinoDepois = await pag.evaluate(() => {
    const vis = e => e.checkVisibility() && e.getBoundingClientRect().height > 0;
    const ns = [...document.querySelectorAll('g[data-camada="barragens"] [data-ipx]')];
    const v = ns.filter(vis);
    return { n: v.length, h: v.length ? v[0].getBoundingClientRect().height : 0,
             switches: document.querySelectorAll('#camadas input:checked').length };
  });
  ok(pinoDepois.n === pinoAntes.n,
     'com TODAS as camadas acesas, nenhum alfinete de barragem some',
     `${pinoAntes.n} antes, ${pinoDepois.n} depois, ` +
     `${pinoDepois.switches} interruptores ligados`);
  ok(perto(pinoAntes.h, pinoDepois.h, 1),
     'e nenhum muda de tamanho', `${pinoAntes.h.toFixed(1)} -> ${pinoDepois.h.toFixed(1)}`);
  /* desliga de volta o que nao nasce ligado, para nao contaminar o resto */
  await pag.reload();
  await pag.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(), null, { timeout: 20000 });
  await assentou(pag);

  /* ---- nenhum rotulo atropela outro, em escala nenhuma */
  for (const v of ['cidade', 'centro', 'antonio']) {
    await vaiNaVista(pag, v);
    await pag.waitForTimeout(500);
    const r = await pag.evaluate(() => SV.nav.rotulos());
    let cruz = null;
    for (let i = 0; i < r.caixas.length && !cruz; i++) {
      for (let j = i + 1; j < r.caixas.length; j++) {
        const a = r.caixas[i], b = r.caixas[j];
        if (a.x0 < b.x1 && a.x1 > b.x0 && a.y0 < b.y1 && a.y1 > b.y0) {
          cruz = `${r.visiveis[i]} x ${r.visiveis[j]}`; break;
        }
      }
    }
    ok(!cruz, `em "${v}" nenhum rotulo visivel cruza com outro`,
       cruz ? 'cruzam: ' + cruz : `${r.visiveis.length} rotulos`);
  }

  /* ---- a rua tem espessura que o olho ve

     Os oito eixos ja estiveram no DOM, com a cor certa e a geometria certa,
     desenhados com 0,0002 px de espessura: data-spx converte pixel para
     unidade de viewBox e vector-effect manda tratar o numero como pixel --
     as duas juntas se cancelam. Nenhum teste pegou, porque todos
     perguntavam "existe?" e nenhum perguntava "da para ver?". */
  await vaiNaVista(pag, 'centro');
  await pag.waitForTimeout(400);
  const via = await pag.evaluate(() => {
    const g = document.querySelector('g[data-camada="ruas"]');
    if (!g || g.style.display === 'none') return null;
    const p = g.querySelector('g[data-nivel="3"] path');
    if (!p) return null;
    // espessura REAL na tela, nao o atributo
    const w = parseFloat(getComputedStyle(p).strokeWidth);
    const fator = p.getAttribute('vector-effect') === 'non-scaling-stroke'
      ? 1 : (p.getBoundingClientRect().width / (p.getBBox().width || 1));
    /* Contar <path> parou de medir a malha no dia em que cada grupo de
       estilo virou UM caminho so (foi o que tirou o travamento: 5920 nos
       para 401). O que diz quantas vias ha e o numero de subcaminhos: cada
       via comeca com um M proprio dentro do mesmo atributo d. */
    let vias = 0;
    g.querySelectorAll('path').forEach(el => {
      vias += (el.getAttribute('d') || '').split('M').length - 1;
    });
    return { tela: w * fator, n: vias / 2 };
  });
  ok(via && via.tela >= 1.5,
     'a rua e desenhada com espessura que o olho enxerga',
     via ? `${via.tela.toFixed(2)}px na tela` : 'camada ausente');
  /* Oito eixos pescados nome a nome nao sao "as ruas" -- era esse o estado
     anterior, e e exatamente o que o pedido recusou. A malha do centro
     historico tem de ter ordem de grandeza de centenas. */
  ok(via && via.n >= 400,
     'e a malha tem centenas de vias, nao um punhado de eixos nomeados',
     via ? `${via.n} vias desenhadas` : 'camada ausente');

  /* ---- o relevo esta ancorado na caixa que ele mesmo declara */
  await vaiNaVista(pag, 'cidade');
  await pag.waitForTimeout(400);
  const rel = await pag.evaluate(() => {
    const im = document.querySelector('g[data-camada="relevo"] image');
    if (!im) return null;
    const c = SV.dados.relevo.caixa;
    return { x: +im.getAttribute('x'), y: +im.getAttribute('y'),
             w: +im.getAttribute('width'), h: +im.getAttribute('height'),
             esperado: SV.nav.caixaEm(c.lon0, c.lat0, c.lon1, c.lat1) };
  });
  ok(rel && perto(rel.x, rel.esperado.x, 1e-6) && perto(rel.y, rel.esperado.y, 1e-6) &&
     perto(rel.w, rel.esperado.w, 1e-6) && perto(rel.h, rel.esperado.h, 1e-6),
     'a imagem de relevo ocupa exatamente a caixa que o dado declara',
     rel ? `desenhada ${rel.x.toFixed(4)},${rel.y.toFixed(4)} ${rel.w.toFixed(4)}x${rel.h.toFixed(4)}` +
           ` | declarada ${rel.esperado.x.toFixed(4)},${rel.esperado.y.toFixed(4)} ` +
           `${rel.esperado.w.toFixed(4)}x${rel.esperado.h.toFixed(4)}` : 'camada ausente');

  /* ================================================================== [14]
     Os dois defeitos que o Wander viu na tela dele e nenhum teste viu aqui.
     Ambos passaram por todas as 83 checagens acima porque as checagens
     perguntavam se a coisa EXISTE -- nunca se da para olhar, nunca quanto
     custa. */
  console.log('\n[14] o que a tela do usuario mostrou e a nossa nao');

  /* ---- claro mesmo no computador em modo escuro.
     A ficha declara tema escuro em :root; no arquivo de pendrive as duas
     paginas viram um documento so e a regra da ficha, por vir depois,
     sequestrava o mapa inteiro. Num computador em modo escuro o mapa abria
     com ruas brancas sobre fundo preto. Todos os testes rodavam em modo
     claro -- por isso o defeito chegou ao usuario antes de chegar a nos. */
  for (const esquema of ['dark', 'light']) {
    for (const arq of ['site/mapa.html', 'site/sinal-verde-offline.html']) {
      const ctx = await navegador.newContext({ colorScheme: esquema,
                                               viewport: { width: 1100, height: 760 } });
      const p2 = await ctx.newPage();
      await p2.goto(RAIZ + arq, { waitUntil: 'load' });
      await p2.waitForTimeout(700);
      const cor = await p2.evaluate(() => {
        const rgb = getComputedStyle(document.body).backgroundColor
          .match(/\d+/g).map(Number);
        return (rgb[0] + rgb[1] + rgb[2]) / 3;   // 0 = preto, 255 = branco
      });
      ok(cor > 200,
         `${arq.replace('site/', '')} abre claro com o sistema em ${esquema}`,
         `luminosidade do fundo: ${cor.toFixed(0)}/255`);
      await ctx.close();
    }
  }

  /* ---- custo de desenho.
     "Esta lagando muito": 5920 nos de SVG no centro historico, um por
     feicao. Um atributo d aceita quantos subcaminhos se queira, e o custo do
     navegador e por NO, nao por vertice -- juntar cada grupo de estilo num
     caminho so derrubou para 401 e o giro de roda de 195ms para 72ms. Os
     tetos abaixo sao folgados de proposito: existem para avisar se alguem
     voltar a desenhar um elemento por feicao, nao para policiar 10%. */
  const TETO = { centro: 900, cidade: 600, regiao: 600, minas: 1200 };
  for (const vista of Object.keys(TETO)) {
    await vaiNaVista(pag, vista);
    await pag.waitForTimeout(500);
    const nos = await pag.evaluate(() => document.querySelectorAll('#mapa *').length);
    ok(nos <= TETO[vista], `${vista}: o mapa cabe em ${TETO[vista]} nos de SVG`,
       `${nos} nos -- alguem voltou a desenhar um elemento por feicao?`);
  }
  await vaiNaVista(pag, 'centro');
  await pag.waitForTimeout(400);
  /* Medido DENTRO da pagina, nao por mouse.wheel do Playwright: cada giro
     pelo Playwright e uma ida e volta de CDP que custa ~48ms sozinha, com
     mapa cheio ou vazio (minas, 64 nos: 481ms os dez; centro, 401 nos:
     1915ms). Medir por fora seria cronometrar o nosso robo, nao o mapa do
     Wander. Por dentro, e com o layout forcado a cada giro para que o custo
     do desenho entre na conta: 9ms em minas, 25ms no centro. */
  const custo = await pag.evaluate(() => {
    const svg = document.getElementById('mapa');
    const r = svg.getBoundingClientRect();
    const x = r.x + r.width / 2, y = r.y + r.height / 2;
    const t = performance.now();
    for (let i = 0; i < 10; i++) {
      svg.dispatchEvent(new WheelEvent('wheel', { deltaY: -120, clientX: x,
        clientY: y, bubbles: true, cancelable: true }));
      svg.getBoundingClientRect();       // forca o calculo de layout
      document.body.offsetHeight;        // e o da pagina em volta
    }
    return Math.round(performance.now() - t);
  });
  ok(custo < 150, 'dez giros de roda no centro custam menos de 150ms',
     `${custo}ms -- um elemento por feicao custava 195ms`);

  /* ================================================================== [15]
     O que a malha dos tres municipios trouxe junto, e o que o Wander pediu
     depois: a lama separada por barragem e a HUD do lugar.

     O teto de NOS de SVG, acima, nao ve nada disto. A coleta passou de
     3 037 para 6 903 vias e de 887 para 6 350 curvas sem mexer em um unico
     no: tudo entra no mesmo atributo `d`. No centro historico, antes da
     janela, eram 4 208 KB de caminho no DOM para uma tela de 2 km -- e os
     401 nos continuavam 401. Entao aqui se mede o TAMANHO DO CAMINHO, que
     e o que cresce quando a area cresce. */
  console.log('\n[15] a janela, a HUD e a lama de cada barragem');

  /* O teto sai da MEDICAO, nao de um numero redondo. Com as janelas atuais
     (rua 0,5 / curva 0,25 / deslizamento 0,5) o caminho desenhado mede
     ~1 300 a 1 400 KB nestas tres vistas. O dado e fixo, entao a medicao
     e deterministica: 1 600 KB sao ~15% de folga. Se uma janela parar de
     recortar, o numero vai a 3 000 KB ou mais e isto pega.

     Bytes de caminho nao comparam entre vistas -- cada uma liga camadas
     diferentes -- mas DENTRO de uma vista predizem bem o custo de desenho:
     em Mariana, +46% de bytes deram +51% de tempo de quadro. */
  const TETO_D = { centro: 1600, mariana: 1600, antonio: 1600 };
  for (const vista of Object.keys(TETO_D)) {
    await vaiNaVista(pag, vista);
    await pag.waitForTimeout(700);
    const kb = await pag.evaluate(() => {
      let n = 0;
      document.querySelectorAll('#mapa path').forEach(
        e => { n += (e.getAttribute('d') || '').length; });
      return Math.round(n / 1024);
    });
    console.log(`  ${vista}: ${kb} KB de caminho desenhado`);
    ok(kb <= TETO_D[vista],
       `${vista}: o caminho desenhado cabe em ${TETO_D[vista]} KB`,
       `${kb} KB -- a janela de desenho parou de recortar?`);
  }

  /* Aproximar tem de REcortar a janela. Uma camada visivel desde a vista
     do estado -- o deslizamento vai de 0 a MUNIC -- e recortada a primeira
     vez com a janela do estado INTEIRO, e toda vista mais fechada cabe
     dentro dela. Sem invalidar por escala, a camada fica com o municipio
     inteiro desenhado para sempre: nenhum erro, nenhum pixel errado, so o
     triplo do trabalho a cada quadro. Passou por mim uma vez.

     Parte de 'cidade' e nao de 'minas': na vista do estado esta camada
     esta desligada (vai ate MUNIC), e comparar com zero nao prova nada. */
  await vaiNaVista(pag, 'cidade');
  await pag.waitForTimeout(900);
  const porEscala = await pag.evaluate(async () => {
    const conta = () => {
      const g = document.querySelector('g[data-camada=deslizamento]');
      let n = 0;
      g.querySelectorAll('path').forEach(e => { n += (e.getAttribute('d') || '').length; });
      return Math.round(n / 1024);
    };
    const largo = conta();
    SV.nav.vaiCaixa(-43.52, -20.40, -43.49, -20.37, 0);     // centro historico
    await new Promise(r => setTimeout(r, 1200));
    return { largo, perto: conta() };
  });
  ok(porEscala.perto < porEscala.largo / 2,
     'aproximar recorta a janela de novo, não arrasta o município inteiro',
     `${porEscala.largo} KB na vista do município -> ${porEscala.perto} KB no centro histórico`);

  /* A janela tem de SEGUIR a vista. Se ela fosse aberta uma vez e nunca
     mais, o mapa ficaria leve e vazio: arrastar para o lado mostraria
     chao sem rua nenhuma, sem erro de console nenhum. */
  await vaiNaVista(pag, 'centro');
  await pag.waitForTimeout(600);
  const janela = await pag.evaluate(async () => {
    const g = document.querySelector('g[data-camada=ruas]');
    const antes = +g.getAttribute('data-vias');
    SV.nav.vaiCaixa(-43.66, -20.38, -43.63, -20.34, 0);   // Cachoeira do Campo
    await new Promise(r => setTimeout(r, 900));
    return { antes, depois: +g.getAttribute('data-vias') };
  });
  ok(janela.antes > 0 && janela.depois > 0 && janela.antes !== janela.depois,
     'a janela de desenho segue a vista: outra cidade, outras vias',
     `${janela.antes} vias no centro, ${janela.depois} em Cachoeira do Campo`);

  /* ---- a HUD: "seria interessante o mapa identificar a cidade que estou
     vendo". Ponto dentro do poligono, nao centro mais proximo: Passagem de
     Mariana fica a 4 km da sede de Ouro Preto e e de Mariana. */
  const LUGARES = [
    ['Antônio Pereira',     'Ouro Preto', -43.4829, -20.3006],
    ['Cachoeira do Campo',  'Ouro Preto', -43.6477, -20.3615],
    ['Mariana',             'Mariana',    -43.4163, -20.3778],
    ['Passagem de Mariana', 'Mariana',    -43.4631, -20.4074],
    ['Catas Altas',         'Catas Altas', -43.4082, -20.0748],
  ];
  const vistos = [];
  for (const [nome, mun, lon, lat] of LUGARES) {
    const r = await pag.evaluate(async ([lon, lat]) => {
      SV.nav.vaiCaixa(lon - 0.015, lat - 0.012, lon + 0.015, lat + 0.012, 0);
      await new Promise(r => setTimeout(r, 900));
      const h = document.getElementById('hud');
      return { txt: h.innerText, oculto: h.hidden,
               meses: h.querySelectorAll('.tira .m').length,
               alt: (h.innerText.match(/de ([\d.]+) m a ([\d.]+) m/) || []).slice(1) };
    }, [lon, lat]);
    ok(!r.oculto && r.txt.indexOf(nome) >= 0 && r.txt.indexOf(mun) >= 0,
       `a HUD reconhece ${nome} (${mun})`, r.txt.split('\n').slice(0, 2).join(' / '));
    ok(r.meses === 12, `${nome}: o mostrador de frio e chuva tem os 12 meses`,
       r.meses + ' células');
    ok(r.alt.length === 2, `${nome}: a HUD diz a faixa de altitude da tela`,
       r.alt.join('–') || 'nenhuma');
    vistos.push(r.alt.join('-'));
    /* O defeito do "— true" na ficha de distrito foi este: um campo com
       formato inesperado nao quebra a pagina, ele IMPRIME. */
    ok(!/undefined|NaN|\[object|null/.test(r.txt),
       `${nome}: a HUD não imprime undefined, NaN nem [object Object]`,
       (r.txt.match(/undefined|NaN|\[object|null/) || [''])[0]);
  }
  ok(new Set(vistos).size >= 4,
     'a altitude muda de lugar para lugar — não é um número fixo',
     vistos.join(' | '));

  /* ---- a lama, barragem por barragem. "A lama do Bento Rodrigues e de
     Antonio Pereira sao diferentes": sao, e o mapa pintava as duas de
     vermelho. */
  await pag.evaluate(() => {
    SV.nav.vaiCaixa(-43.95, -20.65, -43.10, -19.99, 0);
    const i = [...document.querySelectorAll('#camadas input')]
      .find(x => /lama/i.test(x.closest('label').innerText));
    if (i && !i.checked) i.click();
  });
  await pag.waitForTimeout(1600);
  const lama = await pag.evaluate(() => ({
    cores: [...document.querySelectorAll('g[data-camada=mancha] path[data-lama]')]
      .map(e => e.getAttribute('fill')),
    chaves: [...document.querySelectorAll('g[data-camada=mancha] path[data-lama]')]
      .map(e => e.getAttribute('data-lama')),
    nomes: [...document.querySelectorAll('g[data-camada=mancha] text')]
      .map(t => t.textContent),
  }));
  ok(new Set(lama.cores).size >= 5,
     'cada barragem pinta a mancha dela com a sua cor',
     new Set(lama.cores).size + ' cores em ' + lama.chaves.length + ' manchas');
  ok(['Doutor', 'Timbopeba', 'Forquilhas', 'Xingu', 'Dicão Leste']
       .every(n => lama.nomes.includes(n)),
     'e leva o nome da barragem escrito em cima — a cor nunca é o único sinal',
     lama.nomes.join(', '));

  /* A legenda nomeia SO as manchas na tela. E a mesma regra que ja tinha
     consertado a legenda que anunciava sirene em Mariana: legenda
     contradizendo o painel ao lado e a primeira coisa que alguem aponta. */
  const soForquilhas = await pag.evaluate(async () => {
    SV.nav.vaiCaixa(-43.90, -20.45, -43.78, -20.34, 0);     // Miguel Burnier
    await new Promise(r => setTimeout(r, 900));
    return [...document.querySelectorAll('#legenda div')]
      .map(d => d.textContent.trim()).filter(x => /Lama/.test(x));
  });
  ok(soForquilhas.length === 1 && /Forquilhas/.test(soForquilhas[0]),
     'em Miguel Burnier a legenda só nomeia a lama que está ali',
     soForquilhas.join(' / ') || 'nenhuma');

  const dupla = await pag.evaluate(async () => {
    SV.nav.vaiCaixa(-43.53, -20.33, -43.44, -20.25, 0);     // Antônio Pereira
    await new Promise(r => setTimeout(r, 900));
    return [...document.querySelectorAll('#legenda div')]
      .map(d => d.textContent.trim()).filter(x => /Lama/.test(x));
  });
  ok(dupla.some(x => /Doutor/.test(x)) && dupla.some(x => /Timbopeba/.test(x)),
     'em Antônio Pereira ela nomeia as duas que saem dali, Doutor e Timbopeba',
     dupla.join(' / ') || 'nenhuma');

  /* ------------------ [16] a HUD e a legenda nao se cobrem */
  /* As duas nasceram absolutas no mesmo canto, uma ancorada no topo e a
     outra no pe. Enquanto a HUD foi curta ninguem viu; quando ela passou a
     trazer altitude, tira de 12 meses e frase, em Antonio Pereira a frase
     do clima terminava EMBAIXO da legenda, cortada no meio da palavra.
     Nenhum erro de console, nenhum teste vermelho -- so uma tela errada.
     Este teste olha a geometria das duas caixas, que e a unica coisa que
     teria acusado isso. */
  console.log('\n[16] a HUD e a legenda dividem o canto sem se cobrir');
  /* NUMA JANELA BAIXA, que e onde o defeito aparecia. A 1280x820 as duas
     caixas cabiam folgadas e este teste passava verde sobre o codigo
     quebrado -- foi preciso medir para descobrir que elas so competem
     quando o palco fica abaixo de uns 520 px, o que acontece num portatil
     de 1366x768 com as barras do navegador, e aconteceu na primeira vez
     que olhei o artefato publicado. Testar na janela larga era testar a
     folga, nao a regra. */
  const baixa = await navegador.newPage({ viewport: { width: 1200, height: 600 } });
  baixa.on('pageerror', e => erros.push('PAGEERROR(baixa): ' + e.message));
  await baixa.goto(ALVO + '#antonio');
  await baixa.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                              null, { timeout: 25000 });
  for (const vista of ['antonio', 'centro', 'mariana', 'cidade', 'minas']) {
    await baixa.click('button[data-vista="' + vista + '"]');
    await baixa.waitForFunction(() => !SV.nav.voando(), null, { timeout: 9000 });
    await baixa.waitForTimeout(2200);
    const cx = await baixa.evaluate(() => {
      /* numeros, nao DOMRect: um DOMRect atravessa o evaluate como {} e
         toda comparacao com ele vira NaN -- e NaN < NaN e false, ou seja
         "nao sobrepoe" para qualquer tela. */
      const r = (id) => {
        const e = document.getElementById(id);
        if (!e || e.hidden || !e.offsetParent) return null;
        const b = e.getBoundingClientRect();
        return b.height ? {left:b.left, right:b.right, top:b.top,
                           bottom:b.bottom, height:b.height} : null;
      };
      const h = r('hud'), l = r('legenda');
      const pb = document.getElementById('palco').getBoundingClientRect();
      const palco = {top: pb.top, bottom: pb.bottom};
      const cobre = (a, b) => !!a && !!b &&
        a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
      return {
        temHud: !!h, temLeg: !!l, sobrepoe: cobre(h, l),
        hudCortada: !!h && (h.bottom > palco.bottom + 1 || h.top < palco.top - 1),
        legCortada: !!l && (l.bottom > palco.bottom + 1),
        legNoPe: !!l && (palco.bottom - l.bottom) < 40
      };
    });
    ok(!cx.sobrepoe, vista + ': a legenda não cobre a HUD', JSON.stringify(cx));
    ok(!cx.hudCortada && !cx.legCortada,
       vista + ': nenhuma das duas sai do palco', JSON.stringify(cx));
    if (cx.temLeg) ok(cx.legNoPe, vista + ': e a legenda continua no pé',
                      JSON.stringify(cx));
  }
  await baixa.close();

  /* ------- [17] a geometria aguenta o zoom que o mapa de fato permite */
  /* O defeito que isto tranca nao foi um erro de calculo: foi um parametro
     que continuou certo enquanto o mundo em volta dele mudava. A tolerancia
     de simplificacao das curvas de nivel era 25 m, e o comentario ao lado
     dela justificava o numero contra "uma tela de 3,6 km". Depois o mapa
     passou a aproximar ate uma tela de 306 m -- doze vezes mais perto -- e
     ninguem voltou para reavaliar. Ali 25 m de desvio viram 74 pixels: a
     curva de nivel deixa de ser curva e vira uma escada, e foi isso que o
     Wander viu quando disse que "perde a qualidade".

     Por isso a checagem nao guarda numero nenhum escrito a mao. Ela
     pergunta a PAGINA qual e o zoom maximo de verdade e le do DISCO a
     geometria de verdade, e cruza as duas. Se alguem baixar o
     M_POR_PX_MIN ou afrouxar uma tolerancia, isto fica vermelho na hora. */
  console.log('\n[17] a geometria aguenta o zoom máximo que a página permite');
  const baseZoom = await pag.evaluate(() => {
    const r = document.getElementById('mapa').getBoundingClientRect();
    const vb = SV.nav.vb();
    // quantos pixels a largura do viewBox ocupa depois do encaixe "meet"
    return { minW: SV.nav.larguraMinVB(),
             larguraPx: Math.min(r.width, r.height * vb.w / vb.h) };
  });
  const telaM = baseZoom.minW * 111320;
  const mPorPx = telaM / baseZoom.larguraPx;
  console.log(`  no zoom máximo a tela tem ${telaM.toFixed(0)} m ` +
              `(${mPorPx.toFixed(3)} m por pixel)`);

  const COS19 = Math.cos(19 * Math.PI / 180);
  const medeSegmentos = (arquivo, campo) => {
    const d = JSON.parse(fs.readFileSync(
      path.join(RAIZ.replace('file://', ''), 'dados', 'mapa', arquivo), 'utf8'));
    const segs = [];
    for (const o of d[campo]) {
      const pts = o.l || [];
      for (let k = 1; k < pts.length; k++) {
        const dx = (pts[k][0] - pts[k-1][0]) * COS19 * 111320;
        const dy = (pts[k][1] - pts[k-1][1]) * 111320;
        const s = Math.hypot(dx, dy);
        if (s > 0) segs.push(s);
      }
    }
    segs.sort((a, b) => a - b);
    return { mediana: segs[Math.floor(segs.length / 2)],
             acimaDaTela: segs.filter(s => s > telaM).length / segs.length,
             n: segs.length };
  };

  /* Um segmento reto mais comprido que um terco da tela ja se le como
     "isto e um poligono, nao uma linha". A mediana tem de ficar abaixo
     disso, e praticamente nenhum segmento pode ser maior que a tela
     INTEIRA -- quando isso acontece a pessoa esta olhando para dentro de
     uma unica reta e o mapa parece sem detalhe nenhum. */
  for (const [nome, arquivo, campo] of [['ruas', 'ruas.json', 'vias'],
                                        ['curvas', 'curvas.json', 'curvas']]) {
    const m = medeSegmentos(arquivo, campo);
    console.log(`  ${nome}: ${m.n} segmentos, mediana ${m.mediana.toFixed(1)} m ` +
                `(${(m.mediana / mPorPx).toFixed(0)} px), ` +
                `${(m.acimaDaTela * 100).toFixed(1)}% maiores que a tela`);
    ok(m.mediana < telaM / 3,
       `${nome}: o segmento mediano cabe num terço da tela do zoom máximo`,
       `${m.mediana.toFixed(1)} m de ${(telaM / 3).toFixed(0)} m`);
    ok(m.acimaDaTela < 0.02,
       `${nome}: quase nenhum segmento é maior que a tela inteira`,
       `${(m.acimaDaTela * 100).toFixed(1)}%`);
  }

  /* O quantum de armazenamento e o outro jeito de perder a linha: com 4
     casas decimais o degrau e de 11 m, que no zoom maximo sao 33 pixels. */
  const quantum = (arquivo) => {
    const d = JSON.parse(fs.readFileSync(
      path.join(RAIZ.replace('file://', ''), 'dados', 'mapa', arquivo), 'utf8'));
    const lista = d.vias || d.curvas;
    let casas = 0;
    for (const o of lista.slice(0, 400))
      for (const p of (o.l || []).slice(0, 40))
        for (const v of p) {
          const t = String(v).split('.')[1];
          if (t) casas = Math.max(casas, t.length);
        }
    return Math.pow(10, -casas) * 111320;
  };
  for (const [nome, arquivo] of [['ruas', 'ruas.json'], ['curvas', 'curvas.json']]) {
    const q = quantum(arquivo);
    ok(q / mPorPx <= 4,
       `${nome}: o degrau de arredondamento some na tela (≤ 4 px)`,
       `${q.toFixed(2)} m = ${(q / mPorPx).toFixed(1)} px`);
  }

  /* ------------------------------------------- 18. a base da pra ver
     A paleta da base foi clareada de proposito uma vez, e com razao: curva,
     rua e ladeira estavam com o mesmo peso dos setores de risco e a tela
     virava emaranhado. So que recuou demais, e ninguem mediu contra o que
     ela de fato tem atras: PAPEL. A rua so e desenhada abaixo de 13 km e o
     sombreado so acima, entao rua e relevo nunca dividem a tela -- a base
     esta sempre sobre o fundo claro do piloto.

     Medido em 8/12/2026 em Antonio Pereira, o traco mais escuro da base
     estava em 1,77:1 contra esse fundo, e PIORAVA ao aproximar. O minimo da
     WCAG para um grafico que precisa ser visto e 3:1.

     Este teste nao guarda cor nenhuma escrita a mao: le as variaveis da
     PAGINA, compoe o papel a partir das mesmas duas cores e da mesma
     opacidade que a camada piloto usa, e cruza. Clarear a base de novo
     fica vermelho na hora. */
  console.log('\n[18] a base do mapa passa do piso de contraste');
  const cores = await pag.evaluate(() => {
    const cs = getComputedStyle(document.documentElement);
    const v = n => cs.getPropertyValue(n).trim();
    // a opacidade sai do DOM, nao de um numero repetido aqui: se a camada
    // piloto mudar de opacidade, o papel muda e a conta tem de acompanhar
    const piso = document.querySelector('[data-camada="piloto"] path');
    return { surface: v('--surface'), surface2: v('--surface-2'),
             viaBorda: v('--via-borda'), viaPe: v('--via-pe'), cota: v('--cota'),
             vermelho: v('--vermelho'), verde: v('--verde'),
             opac: piso ? +piso.getAttribute('fill-opacity') : null };
  });
  const rgb = h => { const m = h.replace('#', '');
    return [0, 2, 4].map(i => parseInt(m.slice(i, i + 2), 16)); };
  const lum = c => { const f = u => { u /= 255;
      return u <= 0.03928 ? u / 12.92 : Math.pow((u + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const razao = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p);
    return (x + 0.05) / (y + 0.05); };
  ok(cores.opac !== null && cores.opac > 0 && cores.opac <= 1,
     'a camada piloto declara a opacidade que forma o papel', `fill-opacity=${cores.opac}`);
  const papel = rgb(cores.surface2).map((c, i) =>
    Math.round(c * cores.opac + rgb(cores.surface)[i] * (1 - cores.opac)));
  console.log(`  papel #${papel.map(c => c.toString(16).padStart(2, '0')).join('').toUpperCase()}` +
              ` (${cores.surface2} a ${cores.opac} sobre ${cores.surface})`);
  for (const [nome, cor] of [['rua (--via-borda)', cores.viaBorda],
                             ['ladeira (--via-pe)', cores.viaPe]]) {
    const r = razao(rgb(cor), papel);
    ok(r >= 3, `${nome} passa de 3:1 contra o papel`, `${cor} = ${r.toFixed(2)}:1`);
  }
  /* A curva de nivel fica DE PROPOSITO abaixo de 3: e textura do terreno,
     nao o que se le para achar o caminho. Mas tem de dar para ver, e tem de
     continuar abaixo do risco -- senao a base toma a tela de volta. */
  const rCota = razao(rgb(cores.cota), papel);
  const rRisco = razao(rgb(cores.vermelho), papel);
  ok(rCota >= 2, 'a curva de nível dá para ver', `${cores.cota} = ${rCota.toFixed(2)}:1`);
  ok(rCota < rRisco, 'e continua abaixo do risco, que é quem manda na tela',
     `curva ${rCota.toFixed(2)}:1 < risco ${rRisco.toFixed(2)}:1`);

  /* ------------------------------------- 19. a pinca nao escapa pro navegador
     O gesto de pinca chega como roda COM ctrl. Barrado, vira zoom de
     viewBox e sai vetor. Nao barrado, quem amplia e o navegador, que
     ESTICA o quadro ja composto: embaca tudo de uma vez, texto incluido, e
     NAO volta com Ctrl+Shift+R -- recarregar traz o arquivo novo e mantem a
     lupa. Foi assim que uma correcao ja publicada passou dois dias
     parecendo nao ter chegado.

     O ouvinte morava no <svg>, e o seletor de camadas e a legenda sao <div>
     POR CIMA dele: em cima deles o evento nunca chegava ao ouvinte. Este
     teste poe o ponteiro em cada pedaco do palco e exige que o gesto seja
     barrado em todos. */
  console.log('\n[19] o gesto de pinça não escapa para o navegador');
  await pag.evaluate(() => {
    window.__pinca = [];
    document.addEventListener('wheel', ev => window.__pinca.push(
      { barrado: ev.defaultPrevented, alvo: ev.target.id || ev.target.tagName }),
      { passive: true });    // na bolha: ve o que ja foi barrado ou nao
  });
  const pedacos = await pag.evaluate(() => ['mapa', 'canto', 'canto-esquerdo'].map(n => {
    const e = document.getElementById(n);
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return r.width && r.height
      ? { n, x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) } : null;
  }).filter(Boolean));
  ok(pedacos.length >= 2, 'o palco tem painéis por cima do mapa para testar',
     pedacos.map(p => p.n).join(', '));
  for (const pe of pedacos) {
    const antes = (await pag.evaluate(() => window.__pinca)).length;
    await pag.mouse.move(pe.x, pe.y);
    await pag.keyboard.down('Control');
    await pag.mouse.wheel(0, -120);
    await pag.keyboard.up('Control');
    await pag.waitForTimeout(220);
    const vistos = (await pag.evaluate(() => window.__pinca)).slice(antes);
    ok(vistos.length > 0 && vistos.every(v => v.barrado),
       `pinça sobre "${pe.n}" é tratada pelo mapa, não pelo navegador`,
       vistos.map(v => v.alvo + (v.barrado ? ' barrado' : ' ESCAPOU')).join(', ') || 'nenhum evento');
  }
  /* E o aviso: quando mesmo assim o navegador estiver ampliando (pinca na
     tela do celular, que nao bloqueamos de proposito), a pessoa tem de ler
     o porque -- senao conclui que o mapa e ruim e tenta recarregar. */
  const lupa = await pag.evaluate(() => {
    const e = document.getElementById('lupa');
    if (!e) return null;
    const vv = window.visualViewport;
    return { existe: true, escondido: e.hidden, escala: vv ? vv.scale : null };
  });
  ok(lupa && lupa.existe, 'existe o aviso de "quem está ampliando é o navegador"');
  ok(lupa && lupa.escondido && Math.abs((lupa.escala || 1) - 1) < 0.05,
     'e ele fica calado enquanto a página não está ampliada',
     `escala=${lupa && lupa.escala}, escondido=${lupa && lupa.escondido}`);

  /* ------------------------------- 20. a imagem nunca aparece esticada
     O sombreado e a UNICA coisa raster do mapa. Se a pessoa aperta o "+" e
     a tela embaça, so pode ser ele -- vetor redesenhado nao borra. O
     limiar que o desliga ja errou duas vezes (8 km, depois 13 km) sempre
     por ser um NUMERO; agora sai da resolucao da propria imagem.

     Este teste nao guarda limiar nenhum. Ele desce o zoom e, em cada
     parada, mede quantos pixels FISICOS de tela um pixel da imagem ocupa.
     A regra e uma so: se a imagem esta na tela, ela nao pode estar
     esticada. E a troca tem de ser exata -- nunca os dois, nunca nenhum. */
  console.log('\n[20] a imagem do relevo nunca aparece esticada');
  await pag.evaluate(() => SV.nav.reenquadra());
  await pag.waitForTimeout(400);
  const leRelevo = () => pag.evaluate(() => {
    const vis = id => {
      const g = document.querySelector(`#mapa [data-camada="${id}"]`);
      return !!g && getComputedStyle(g).display !== 'none';
    };
    const im = document.querySelector('#mapa image');
    const r = im && im.getBoundingClientRect();
    const larguraPx = (window.SV.camadas.relevo || {}).px;
    return { km: +(SV.nav.vb().w * 111.32).toFixed(1),
             relevo: vis('relevo'), curvas: vis('curvas'),
             amp: (r && r.width && larguraPx)
               ? +(r.width * devicePixelRatio / larguraPx[0]).toFixed(2) : null };
  });
  for (const alvo of [120, 60, 40, 30, 22, 15, 8]) {
    let giros = 0;
    while ((await leRelevo()).km > alvo && giros < 500) {
      await pag.mouse.wheel(0, -200); await pag.waitForTimeout(20); giros++;
    }
    await pag.waitForTimeout(900);
    const m = await leRelevo();
    const quem = m.relevo ? `relevo ${m.amp}x` : (m.curvas ? 'curvas' : 'nenhum');
    ok(!(m.relevo && m.amp > 1.05),
       `tela de ${m.km} km: a imagem não está esticada`, quem);
    ok(m.relevo !== m.curvas,
       `tela de ${m.km} km: um dos dois desenha o terreno, nunca os dois`,
       `relevo=${m.relevo} curvas=${m.curvas}`);
  }

  console.log('\nerros de console: ' + (erros.length ? '\n  ' + erros.join('\n  ') : 'nenhum'));
  if (erros.length) falhas += erros.length;

  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  await navegador.close();
  process.exit(falhas ? 1 : 0);
})();
