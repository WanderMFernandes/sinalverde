/* A margem: quantos metros o lugar está acima do ponto mais próximo que a
 * mancha oficial alcançou -- e as três situações em que esse número NÃO
 * pode ser dito.
 *
 * Por que este teste existe. O número foi calculado errado três vezes
 * antes de ficar de pé, e as três vezes o código rodou sem erro nenhum:
 *
 *   1. maior cota da mancha num raio de 2 km  -> Antônio Pereira -65 m
 *      (o raio subia o vale até perto da barragem e media a altura da
 *      ORIGEM da lama, não do ponto que chega perto da gente)
 *   2. célula mais próxima, sem mais nada     -> Lavras Novas +658 m a
 *      19,4 km, com uma bacia inteira no meio
 *   3. corte arbitrário de 1 km               -> Catas Altas ficava de
 *      fora por 60 m de distância
 *
 * Nenhum dos três quebrava a página. Os três IMPRIMIAM. Um número com
 * unidade e fonte ao lado é lido como verdade, então o que este arquivo
 * guarda não é "a página abre": é a aritmética e o critério.
 *
 * E guarda uma palavra. "+7 m" nunca pode virar "seguro": a classe H6,
 * que é 92% da mancha do Doutor, é definida só por energia (HxV > 4 m²/s)
 * e NÃO declara altura máxima de lâmina. Está escrito em docs/41.
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const PROJ = path.resolve(__dirname, '..');
const RAIZ = 'file://' + PROJ + '/site/';

const FICHAS = JSON.parse(
  fs.readFileSync(path.join(PROJ, 'dados', 'mapa', 'fichas.json'), 'utf8'));
const LUGARES = [];
for (const [mun, lista] of Object.entries(FICHAS.municipios))
  for (const f of lista) LUGARES.push(Object.assign({ municipio: mun }, f));

const ALCANCE_KM = 40;          // dados/fichas.py: além disto não se pergunta
const CLASSES = ['H1', 'H2', 'H3', 'H4', 'H5', 'H6'];

const chave = n => n.normalize('NFD').replace(/[̀-ͯ]/g, '')
  .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

let falhas = 0, feitos = 0;
function ok(cond, nome, extra) {
  feitos++;
  if (cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}

(async () => {
  /* ================================================================
     [1] TODO DISTRITO RESPONDE A PERGUNTA, DE UM JEITO OU DE OUTRO
     ---------------------------------------------------------------- */
  console.log('\n[1] todo distrito traz a medição, e só um dos três ramos');
  const semMargem = LUGARES.filter(f => !(f.margem && f.margem.pior))
    .map(f => f.nome);
  ok(semMargem.length === 0,
     `os ${LUGARES.length} distritos trazem margem.pior`, semMargem.join(' · '));

  const ramo = m => m.dentro_da_mancha ? 'dentro'
    : m.ha_divisor ? 'divisor'
    : m.margem_m != null ? 'numero' : 'nenhum';

  const sem = [], conta = { dentro: 0, divisor: 0, numero: 0 };
  for (const f of LUGARES) {
    const m = f.margem.pior, r = ramo(m);
    if (r === 'nenhum') sem.push(f.nome); else conta[r]++;
    /* os ramos têm de ser exclusivos no DADO, não só na ordem dos ifs da
       tela: um ponto dentro da mancha com ha_divisor=true renderizaria
       certo hoje e errado no dia em que alguém trocar a ordem. */
    if (m.dentro_da_mancha && m.ha_divisor) sem.push(f.nome + ' (dentro E divisor)');
  }
  ok(sem.length === 0, 'cada um cai em exatamente um ramo, no dado',
     sem.join(' · '));
  console.log(`  dentro da mancha ${conta.dentro} · divisor ${conta.divisor}` +
              ` · número ${conta.numero}`);
  ok(conta.numero >= 3,
     'há distritos com número de verdade (senão o teste não testa nada)',
     conta.numero + ' com número');

  /* ================================================================
     [2] A ARITMÉTICA FECHA
     ---------------------------------------------------------------- */
  console.log('\n[2] a aritmética de cada número fecha com as duas cotas');
  const erradas = [], longes = [], invertidos = [];
  for (const f of LUGARES) {
    const m = f.margem.pior;
    if (m.km_ate_mancha != null && m.km_ate_mancha > ALCANCE_KM)
      longes.push(`${f.nome} ${m.km_ate_mancha} km`);
    if (ramo(m) !== 'numero') continue;
    if (m.margem_m !== m.cota_ponto - m.cota_mancha)
      erradas.push(`${f.nome}: ${m.margem_m} ≠ ${m.cota_ponto}-${m.cota_mancha}`);
    if (!(m.cota_ponto > 300 && m.cota_ponto < 2200) ||
        !(m.cota_mancha > 300 && m.cota_mancha < 2200))
      erradas.push(`${f.nome}: cota fora da faixa de Minas`);
  }
  ok(erradas.length === 0,
     'margem_m = cota do ponto − cota do terreno sob a mancha',
     erradas.join(' · '));
  ok(longes.length === 0,
     `nenhuma medição vem de mais de ${ALCANCE_KM} km`, longes.join(' · '));

  /* O espigão só vale como motivo se ele for mesmo mais alto que os dois
     -- é essa a frase que a tela imprime. */
  for (const f of LUGARES) {
    const m = f.margem.pior;
    if (!m.ha_divisor) continue;
    if (m.cota_do_divisor == null || m.cota_do_divisor <= m.cota_ponto)
      invertidos.push(`${f.nome}: espigão ${m.cota_do_divisor} ≤ ponto ${m.cota_ponto}`);
    if (m.cota_mancha != null || m.margem_m != null)
      invertidos.push(`${f.nome}: com divisor, mas ainda traz número`);
  }
  ok(invertidos.length === 0,
     'onde há espigão, ele é mais alto que o ponto e não sobra número',
     invertidos.join(' · '));

  /* ================================================================
     [3] A CLASSE OFICIAL VEM INTEIRA, E H6 NÃO GANHA TETO
     ---------------------------------------------------------------- */
  console.log('\n[3] a classe H vem do PAEBM com os três textos');
  const classeRuim = [];
  for (const f of LUGARES) {
    const m = f.margem.pior;
    if (m.classe == null) continue;
    if (!CLASSES.includes(m.classe)) classeRuim.push(`${f.nome}: "${m.classe}"`);
    const t = m.classe_texto;
    if (!t || !t.criterio || !t.efeito_oficial || !t.em_palavra_de_gente)
      classeRuim.push(`${f.nome}: classe_texto incompleto`);
    /* H6 é definida só por energia. Se um dia aparecer "H<" no critério
       dela, a frase da ficha que diz "não declara altura máxima" virou
       mentira e este teste tem de ficar vermelho. */
    if (m.classe === 'H6' && t && /H\s*<|H&lt;/.test(t.criterio))
      classeRuim.push('H6 passou a declarar altura de lâmina: reveja docs/41');
  }
  ok(classeRuim.length === 0,
     'toda classe é H1–H6 e traz critério, efeito oficial e palavra de gente',
     classeRuim.join(' · '));

  /* ================================================================
     [4] A ÁREA MEDIDA É UMA ÁREA, NÃO UM PONTO
     ----------------------------------------------------------------
     Regressão de 8/12/2026: distrito sem polígono do OSM saía com
     raio_km=0. "Área" de um ponto só: Morro D'Água Quente dizia
     "763–763 m, 1 681 amostras" e ZERO barragem, sirene e rota, estando
     numa ZAS com 3 sirenes, 4 pontos de encontro e 11 rotas. A ficha
     ficava verde por falta de área, não por falta de risco. */
  console.log('\n[4] a área de cada distrito é uma área de verdade');
  const chatas = [], rotulo = [];
  for (const f of LUGARES) {
    const a = f.altitude || {};
    if (!(a.amostras > 300)) chatas.push(`${f.nome}: ${a.amostras} amostras`);
    if (!(a.max > a.min)) chatas.push(`${f.nome}: ${a.min}–${a.max} m, plana`);
    /* E o rótulo não pode prometer um raio que não foi usado. O defeito
       era exatamente este: o distrito sem polígono media um ponto de raio
       zero e a ficha dizia, embaixo, "raio de 4 km". */
    const PERMITIDOS = ['polígono oficial', 'ponto da cidade, raio de 4 km',
                        'ponto da localidade, raio de 2 km'];
    if (!PERMITIDOS.includes(f.limite))
      rotulo.push(`${f.nome}: limite desconhecido "${f.limite}"`);
    else if (f.sede && f.limite.includes('localidade'))
      rotulo.push(`${f.nome}: é sede e diz "localidade"`);
    else if (!f.sede && f.limite.includes('cidade'))
      rotulo.push(`${f.nome}: não é sede e diz "cidade"`);
  }
  ok(chatas.length === 0, 'nenhum distrito virou ponto só', chatas.join(' · '));
  ok(rotulo.length === 0,
     'o rótulo do limite conta o que foi medido de fato', rotulo.join(' · '));

  const mdq = LUGARES.find(f => chave(f.nome) === 'morro-d-agua-quente');
  const n = v => (typeof v === 'number' ? v : (v || []).length);
  ok(mdq && n(mdq.sirenes) > 0 && n(mdq.rotas) > 0 && n(mdq.barragens) > 0,
     "Morro D'Água Quente, que está em ZAS, traz sirene, rota e barragem",
     mdq ? `sir=${n(mdq.sirenes)} rot=${n(mdq.rotas)} barr=${n(mdq.barragens)}` : 'sumiu');

  /* ================================================================
     [5] A TELA: O CARTÃO DA MANCHA VEM PRIMEIRO E DIZ O QUE O DADO DIZ
     ---------------------------------------------------------------- */
  console.log('\n[5] o cartão na tela bate com o dado, ficha por ficha');
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 900, height: 1400 } });
  const erros = [];
  pg.on('pageerror', e => erros.push(e.message));
  await pg.goto(RAIZ + 'index.html', { waitUntil: 'load' });
  await pg.waitForTimeout(3000);

  const vistos = [];
  for (const f of LUGARES) {
    const r = await pg.evaluate(async h => {
      location.hash = '#lugar=' + h;
      window.dispatchEvent(new HashChangeEvent('hashchange'));
      await new Promise(r => setTimeout(r, 300));
      const vis = e => e.offsetParent !== null && !e.hidden;
      const cards = [...document.querySelectorAll('article.c')].filter(vis);
      const i = cards.findIndex(c => {
        const t = c.querySelector('.tag');
        return t && t.textContent.trim() === 'mancha';
      });
      if (i < 0) return { tem: false, nCards: cards.length };
      const c = cards[i];
      /* O texto oficial do PAEBM é citado dentro de <i>. A regra de
         docs/41 é sobre a NOSSA voz: a classe H1 do documento diz
         "geralmente seguro para veículos, pessoas e edifícios", e
         apagar uma citação atribuída seria pior do que o problema que
         a regra resolve. Então separamos as duas vozes. */
      const copia = c.cloneNode(true);
      copia.querySelectorAll('i').forEach(e => e.remove());
      return { tem: true, pos: i, nCards: cards.length,
               classe: c.className, texto: c.innerText,
               vozPropria: copia.innerText };
    }, chave(f.nome));
    vistos.push({ nome: f.nome, m: f.margem.pior, r: r });
  }

  /* Ouro Preto sede é a única ficha escrita à mão: ela não passa pelo
     gerador, então não tem este cartão -- e isso é esperado, não falha.
     O teste registra a exceção em vez de fingir que ela não existe. */
  const manual = new Set(['ouro-preto']);
  const gerados = vistos.filter(v => !manual.has(chave(v.nome)));

  const faltando = gerados.filter(v => !v.r.tem).map(v => v.nome);
  ok(faltando.length === 0,
     `as ${gerados.length} fichas geradas trazem o cartão da mancha`,
     faltando.join(' · '));
  const naoPrimeiro = gerados.filter(v => v.r.tem && v.r.pos !== 0)
    .map(v => `${v.nome} em ${v.r.pos + 1}º`);
  ok(naoPrimeiro.length === 0,
     'e ele é o PRIMEIRO cartão da ficha, não um detalhe lá embaixo',
     naoPrimeiro.join(' · '));
  const sobrouManual = vistos.filter(v => manual.has(chave(v.nome)) && v.r.tem)
    .map(v => v.nome);
  ok(sobrouManual.length === 0,
     'e a ficha escrita à mão continua sendo a escrita à mão',
     sobrouManual.join(' · '));

  /* o ramo da tela é o ramo do dado */
  const trocados = [], numErrado = [], corErrada = [];
  for (const v of gerados) {
    if (!v.r.tem) continue;
    const m = v.m, t = v.r.texto, r = ramo(m);
    const diz = {
      dentro: /dentro<?\/?b?>? ?da mancha|está dentro da mancha/i.test(t),
      divisor: /espigão/i.test(t),
      numero: /m acima|m abaixo/i.test(t) };
    const naTela = Object.keys(diz).filter(k => diz[k]);
    if (naTela.length !== 1 || naTela[0] !== r)
      trocados.push(`${v.nome}: dado "${r}", tela "${naTela.join('+') || 'nada'}"`);

    if (r === 'numero') {
      const esperado = String(Math.abs(m.margem_m));
      if (!new RegExp('\\b' + esperado + ' m (acima|abaixo)\\b').test(t))
        numErrado.push(`${v.nome}: não achei "${esperado} m" no cartão`);
      /* a faixa de leitura: <=20 m grita, <=60 m avisa, acima disso informa */
      const esperaCor = Math.abs(m.margem_m) <= 20 || m.margem_m < 0 ? 'perigo'
        : Math.abs(m.margem_m) <= 60 ? 'atencao' : '';
      const tem = /\bperigo\b/.test(v.r.classe) ? 'perigo'
        : /\batencao\b/.test(v.r.classe) ? 'atencao' : '';
      if (tem !== esperaCor)
        corErrada.push(`${v.nome} (${m.margem_m} m): "${tem}" ≠ "${esperaCor}"`);
      /* e a distância tem de estar escrita junto: o número sozinho não
         diz nada sem saber de ONDE ele foi medido */
      if (!/\d[\d.,]* ?(m|km)\b[^]*daqui/i.test(t))
        numErrado.push(`${v.nome}: o cartão não diz a que distância passa a mancha`);
    }
    if (r === 'divisor' && !new RegExp(String(m.cota_do_divisor)).test(t))
      trocados.push(`${v.nome}: o cartão não traz a cota do espigão`);
  }
  ok(trocados.length === 0, 'cada ficha mostra o ramo que o dado manda',
     trocados.join(' · '));
  ok(numErrado.length === 0, 'o número na tela é o número do dado, com a distância',
     numErrado.join(' · '));
  ok(corErrada.length === 0, 'a cor do cartão segue a faixa de leitura',
     corErrada.join(' · '));

  /* ================================================================
     [6] A PALAVRA QUE NÃO PODE APARECER
     ----------------------------------------------------------------
     Regra de docs/41, não é estilo: a H6 domina estas manchas e não
     declara altura máxima de lâmina. "Está 7 m acima do ponto mais
     próximo que a simulação alcançou" é o que o dado sustenta. "Está
     seguro" não é, e numa emergência a diferença entre as duas frases é
     a diferença entre sair e ficar. */
  console.log('\n[6] o cartão nunca promete segurança');
  const prometeu = [], semRessalva = [], semMetodo = [];
  for (const v of gerados) {
    if (!v.r.tem) continue;
    const t = v.r.texto;
    const nosso = v.r.vozPropria.replace(/não é margem de segurança/gi, '');
    const PROIBIDO = /\b(seguro|segura|seguran[çc]a|a salvo|fora de perigo|sem risco|pode ficar)\b/i;
    if (PROIBIDO.test(nosso))
      prometeu.push(`${v.nome}: "${(nosso.match(/.{0,45}(seguro|segura|seguran[çc]a|a salvo|fora de perigo|sem risco|pode ficar).{0,45}/i) || [''])[0].trim()}"`);
    if (ramo(v.m) === 'numero') {
      if (!/H6/.test(t) || !/não declara/i.test(t))
        semRessalva.push(v.nome);
      if (!/mais pr[óo]ximo/i.test(t) || !/divisor de [áa]guas/i.test(t))
        semMetodo.push(v.nome);
    }
    if (ramo(v.m) === 'divisor' && !/não.{0,30}quer dizer/i.test(t))
      semRessalva.push(v.nome + ' (espigão sem a ressalva)');
  }
  ok(prometeu.length === 0,
     'nenhum cartão da mancha diz "seguro", "a salvo" ou "sem risco"',
     prometeu.join(' · '));
  ok(semRessalva.length === 0,
     'todo número vem com a ressalva da H6, e todo espigão com a dele',
     semRessalva.join(' · '));
  ok(semMetodo.length === 0,
     'e todo número diz como foi medido (ponto mais próximo, sem divisor)',
     semMetodo.join(' · '));

  console.log('\nerros de console: ' +
              (erros.length ? '\n  ' + erros.join('\n  ') : 'nenhum'));
  if (erros.length) falhas += erros.length;
  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  await nav.close();
  process.exit(falhas ? 1 : 0);
})();
