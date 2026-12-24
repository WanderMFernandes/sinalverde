/* As três abas e as fichas de lugar, uma por distrito oficial.
 *
 * O que isto pega e o que nenhum outro teste pega: a ficha de distrito e
 * GERADA do dado (site/lugares.js), entao um campo com formato inesperado
 * nao quebra a pagina -- ele IMPRIME. Foi o que houve com `publico`, que e
 * booleano: a ficha de Antonio Pereira saiu dizendo "— true (fica isolado
 * na emergencia)" em todos os 27 pontos de encontro, inclusive nos 33 cujo
 * dado diz "Nao". Pagina sem erro de console, frase mentirosa sobre para
 * onde correr.
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const PROJ = path.resolve(__dirname, '..');
const RAIZ = 'file://' + PROJ + '/site/';

/* O numero de lugares sai do DADO, nao de uma constante aqui. Quando Catas
   Altas entrou, este teste pedia "23" em tres lugares e teria falhado com
   25 fichas corretas na tela -- teste vermelho por estar desatualizado e
   nao por haver defeito e teste que a gente aprende a ignorar. */
const FICHAS = JSON.parse(
  fs.readFileSync(path.join(PROJ, 'dados', 'mapa', 'fichas.json'), 'utf8'));
const N_LUGARES = Object.values(FICHAS.municipios)
  .reduce((n, lista) => n + lista.length, 0);
const N_MUNICIPIOS = Object.keys(FICHAS.municipios).length;

