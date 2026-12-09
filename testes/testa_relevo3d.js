/* O pacote relevo3d: a grade de altura de 50 m que o modo 3D vai ler.
 *
 * Por que este arquivo existe. Uma grade de elevação é um dado que não dá
 * erro de console quando está errado. Se o recorte desliza 2 km, se a base
 * muda de 400 para 500 m, se alguém troca o degrau de 10 m e esquece de
 * mexer na regra de leitura, o terreno continua desenhando -- só deixa de
 * ser o terreno de Ouro Preto. E um terreno plausível e falso é o defeito
 * que este projeto mais evita.
 *
 * Então o que este teste guarda é:
 *
 *   1. o metadado diz como ler a imagem, e bate com a imagem;
 *   2. a regra de leitura funciona NO NAVEGADOR, que é quem vai ler, e
 *      devolve as alturas que dados/relevo3d.py mediu;
 *   3. O INVARIANTE: há terreno embaixo de tudo o que o site desenha
 *      dentro da caixa. Sirene, ponto de encontro, barragem, vértice de
 *      mancha, lugar com ficha -- zero exceções. Foi medindo isto que
 *      descobrimos que recortar pelos três municípios apagava o chão sob
 *      as sirenes da Forquilha, em Itabirito, e sob a mancha da Doutor em
 *      Barra Longa;
 *   4. fora do recorte é SEM DADO, e não terreno inventado;
 *   5. o pacote é preguiçoso e cabe no orçamento.
 *
 * O que ele NÃO guarda: a cota publicada de um lugar. O modelo de elevação
 * lê o Itacolomi 17 m mais baixo que a cota oficial, e relevo.json já
 * declara essa folga. A pergunta aqui é se a grade de 50 m é a mesma coisa
 * que a grade fina, não se o SRTM acerta o cume.
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const PROJ = path.resolve(__dirname, '..');
const RAIZ = 'file://' + PROJ + '/site/';
const MAPA = path.join(PROJ, 'dados', 'mapa');

const le = a => JSON.parse(fs.readFileSync(path.join(MAPA, a), 'utf8'));
const META = le('relevo3d.json');
const RELEVO = le('relevo.json');

let falhas = 0, feitos = 0;
function ok(cond, nome, extra) {
  feitos++;
  if (cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}

/* ------------------------------------------------------------------
   O que o site promete desenhar: todo ponto e todo vértice de mancha.
   Lido dos mesmos arquivos que o mapa desenha, não de uma lista à mão
   -- uma lista à mão envelhece calada. */
function pontos(arq, rotulo) {
  if (!fs.existsSync(path.join(MAPA, arq))) return [];
  const g = le(arq), saida = [];
  for (const f of (g.features || [])) {
    const geo = f.geometry || {};
    if (geo.type !== 'Point') continue;
    const p = f.properties || {};
    saida.push({ o: rotulo, nome: p.nome || p.barragem || p.rotulo || '?',
                 lon: geo.coordinates[0], lat: geo.coordinates[1] });
  }
  return saida;
}
function verticesMancha(arq, rotulo, passo) {
  const g = le(arq), saida = [];
  for (const f of (g.features || [])) {
    const geo = f.geometry || {}, cs = geo.coordinates || [];
    let aneis = [];
    if (geo.type === 'Polygon') aneis = cs;
    else if (geo.type === 'MultiPolygon') for (const m of cs) aneis = aneis.concat(m);
    for (const anel of aneis)
      for (let k = 0; k < anel.length; k += passo)
        saida.push({ o: rotulo, nome: (f.properties || {}).barragem || '?',
                     lon: anel[k][0], lat: anel[k][1] });
  }
  return saida;
}

let PROMETIDOS = [];
for (const [arq, rot] of [['sirenes.geojson', 'sirene'],
                          ['pontos-encontro.geojson', 'ponto de encontro'],
                          ['barramentos.geojson', 'barragem'],
                          ['pontos-referencia.geojson', 'referência'],
                          ['pontos-sensiveis.geojson', 'ponto sensível'],
                          ['localidades.geojson', 'localidade']])
  PROMETIDOS = PROMETIDOS.concat(pontos(arq, rot));
PROMETIDOS = PROMETIDOS.concat(verticesMancha('mancha-inundacao.geojson',
                                              'vértice de mancha', 10));
for (const l of le('contornos.json').lugares) {
  const p = l.ponto || l.centro;
  if (p) PROMETIDOS.push({ o: 'lugar com ficha', nome: l.nome,
                           lon: p[0], lat: p[1] });
}

/* Lugares que estão DENTRO da caixa e FORA do recorte: sedes de municípios
   vizinhos que o piloto não cobre e aonde nenhuma mancha chega. Ali não há
   terreno nosso, e a imagem tem de dizer isso em vez de inventar. */
const FORA = [['sede de Itabirito', -43.8008, -20.2535],
              ['Congonhas', -43.8581, -20.4997],
              ['Ouro Branco', -43.6983, -20.5225]];

(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 800 } });
  const erros = [];
  pg.on('pageerror', e => erros.push(e.message));

  /* ================================================================
     [1] O METADADO DIZ COMO LER, E BATE COM A IMAGEM
     ---------------------------------------------------------------- */
  console.log('\n[1] o metadado diz como ler a imagem');
  const [NX, NY] = META.grade || [0, 0];
  ok(NX > 0 && NY > 0 && META.passo_m === 50 && META.degrau_m > 0 &&
     Number.isInteger(META.base_m) && META.sem_dado === 255,
     'passo, degrau, base e o valor de "sem dado" estão publicados',
     JSON.stringify({ NX, NY, passo: META.passo_m, degrau: META.degrau_m,
                      base: META.base_m, sem: META.sem_dado }));
  /* A regra de leitura em palavras, no próprio arquivo: sem ela, quem
     pegar só o PNG não sabe que 255 não é 2 950 m. */
  const sobre = (META._sobre || '') + ' ' + (META.aviso || '');
  ok(sobre.includes(String(META.degrau_m)) && sobre.includes(String(META.base_m)) &&
     /sem dado/i.test(sobre),
     'o texto do arquivo ensina a conta e avisa do 255');
  ok(/não .*levantamento|não é levantamento/i.test(META.aviso || ''),
     'o arquivo diz que é modelo de elevação, não levantamento');
  ok(META.recorte_regra && /risco/.test(META.recorte_regra),
     'a regra do recorte está escrita', META.recorte_regra);
  ok(META.aviso_borda && /caixa|borda/i.test(META.aviso_borda),
     'o arquivo avisa que o terreno acaba na borda da caixa');
  /* A faixa tem de caber nos 254 níveis utilizáveis, com folga de um. */
  const teto = META.base_m + 254 * META.degrau_m;
  ok(teto >= RELEVO.altura_max_m,
     'a faixa de 8 bits cobre o ponto mais alto da caixa',
     `teto ${teto} m, máximo ${RELEVO.altura_max_m} m`);
  ok(META.base_m <= RELEVO.altura_min_m,
     'a base não corta o ponto mais baixo da caixa',
     `base ${META.base_m} m, mínimo ${RELEVO.altura_min_m} m`);
  const cx = META.caixa, rc = RELEVO.caixa;
  ok(cx.lon0 === rc.lon0 && cx.lat0 === rc.lat0 &&
     cx.lon1 === rc.lon1 && cx.lat1 === rc.lat1,
     'a caixa é a mesma do sombreado (senão as duas camadas não casam)');

  /* ================================================================
     [2] A REGRA DE LEITURA, NO NAVEGADOR
     ----------------------------------------------------------------
     Decodificar em Node provaria que o PNG é um PNG. O que interessa é
     que o navegador -- o único leitor que o produto tem -- abre a imagem
     que SAIU DO EMPACOTADOR e devolve os mesmos bytes. Então o teste
     carrega o pacote de verdade, pelo carregador de verdade. */
  console.log('\n[2] a regra de leitura, no navegador, pelo pacote de verdade');
  await pg.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
  await pg.waitForTimeout(1500);
  /* Carregado como o mapa carrega: <script src>, e o pacote tem de se
     registrar sozinho em SV.camadas. Não chamamos a função interna
     carrega() de propósito -- o contrato é o registro, não o nome dela. */
  const carregou = await pg.evaluate(async () => {
    await new Promise((res, rej) => {
      const s = document.createElement('script');
      s.src = 'dados/relevo3d.js';
      s.onload = res; s.onerror = () => rej(new Error('não carregou'));
      document.head.appendChild(s);
    }).catch(e => { window.__erro = e.message; });
    if (window.__erro) return 'falhou: ' + window.__erro;
    const c = (window.SV && SV.camadas && SV.camadas.relevo3d) || null;
    if (!c) return 'o pacote carregou mas SV.camadas.relevo3d não existe';
    if (!/^data:image\/png;base64,/.test(c.png || ''))
      return 'o pacote não traz a imagem como data: URI';
    const img = new Image();
    await new Promise((res, rej) => { img.onload = res; img.onerror = rej; img.src = c.png; });
    const cv = document.createElement('canvas');
    cv.width = img.naturalWidth; cv.height = img.naturalHeight;
    cv.getContext('2d').drawImage(img, 0, 0);
    const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
    const n = cv.width * cv.height, bytes = new Uint8Array(n);
    for (let k = 0; k < n; k++) bytes[k] = d[k * 4];
    window.__g = { larg: cv.width, alto: cv.height, bytes: bytes, meta: c };
    return 'ok';
  });
  ok(carregou === 'ok', 'o navegador abre a imagem do pacote', carregou);
  if (carregou !== 'ok') { await nav.close(); process.exit(1); }

  /* O leitor, instalado na página: a conta do cabeçalho de relevo3d.py. */
  await pg.evaluate(() => {
    const g = window.__g, m = g.meta, c = m.caixa;
    window.__alturaEm = function (lon, lat) {
      const i = Math.floor((lon - c.lon0) / (c.lon1 - c.lon0) * g.larg);
      const j = Math.floor((c.lat1 - lat) / (c.lat1 - c.lat0) * g.alto);
      if (i < 0 || i >= g.larg || j < 0 || j >= g.alto) return 'fora da caixa';
      const v = g.bytes[j * g.larg + i];
      return v === m.sem_dado ? null : v * m.degrau_m + m.base_m;
    };
  });
  const dim = await pg.evaluate(() => [window.__g.larg, window.__g.alto]);
  ok(dim[0] === NX && dim[1] === NY,
     'a imagem tem o tamanho que o metadado anuncia', JSON.stringify(dim));

  /* As provas que o construtor mediu contra a grade fina de 6,5 M amostras.
     O construtor as publica; aqui conferimos que a imagem publicada ainda
     responde o mesmo -- é o elo entre o que foi medido e o que foi enviado. */
  for (const p of (META.conferencia || [])) {
    const h = await pg.evaluate(([lo, la]) => window.__alturaEm(lo, la),
                                [p.lon, p.lat]);
    ok(h === p.grade_3d_m,
       `${p.nome}: a imagem devolve os ${p.grade_3d_m} m que o construtor mediu`,
       `leu ${h}`);
    ok(h !== null && Math.abs(h - p.grade_fina_m) <= (META.tolerancia_conferencia_m || 20),
       `${p.nome}: a célula de 50 m não perdeu a grade fina`,
       `3D ${h} m, fina ${p.grade_fina_m} m`);
  }

  /* ================================================================
     [3] O INVARIANTE: TERRENO EMBAIXO DE TUDO O QUE O SITE DESENHA
     ----------------------------------------------------------------
     Esta é a razão de o recorte ser o que é. Se amanhã alguém acrescentar
     uma sirene em Itabirito, ou a mancha de uma barragem nova alcançar
     outro município, este teste fica vermelho antes de o 3D mentir. */
  console.log('\n[3] há terreno embaixo de tudo o que o site desenha');
  const r = await pg.evaluate(lista => {
    const sem = [], fora = [];
    for (const p of lista) {
      const h = window.__alturaEm(p.lon, p.lat);
      if (h === 'fora da caixa') fora.push(p);
      else if (h === null) sem.push(p);
    }
    return { total: lista.length, sem: sem.slice(0, 12), nsem: sem.length,
             nfora: fora.length,
             foraEx: fora.slice(0, 3).map(p => p.o + ' ' + p.nome) };
  }, PROMETIDOS);
  ok(r.nsem === 0,
     `nenhum dos ${r.total} pontos desenhados dentro da caixa está sem terreno`,
     r.nsem + ' sem: ' + JSON.stringify(r.sem));
  /* E a contrapartida honesta: o que está fora da CAIXA é limite da caixa,
     não do recorte, e o metadado tem de avisar. Se um dia a caixa crescer
     e isto virar zero, melhor -- o teste só exige que o aviso exista
     enquanto houver coisa desenhada fora dela. */
  ok(r.nfora === 0 || !!META.aviso_borda,
     `${r.nfora} pontos ficam fora da caixa, e o arquivo avisa disso`,
     JSON.stringify(r.foraEx));
  /* Os quatro lugares que o piloto nomeia como os três municípios: cada um
     tem de ter terreno na sede, senão o recorte errou o alvo inteiro. */
  for (const [nome, lon, lat] of [['Praça Tiradentes, Ouro Preto', -43.5035, -20.3856],
                                  ['sede de Mariana', -43.4166, -20.3777],
                                  ['sede de Catas Altas', -43.4086, -20.0725],
                                  ['Antônio Pereira', -43.4283, -20.2694]]) {
    const h = await pg.evaluate(([lo, la]) => window.__alturaEm(lo, la), [lon, lat]);
    ok(typeof h === 'number' && h > 400 && h < 2100, nome + ': tem terreno',
       String(h));
  }

  /* ================================================================
     [4] FORA DO RECORTE É SEM DADO, NÃO TERRENO INVENTADO
     ---------------------------------------------------------------- */
  console.log('\n[4] fora do recorte é "sem dado", e não terreno inventado');
  for (const [nome, lon, lat] of FORA) {
    const h = await pg.evaluate(([lo, la]) => window.__alturaEm(lo, la), [lon, lat]);
    ok(h === null, nome + ': sem dado (está fora do piloto e fora de mancha)',
       String(h));
  }
  const conta = await pg.evaluate(() => {
    const g = window.__g, s = g.meta.sem_dado;
    let com = 0;
    for (let k = 0; k < g.bytes.length; k++) if (g.bytes[k] !== s) com++;
    return { com: com, total: g.bytes.length };
  });
  const frac = conta.com / conta.total;
  ok(Math.abs(frac - META.fracao_com_dado) < 0.001,
     'a fração com dado é a que o arquivo publica',
     `imagem ${frac.toFixed(4)}, publicado ${META.fracao_com_dado}`);
  /* O recorte existe para pagar os 50 m. Se um dia ele cobrir quase tudo,
     o pacote dobra de peso e ninguém percebe pelo desenho. */
  ok(frac < 0.60, 'o recorte ainda é recorte (menos de 60% da caixa)',
     frac.toFixed(4));
  ok(META.celulas_so_do_risco > 0,
     'o recorte alcança células que só o risco alcança (fora dos municípios)',
     String(META.celulas_so_do_risco));

  /* ================================================================
     [5] O PACOTE É PREGUIÇOSO E CABE NO ORÇAMENTO
     ---------------------------------------------------------------- */
  console.log('\n[5] o pacote é preguiçoso e cabe no orçamento');
  const js = path.join(PROJ, 'site', 'dados', 'relevo3d.js');
  ok(fs.existsSync(js), 'o empacotador escreveu site/dados/relevo3d.js');
  const kb = fs.existsSync(js) ? fs.statSync(js).size / 1024 : 0;
  ok(kb > 0 && kb < 500, 'o pacote cabe em 500 KB', kb.toFixed(1) + ' KB');
  const html = fs.readFileSync(path.join(PROJ, 'site', 'mapa.html'), 'utf8');
  const eager = new RegExp('<script[^>]+src=["\']dados/relevo3d\\.js').test(html);
  ok(!eager, 'relevo3d.js NÃO entra na primeira carga (só sob demanda)');
  ok(erros.length === 0, 'nenhum erro de página', erros.join(' | '));

  await nav.close();
  console.log(`\n${feitos - falhas}/${feitos} verificações passaram`);
  process.exit(falhas ? 1 : 0);
})();