let falhas = 0, feitos = 0;
function ok(cond, nome, extra) {
  feitos++;
  if (cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}

(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 900 } });
  const erros = [];
  pg.on('pageerror', e => erros.push(e.message));

  /* ---------------------------------------------------- [1] as três abas */
  /* Eram duas até 22/12/2026, quando a maquete ganhou a sua galeria e virou
     a terceira. Chamava-se "O que vem aí" e virou "A maquete" em 24/12/2026:
     o nome antigo não dizia que ali existem 27 telas desenhadas, e o dono do
     projeto não achou a peça no próprio site. O teste continua existindo
     pela mesma razão de sempre -- as abas têm de ser as MESMAS nas duas
     páginas, e exatamente uma marcada -- e a lista está escrita por extenso
     de propósito: uma aba nova é decisão, não acidente. */
  const ABAS = ['Ficha', 'Mapa', 'A maquete'];
  const DESTINOS = 'index.html,mapa.html,maquete/index.html';
  console.log('\n[1] as três abas, iguais nas duas páginas');
  for (const [arq, atual] of [['index.html', 'Ficha'], ['mapa.html', 'Mapa']]) {
    await pg.goto(RAIZ + arq, { waitUntil: 'load' });
    await pg.waitForTimeout(900);
    const abas = await pg.evaluate(() =>
      [...document.querySelectorAll('#paginas a')].map(a => ({
        t: a.textContent.trim(), href: a.getAttribute('href'),
        atual: a.classList.contains('atual') })));
    ok(abas.length === ABAS.length && abas.every((a, i) => a.t === ABAS[i]),
       `${arq}: as abas são ${ABAS.join(', ')}`,
       JSON.stringify(abas.map(a => a.t)));
    const marcada = abas.filter(a => a.atual).map(a => a.t);
    ok(marcada.length === 1 && marcada[0] === atual,
       `${arq}: a aba marcada é "${atual}"`, marcada.join(',') || 'nenhuma');
    const destinos = abas.map(a => a.href).join(',');
    ok(destinos === DESTINOS,
       `${arq}: as abas apontam para os três destinos`, destinos);
  }

  /* --------------------------------------------------- [2] os lugares */
  console.log('\n[2] os lugares oficiais, e cada ficha de pé');
  await pg.goto(RAIZ + 'index.html', { waitUntil: 'load' });
  await pg.waitForTimeout(1000);
  const lugares = await pg.evaluate(() =>
    [...document.querySelectorAll('#seletor-lugar button')]
      .map(b => b.dataset.lugar));
  ok(lugares.length === N_LUGARES,
     `o seletor traz os ${N_LUGARES} distritos oficiais dos ` +
     `${N_MUNICIPIOS} municípios`,
     lugares.length + ' botões');
  ok(lugares.includes('antonio-pereira') && lugares.includes('mariana') &&
     lugares.includes('ouro-preto') && lugares.includes('passagem-de-mariana') &&
     lugares.includes('santa-rita-durao') && lugares.includes('catas-altas'),
     'entre eles Antônio Pereira, Mariana, Passagem, Santa Rita e Catas Altas');

  /* Cada ficha tem de desenhar, sem erro, com um titulo e o aviso. E
     NENHUMA pode imprimir "true"/"false"/"undefined"/"null" -- sinal de
     campo cru que vazou para a tela. */
  let semAviso = [], cru = [], vazias = [];
  for (const chave of lugares) {
    await pg.goto(RAIZ + 'index.html#lugar=' + chave, { waitUntil: 'load' });
    await pg.waitForTimeout(450);
    const r = await pg.evaluate(() => {
      const g = document.getElementById('ficha-gerada');
      const esc = document.getElementById('ficha-ouro-preto');
      const vivo = (g && !g.hidden) ? g : esc;
      const t = vivo ? vivo.innerText : '';
      return { h1: (vivo.querySelector('h1') || {}).textContent || '',
               aviso: /Defesa Civil/.test(t),
               cru: /(^|[\s(—>])(true|false|undefined|null|NaN)([\s.,)<]|$)/.test(t),
               n: t.length };
    });
    if (!r.aviso) semAviso.push(chave);
    if (r.cru) cru.push(chave);
    if (r.n < 400 || !r.h1) vazias.push(chave);
  }
  ok(!vazias.length, `todas as ${N_LUGARES} fichas desenham com título e corpo`,
     vazias.join(', '));
  ok(!semAviso.length,
     'todas trazem o aviso de não-validação da Defesa Civil',
     semAviso.join(', '));
  ok(!cru.length,
     'nenhuma imprime valor cru (true/false/null) na cara da pessoa',
     cru.join(', '));

  /* ---------------------------------------- [3] a ficha diz o que não tem */
  console.log('\n[3] a ausência dita em voz alta');
  await pg.goto(RAIZ + 'index.html#lugar=mariana', { waitUntil: 'load' });
  await pg.waitForTimeout(500);
  const mar = await pg.evaluate(() =>
    document.getElementById('ficha-gerada').innerText);
  /* O levantamento de deslizamento que temos cobre Ouro Preto. Zero setor
     em Mariana e ausencia de LEVANTAMENTO, nao ausencia de risco -- e a
     ficha tem de dizer qual das duas. */
  ok(/não temos o levantamento/i.test(mar),
     'Mariana diz que falta o levantamento, não que falta risco');
  ok(/Não temos:/.test(mar),
     'e lista o que não temos sobre o lugar');

  await pg.goto(RAIZ + 'index.html#lugar=antonio-pereira', { waitUntil: 'load' });
  await pg.waitForTimeout(500);
  const ap = await pg.evaluate(() =>
    document.getElementById('ficha-gerada').innerText);
  ok(/zona de autossalvamento/i.test(ap),
     'Antônio Pereira diz que está em zona de autossalvamento');
  ok(/ponto de equipe/i.test(ap),
     'e separa ponto de encontro do morador de ponto de equipe da mineradora');

  /* -------------------------------------- [4] o mapa chegou em Mariana */
  console.log('\n[4] o atalho de Mariana, que a malha viária nova pede');
  await pg.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
  await pg.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                           null, { timeout: 20000 });
  await pg.click('button[data-vista="mariana"]');
  await pg.waitForFunction(() => !SV.nav.voando(), null, { timeout: 9000 });
  await pg.waitForTimeout(3000);
  const m = await pg.evaluate(() => ({
    lugar: SV.nav.faixa(), km: SV.nav.km(),
    legenda: [...document.querySelectorAll('#legenda div')]
               .map(d => d.textContent),
    painel: document.querySelector('#painel').innerText,
    vias: [...document.querySelectorAll('g[data-camada="ruas"] path')]
            .reduce((n, el) => n + (el.getAttribute('d') || '').split('M').length - 1, 0),
  }));
  ok(m.lugar === 'mariana', 'o atalho pousa no lugar "mariana"', m.lugar);
  ok(m.vias > 200, 'e Mariana tem malha viária desenhada',
     (m.vias / 2).toFixed(0) + ' vias');
  /* O painel diz, com razao, que Mariana nao tem sirene nem rota. A
     legenda nao pode dizer o contrario na mesma tela: a caixa do grupo de
     rotas vai de Miguel Burnier a Santa Rita Durao e, antes da checagem
     feicao por feicao, anunciava as duas. */
  const anuncia = m.legenda.filter(t => /Sirene|Rota de fuga/.test(t));
  ok(!anuncia.length,
     'e a legenda não anuncia sirene nem rota onde o painel diz que não há',
     anuncia.join(', '));
  ok(/não tem sirene/.test(m.painel),
     'o painel de Mariana diz que não há sirene — e isso é informação');

  /* ------------- [4b] a tira da ficha e a tira da HUD, o mesmo lugar */
  /* Ouro Preto tem DUAS tiras de frio e chuva no produto: a da ficha, um
     array escrito a mao em site/index.html, e a da HUD, calculada de dez
     anos de ERA5. Duas derivacoes independentes da mesma afirmacao sobre o
     mesmo lugar -- e nada, antes deste teste, obrigava as duas a concordar.
     Divergiram de verdade: quatro meses, porque o nivel saia da media
     fracionaria de noites (marco 2,8) e nao da noite inteira (3) que a
     pessoa le. Duas tiras diferentes da mesma cidade em duas telas, na
     frente do Fabio, e pior do que qualquer uma das duas estar errada. */
  console.log('\n[4b] a tira da ficha e a tira da HUD dizem a mesma coisa');
  /* A cor do mes esta no style em linha, nas duas telas: var(--frioN). Ler
     dali, e nao o title, pega tambem uma deriva entre as duas paletas. */
  const leTira = (sel) => [...document.querySelectorAll(sel)].map(c => ({
    frio: +(/--frio(\d)/.exec(c.getAttribute('style') || '') || [0, -1])[1],
    chuva: c.querySelectorAll('i').length }));

  await pg.goto(RAIZ + 'index.html', { waitUntil: 'load' });
  await pg.waitForTimeout(900);
  const daFicha = await pg.evaluate(leTira, '#strip .mes');

  await pg.goto(RAIZ + 'mapa.html#centro', { waitUntil: 'load' });
  await pg.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                           null, { timeout: 20000 });
  await pg.waitForTimeout(3000);
  const daHUD = await pg.evaluate(leTira, '#hud .tira .m');

  ok(daFicha.length === 12 && daHUD.length === 12,
     'as duas tiras têm os 12 meses',
     daFicha.length + ' na ficha, ' + daHUD.length + ' na HUD');
  const difs = [];
  for (let i = 0; i < 12 && i < daFicha.length && i < daHUD.length; i++) {
    if (daFicha[i].frio !== daHUD[i].frio || daFicha[i].chuva !== daHUD[i].chuva)
      difs.push(`mês ${i + 1}: ficha ${daFicha[i].frio}/${daFicha[i].chuva}` +
                ` x HUD ${daHUD[i].frio}/${daHUD[i].chuva}`);
  }
  ok(!difs.length,
     'e concordam mês a mês, frio e chuva, para Ouro Preto',
     difs.join('; '));

  /* --------------------------------- [5] o mesmo no arquivo de pendrive */
  console.log('\n[5] e tudo isso no arquivo de pêndrive, sem rede');
  const rede = [];
  pg.on('request', r => { if (!/^(file|data|blob):/.test(r.url())) rede.push(r.url()); });
  await pg.goto(RAIZ + 'sinal-verde-offline.html', { waitUntil: 'load' });
  await pg.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                           null, { timeout: 20000 });
  await pg.waitForTimeout(1500);
  await pg.click('header .ir-ficha');
  await pg.waitForTimeout(700);
  const un = await pg.evaluate(() => ({
    fichaVisivel: !document.getElementById('pagina-ficha').hidden,
    lugares: document.querySelectorAll('#seletor-lugar button').length,
  }));
  ok(un.fichaVisivel, 'a aba Ficha abre a seção da ficha dentro do arquivo');
  /* Aqui lugares.js e embutido no corpo da ficha, que entra no documento
     em "</main>" -- ANTES do bloco de dados. Guardando SV.camadas na
     entrada do modulo, ele ficava {} para sempre: todos os lugares no
     arquivo, zero botao na tela, e nenhum erro de console para dizer por
     que. */
  ok(un.lugares === N_LUGARES, `e os ${N_LUGARES} lugares estão lá também`,
     un.lugares + ' botões');

  await pg.evaluate(() => {
    document.querySelectorAll('#seletor-lugar details').forEach(d => d.open = true);
  });
  await pg.click('#seletor-lugar button[data-lugar="antonio-pereira"]');
  await pg.waitForTimeout(600);
  const dest = await pg.evaluate(() => {
    const a = document.querySelector('#ficha-gerada a.vermapa');
    return { h1: (document.querySelector('#ficha-gerada h1') || {}).textContent,
             href: a && a.getAttribute('href') };
  });
  ok(dest.h1 === 'Antônio Pereira', 'a ficha do distrito desenha no arquivo único',
     dest.h1);
  /* No arquivo unico nao existe mapa.html. Um href para ele nao levanta
     erro de console -- so leva quem abriu do pendrive a uma pagina em
     branco, longe de qualquer um de nos. */
  ok(/^#ir-/.test(dest.href || ''),
     'e o "ver no mapa" dela é link interno, não aponta para mapa.html',
     dest.href);
  await pg.click('#ficha-gerada a.vermapa');
  await pg.waitForTimeout(2500);
  const volta = await pg.evaluate(() => ({
    escondida: document.getElementById('pagina-ficha').hidden,
    faixa: SV.nav.faixa() }));
  ok(volta.escondida && volta.faixa === 'antonio',
     'clicar nele fecha a ficha e leva a câmera a Antônio Pereira',
     JSON.stringify(volta));
  ok(!rede.length, 'e nada disso pediu uma requisição de rede',
     rede.slice(0, 3).join(', '));

  /* ================================================================
     [6] OS NOMES DOS DISTRITOS NO MAPA
     ----------------------------------------------------------------
     Ate dezembro o mapa nomeava QUATRO lugares dos 25. O resto estava no
     arquivo e nao era desenhado. Estas checagens prendem as tres decisoes
     que isso exigiu, porque nenhuma delas levanta erro de console se
     quebrar -- o mapa so fica mudo de novo. */
  console.log('\n[6] os nomes dos distritos no mapa');

  /* (a) O rotulo vai no `ponto`, e nao no `centro`, porque `centro` e o
     centroide do territorio e num distrito concavo cai FORA dele. Lido do
     disco: se um dia a geracao mudar de campo, isto fica vermelho. */
  const CONT = JSON.parse(fs.readFileSync(
    path.join(PROJ, 'dados', 'mapa', 'contornos.json'), 'utf8'));
  const dentroDoAnel = (pt, anel) => {
    let d = false;
    for (let i = 0, n = anel.length; i < n; i++) {
      const [x0, y0] = anel[i], [x1, y1] = anel[(i + 1) % n];
      if ((y0 > pt[1]) !== (y1 > pt[1]) &&
          pt[0] < (x1 - x0) * (pt[1] - y0) / (y1 - y0 + 1e-18) + x0) d = !d;
    }
    return d;
  };
  const semPonto = CONT.lugares.filter(l => !l.ponto).map(l => l.nome);
  ok(!semPonto.length && CONT.lugares.length === N_LUGARES,
     `os ${N_LUGARES} distritos têm ponto de rótulo`,
     semPonto.join(', ') || `${CONT.lugares.length} lugares`);
  const comAnel = CONT.lugares.filter(l => (l.l || []).length > 2);
  const foraP = comAnel.filter(l => !dentroDoAnel(l.ponto, l.l)).map(l => l.nome);
  const foraC = comAnel.filter(l => !dentroDoAnel(l.centro, l.l)).map(l => l.nome);
  ok(!foraP.length,
     `o ponto do rótulo cai dentro do próprio distrito nos ${comAnel.length} com polígono`,
     foraP.join(', '));
  ok(foraC.length > 0,
     'e o `centro` não serviria: ele cai fora em pelo menos um',
     `hoje: ${foraC.join(', ') || 'nenhum — o teste acima perdeu o sentido'}`);

  const naTela = () => [...document.querySelectorAll('#mapa text')]
    .filter(t => {
      if (t.style.visibility === 'hidden') return false;
      for (let g = t.parentNode; g && g.id !== 'mapa'; g = g.parentNode)
        if (g.style && g.style.display === 'none') return false;
      const b = t.getBoundingClientRect();
      const s = document.getElementById('mapa').getBoundingClientRect();
      return b.width && b.right > s.left && b.left < s.right &&
             b.bottom > s.top && b.top < s.bottom;
    }).map(t => t.textContent);

  const mapa = await nav.newPage({ viewport: { width: 1280, height: 820 } });
  await mapa.goto(RAIZ + 'mapa.html#cidade');
  await mapa.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(), null, { timeout: 30000 });
  await mapa.waitForTimeout(5000);
  const noMunicipio = await mapa.evaluate(naTela);
  const distritos = CONT.lugares.map(l => l.nome);
  const vistos = distritos.filter(
    n => noMunicipio.some(t => t === n || t === n + ' (sede)'));
  ok(vistos.length >= 15,
     'na tela do município o mapa nomeia pelo menos 15 dos distritos',
     `${vistos.length}: ${vistos.join(', ')}`);
  const repetido = noMunicipio.filter((n, i) => noMunicipio.indexOf(n) !== i);
  ok(!repetido.length, 'e nenhum nome sai duas vezes na mesma tela',
     [...new Set(repetido)].join(', '));

  /* (b) A sede tem de aparecer QUANDO A CAMERA CHEGA NELA. Com a regra
     antiga "Mariana (sede)" so existia de 13 a 80 km, entao a tela de
     Mariana nao tinha nome nenhum -- o mesmo defeito que o codigo ja tinha
     descrito para Antonio Pereira. */
  await mapa.click('[data-vista="mariana"]');
  await mapa.waitForTimeout(2800);
  const emMariana = await mapa.evaluate(naTela);
  ok(emMariana.indexOf('Mariana (sede)') >= 0,
     'parado em Mariana, a tela diz "Mariana (sede)"', emMariana.join(' · '));

  /* (c) ...menos onde ha ponto de orientacao. No centro historico quem
     nomeia e a praca, nao o municipio: e a escala em que a pessoa se acha. */
  await mapa.click('[data-vista="centro"]');
  await mapa.waitForTimeout(2800);
  const noCentro = await mapa.evaluate(naTela);
  ok(noCentro.indexOf('Praça Tiradentes') >= 0 &&
     noCentro.indexOf('Ouro Preto (sede)') < 0,
     'no centro histórico quem nomeia é a praça, não a sede',
     noCentro.join(' · '));
  await mapa.close();

  /* ----------------------------------------------------------------
     [7] O DESTAQUE VERDE DESENHA OS TRES MUNICIPIOS DO PILOTO
     ----------------------------------------------------------------
     Em dezembro o destaque desenhava ITABIRITO. Itabirito foi o terceiro
     municipio do piloto enquanto o criterio era a ZAS das Forquilhas;
     quando o piloto passou a ser Catas Altas, ruas.py, anm_boletins.py,
     as fichas e o painel seguiram e dados/malhas_ibge.py nao. O mapa
     ficou meses pintando de verde um municipio a oeste enquanto o resto
     da tela falava de outro, ao norte, e nada quebrou: a API do IBGE
     devolve 200 e um poligono valido para qualquer codigo.

     Nenhum teste pegou porque nenhum perguntava ONDE o poligono estava.
     Os dois abaixo perguntam, e de dois jeitos que se cobrem:

      (a) a LISTA sai do mesmo dado que as fichas, entao um municipio
          trocado na malha fica vermelho mesmo que o rotulo combine com
          o poligono;
      (b) a POSICAO e conferida contra a sede publicada em contornos.json,
          entao um poligono trocado fica vermelho mesmo que o nome esteja
          certo -- que e exatamente a forma que o defeito tinha. */
  console.log('\n[7] o destaque verde são os três municípios do piloto');

  const PIL = JSON.parse(fs.readFileSync(path.join(
    PROJ, 'dados', 'mapa', 'base', 'municipios-piloto.geojson'), 'utf8'));
  const naMalha = PIL.features.map(f => f.properties.nome).sort();
  const nasFichas = Object.keys(FICHAS.municipios).sort();
  ok(naMalha.length === N_MUNICIPIOS &&
     naMalha.join('|') === nasFichas.join('|'),
     `a malha do destaque traz os mesmos ${N_MUNICIPIOS} municípios das fichas`,
     `malha: ${naMalha.join(', ')}  ·  fichas: ${nasFichas.join(', ')}`);

  /* A sede e um ponto publicado, independente desta malha. Um poligono que
     diz "Catas Altas" e nao contem a sede de Catas Altas e outro municipio
     com a etiqueta trocada. */
  const sedes = {};
  CONT.lugares.forEach(l => { if (l.sede && l.ponto) sedes[l.nome] = l.ponto; });
  const aneisDe = g => g.type === 'Polygon' ? [g.coordinates[0]]
                                            : g.coordinates.map(p => p[0]);
  const semSede = [], comSedeAlheia = [];
  PIL.features.forEach(f => {
    const nome = f.properties.nome, aneis = aneisDe(f.geometry);
    const contem = pt => aneis.some(a => dentroDoAnel(pt, a));
    if (sedes[nome] && !contem(sedes[nome])) semSede.push(nome);
    Object.keys(sedes).forEach(outro => {
      if (outro !== nome && contem(sedes[outro]))
        comSedeAlheia.push(`${nome} contém a sede de ${outro}`);
    });
  });
  ok(!semSede.length && !comSedeAlheia.length,
     'cada polígono contém a sua própria sede, e só a sua',
     [...semSede.map(n => `${n} não contém a própria sede`),
      ...comSedeAlheia].join('; '));

  /* ----------------------------------------------------------------
     [8] O ATALHO DE CÂMERA MOSTRA O LUGAR QUE DIZ MOSTRAR
     ----------------------------------------------------------------
     A ficha de Catas Altas mandava para o quadro "antonio". O comentário
     que justificava dizia "a sede dela fica ao norte de Antônio Pereira"
     -- verdade geográfica que não sobrevive à medição: o quadro de Antônio
     Pereira tem 6,7 km e termina na latitude -20,265; a sede de Catas
     Altas está em -20,0748, 21 km ao norte. O link funcionava, não dava
     erro de console, e pousava noutro município.

     Este teste pergunta a única coisa que importa de um atalho de câmera:
     depois de clicar, o lugar pedido está DENTRO da tela? */
  console.log('\n[8] cada atalho de câmera contém o lugar que promete');

  const mapa2 = await nav.newPage({ viewport: { width: 1280, height: 860 } });
  await mapa2.goto(RAIZ + 'mapa.html');
  await mapa2.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                              null, { timeout: 30000 });
  await mapa2.waitForTimeout(3500);

  /* Os pontos saem do DADO, não daqui: contornos.json é a mesma fonte que
     o mapa usa para nomear os distritos. */
  const PROMETE = { cidade: 'Ouro Preto', centro: 'Ouro Preto',
                    mariana: 'Mariana', antonio: 'Antônio Pereira',
                    catasaltas: 'Catas Altas' };
  const ondeFica = {};
  CONT.lugares.forEach(l => { if (l.ponto) ondeFica[l.nome] = l.ponto; });

  for (const [vista, lugar] of Object.entries(PROMETE)) {
    const pt = ondeFica[lugar];
    if (!pt) { ok(false, `${vista}: o dado não tem ponto de ${lugar}`); continue; }
    const r = await mapa2.evaluate(async ([v, p]) => {
      const b = document.querySelector(`[data-vista="${v}"]`);
      if (!b) return { semBotao: true };
      b.click();
      await new Promise(r => setTimeout(r, 2600));
      const vb = SV.nav.vb(), COS0 = Math.cos(19 * Math.PI / 180);
      const x = p[0] * COS0, y = -p[1];
      return { dentro: x >= vb.x && x <= vb.x + vb.w &&
                       y >= vb.y && y <= vb.y + vb.h,
               faixa: (SV.medida && SV.medida().faixa) || '',
               largKm: +(vb.w * 111.32).toFixed(1) };
    }, [vista, pt]);
    if (r.semBotao) { ok(false, `não existe botão para a vista "${vista}"`); continue; }
    ok(r.dentro, `"${vista}" mostra ${lugar} (tela de ${r.largKm} km)`,
       `${lugar} caiu FORA da tela do atalho "${vista}"`);
  }
  await mapa2.close();

  /* ----------------------------------------------------------------
     [9] A PREVISÃO SE CALA QUANDO ENVELHECE
     ----------------------------------------------------------------
     Este é o único dado do projeto que fala de HOJE, e por isso o único
     que mente só por estar velho. A defesa inteira é uma linha em
     previsao.js: passada a validade, o bloco não é desenhado.

     Uma defesa que nunca foi vista falhar não é defesa. Estas checagens
     adiantam o relógio da página e exigem que o bloco SUMA. */
  console.log('\n[9] a previsão se cala quando a captura envelhece');

  const fich = await nav.newPage({ viewport: { width: 1100, height: 1000 } });
  await fich.goto(RAIZ + 'index.html');
  await fich.waitForTimeout(3000);

  const vivo = await fich.evaluate(() => {
    const c = document.getElementById('previsao-hoje');
    return { visivel: !!c && !c.hidden, idade: SV.previsao.idadeH(),
             fresca: SV.previsao.fresca(),
             temHoje: !!SV.previsao.hoje('Ouro Preto'),
             texto: c ? c.innerText : '' };
  });
  ok(vivo.fresca && vivo.visivel && vivo.temHoje,
     'com a captura nova, a previsão aparece',
     `fresca=${vivo.fresca} visível=${vivo.visivel} idade=${vivo.idade.toFixed(1)} h`);
  ok(/INMET/.test(vivo.texto) && /obtida em/.test(vivo.texto),
     'e ela diz de quem é e a que horas foi capturada',
     vivo.texto.slice(0, 90));

  /* Relógio adiantado em 100 dias. Não mexo no dado: mexo no AGORA, que é
     o que acontece de verdade com um pendrive na gaveta. */
  const velho = await fich.evaluate(() => {
    const real = Date.now;
    Date.now = () => real() + 100 * 24 * 3600 * 1000;
    const r = { fresca: SV.previsao.fresca(), html: SV.previsao.bloco('Ouro Preto') };
    SV.previsao.pinta('Ouro Preto');
    const c = document.getElementById('previsao-hoje');
    r.visivel = !!c && !c.hidden;
    r.texto = c ? c.innerText.trim() : '';
    Date.now = real;
    return r;
  });
  ok(!velho.fresca && velho.html === '' && !velho.visivel && !velho.texto,
     'cem dias depois, o bloco some inteiro — não vira "dado antigo"',
     `fresca=${velho.fresca} html=${velho.html.length} ch visível=${velho.visivel}`);

  /* Sem o pacote, o módulo não pode explodir: a ficha tem de abrir igual. */
  const semDado = await fich.evaluate(() => {
    const guarda = SV.camadas.previsao;
    delete SV.camadas.previsao;
    const r = { fresca: SV.previsao.fresca(), html: SV.previsao.bloco('Ouro Preto'),
                hoje: SV.previsao.hoje('Ouro Preto'),
                avisos: SV.previsao.avisos('Ouro Preto').length };
    SV.camadas.previsao = guarda;
    return r;
  });
  ok(!semDado.fresca && semDado.html === '' && semDado.hoje === null &&
     semDado.avisos === 0,
     'sem o pacote de previsão, o módulo devolve vazio em vez de quebrar');
  await fich.close();

  /* ================================================================
     [10] O "VER ESTE LUGAR NO MAPA" DE CADA FICHA POUSA NO LUGAR
     ----------------------------------------------------------------
     A seção [8] confere os BOTÕES DE VISTA contra o lugar que dá nome a
     eles. Não cobria o caminho que a pessoa realmente usa: o link dentro
     da ficha. Em 8/12/2026, com [8] verde, três fichas levavam para fora:

       Passagem de Mariana -> "centro"    3,6 km fora
       Santa Rita Durão    -> "antonio"   7,2 km fora, e noutro município
       Camargos            -> "mariana"   9,0 km fora

     É a falha de Catas Altas outra vez, e o teste escrito para ela não a
     pegou porque testava a coisa ao lado. Este aqui faz o percurso do
     usuário: abre a ficha, LÊ o href que está na tela, voa para onde ele
     manda e pergunta se o lugar prometido está na tela.

     Não lê a tabela ATALHO. Se alguém trocar a tabela por outra coisa, o
     teste continua valendo, porque ele testa a promessa, não a
     implementação. */
  console.log('\n[10] o "ver este lugar no mapa" de cada ficha pousa no lugar');

  const ondeFica10 = {};
  CONT.lugares.forEach(l => { if (l.ponto) ondeFica10[l.nome] = l.ponto; });
  const chave10 = n => n.normalize('NFD').replace(/[̀-ͯ]/g, '')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

  const fich10 = await nav.newPage({ viewport: { width: 900, height: 1200 } });
  await fich10.goto(RAIZ + 'index.html');
  await fich10.waitForTimeout(3500);

  const promessas = [];
  for (const nome of Object.keys(ondeFica10)) {
    const r = await fich10.evaluate(async h => {
      location.hash = '#lugar=' + h;
      window.dispatchEvent(new HashChangeEvent('hashchange'));
      await new Promise(r => setTimeout(r, 420));
      const vis = e => e.offsetParent !== null && !e.hidden;
      const a = [...document.querySelectorAll('a[href*="mapa.html#"]')].filter(vis)
        .find(e => /ver este lugar/i.test(e.innerText));
      const h1 = [...document.querySelectorAll('h1')].filter(vis)[0];
      return { href: a ? a.getAttribute('href') : null,
               titulo: h1 ? h1.innerText.trim() : '' };
    }, chave10(nome));
    if (r.href) promessas.push({ nome, vista: r.href.split('#')[1], titulo: r.titulo });
  }
  await fich10.close();
  ok(promessas.length >= 10, 'há fichas com link "ver este lugar no mapa"',
     `${promessas.length} fichas com link`);

  /* Cada vista é medida UMA vez; depois todos os lugares que apontam para
     ela são conferidos contra aquela tela. */
  const mapa10 = await nav.newPage({ viewport: { width: 1280, height: 860 } });
  await mapa10.goto(RAIZ + 'mapa.html');
  await mapa10.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(),
                               null, { timeout: 30000 });
  await mapa10.waitForTimeout(3500);
  const telaDe = {};
  for (const v of [...new Set(promessas.map(p => p.vista))]) {
    telaDe[v] = await mapa10.evaluate(async vista => {
      const b = document.querySelector(`[data-vista="${vista}"]`);
      if (!b) return null;
      b.click();
      await new Promise(r => setTimeout(r, 2600));
      const vb = SV.nav.vb();
      return { x: vb.x, y: vb.y, w: vb.w, h: vb.h, km: +(vb.w * 111.32).toFixed(1) };
    }, v);
  }
  await mapa10.close();

  const COS10 = Math.cos(19 * Math.PI / 180);
  let fora = [];
  for (const p of promessas) {
    const t = telaDe[p.vista];
    if (!t) { fora.push(`${p.nome}: não existe a vista "${p.vista}"`); continue; }
    const x = ondeFica10[p.nome][0] * COS10, y = -ondeFica10[p.nome][1];
    if (!(x >= t.x && x <= t.x + t.w && y >= t.y && y <= t.y + t.h)) {
      // distância até a borda, em km, para o relatório dizer o tamanho do erro
      const cx = Math.min(Math.max(x, t.x), t.x + t.w);
      const cy = Math.min(Math.max(y, t.y), t.y + t.h);
      const d = Math.hypot((x - cx) / COS10, y - cy) * 111.32;
      fora.push(`${p.nome} -> "${p.vista}" (${d.toFixed(1)} km fora)`);
    }
  }
  ok(fora.length === 0,
     `as ${promessas.length} fichas pousam no lugar que prometem`,
     fora.join(' · '));
  /* E o título da ficha tem de ser o lugar pedido -- senão o link pode
     estar certo e a pessoa estar lendo outra ficha. */
  const tituloErrado = promessas.filter(p =>
    chave10(p.titulo) !== chave10(p.nome)).map(p => `${p.nome}≠"${p.titulo}"`);
  ok(tituloErrado.length === 0, 'e cada ficha mostra o título do lugar pedido',
     tituloErrado.join(' · '));

  console.log('\nerros de console: ' +
              (erros.length ? '\n  ' + erros.join('\n  ') : 'nenhum'));
  if (erros.length) falhas += erros.length;
  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  await nav.close();
  process.exit(falhas ? 1 : 0);
})();
