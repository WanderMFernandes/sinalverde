/* O inventário dos 43 riscos, no mapa e na ficha.
 *
 * O que isto protege: a regra do alcance. Um risco cujo dado é por
 * município ou por região NUNCA pode virar desenho — pintar um bairro com
 * um número municipal é inventar precisão que a fonte não tem, e no caso de
 * crime é estigma com cara de dado oficial (doc 33). A regra já quebrou uma
 * vez no próprio arquivo de dados: `serpente` estava marcada para o mapa com
 * alcance `regiao`, e o GBIF tem coordenada de Bothrops perto de Ouro Preto,
 * então alguém teria plotado.
 *
 * Protege também contra a lacuna silenciosa: risco fora do mapa tem que
 * dizer por quê. Sumir é a falha que este produto inteiro existe para não
 * cometer.
 */
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const RAIZ = path.resolve(__dirname, '..');
const URL_RAIZ = 'file://' + RAIZ + '/';

let falhas = 0, feitos = 0;
function ok(cond, nome, extra){
  feitos++;
  if(cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}

const CB = JSON.parse(fs.readFileSync(
  path.join(RAIZ, 'dados', 'mapa', 'cobertura-riscos.json'), 'utf8'));

(async () => {
  console.log('\n[1] o próprio balanço, antes de qualquer tela');
  const soma = Object.keys(CB.situacoes)
    .reduce((a, k) => a + (CB.resumo[k] || 0), 0);
  ok(soma === CB.resumo.total,
     'os baldes somam o total de riscos', `${soma} vs ${CB.resumo.total}`);

  const grosso = CB.riscos.filter(r =>
    ['municipio', 'regiao'].includes(r.alcance) && r.no_mapa);
  ok(grosso.length === 0,
     'nenhum risco de grão município/região está marcado para o mapa',
     grosso.map(r => r.id).join(', '));

  const mudos = CB.riscos.filter(r => !r.no_mapa && !r.porque_nao_no_mapa);
  ok(mudos.length === 0,
     'todo risco fora do mapa diz por quê', mudos.map(r => r.id).join(', '));

  const semCamada = CB.riscos.filter(r => r.no_mapa && !r.camadas.length);
  ok(semCamada.length === 0,
     'nenhum risco diz estar no mapa sem camada no disco',
     semCamada.map(r => r.id).join(', '));

  const sensiveis = CB.riscos.filter(r => r.situacao === 'nunca_publico');
  ok(sensiveis.every(r => !r.no_mapa && !r.na_ficha),
     'o que é sensível não vai nem ao mapa nem à ficha',
     sensiveis.map(r => r.id).join(', '));

  const navegador = await chromium.launch();

  for (const [nome, url, sel] of [
      ['mapa',     URL_RAIZ + 'site/mapa.html#cidade',          '#painel'],
      ['ficha',    URL_RAIZ + 'site/index.html',                '#cobertura-ficha'],
      ['pendrive', URL_RAIZ + 'site/sinal-verde-offline.html',  '#cobertura-ficha']]) {
    console.log(`\n[2] ${nome}`);
    const pag = await navegador.newPage({ viewport: { width: 1280, height: 900 } });
    const erros = [];
    pag.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
    pag.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));
    await pag.goto(url);
    // No arquivo único a ficha nasce dentro de um <div hidden> e só aparece
    // quando se alterna para ela. Isso é o certo, não um defeito: o arquivo
    // abre no mapa. O teste é que precisa abrir a ficha antes de olhar.
    if (nome === 'pendrive') {
      await pag.waitForTimeout(1200);
      await pag.click('header .ir-ficha');
      await pag.waitForTimeout(400);
    }
    await pag.waitForSelector(sel + ' .cobertura .cat', { timeout: 20000 })
      .catch(() => {});
    await pag.waitForTimeout(500);

    const v = await pag.evaluate((s) => {
      const r = document.querySelector(s);
      if (!r) return null;
      return {
        cats: [...r.querySelectorAll('.cobertura .cat')].map(c => ({
          nome: c.querySelector('.nome').textContent.trim().toLowerCase(),
          prop: c.querySelector('.prop').textContent.trim(),
          riscos: c.querySelectorAll('.risco').length,
          aberta: c.classList.contains('aberta'),
          corpoVisivel: getComputedStyle(c.querySelector('.corpo')).display !== 'none'
        })),
        total: r.querySelectorAll('.cobertura .risco').length,
        semChip: [...r.querySelectorAll('.cobertura .risco')]
                   .filter(e => !e.querySelector('.chip')).length
      };
    }, sel);

    ok(v !== null, `${nome}: o bloco existe`);
    if (v) {
      ok(v.cats.length === Object.keys(CB.categorias).length,
         `${nome}: as ${Object.keys(CB.categorias).length} categorias aparecem`,
         'vi ' + v.cats.length);
      ok(v.total === CB.resumo.total,
         `${nome}: os ${CB.resumo.total} riscos aparecem`, 'vi ' + v.total);
      ok(v.semChip === 0, `${nome}: todo risco tem a sua situação visível`,
         v.semChip + ' sem chip');
      const erradas = v.cats.filter(c => {
        const d = CB.categorias[c.nome];
        return !d || c.prop !== `${d.no_mapa}/${d.total} no mapa`;
      });
      ok(erradas.length === 0, `${nome}: as contas batem com o JSON`,
         erradas.map(c => c.nome + '=' + c.prop).join(', '));
      ok(v.cats.every(c => !c.corpoVisivel),
         `${nome}: começa fechado — 43 linhas abertas afogam a página`);
    }

    // abre a primeira categoria
    const cab = pag.locator(sel + ' .cobertura .cabeca').first();
    if (await cab.count()) {
      await cab.click();
      await pag.waitForTimeout(200);
      ok(await pag.locator(sel + ' .cobertura .cat').first()
            .evaluate(c => getComputedStyle(c.querySelector('.corpo')).display !== 'none'),
         `${nome}: clicar abre a categoria`);
    }

    console.log('  erros de console: ' + (erros.length ? erros.join(' | ') : 'nenhum'));
    if (erros.length) falhas += erros.length;
    await pag.close();
  }

  console.log('\n[3] a vista "A cidade inteira"');
  const pag = await navegador.newPage({ viewport: { width: 1280, height: 900 } });
  const erros = [];
  pag.on('pageerror', e => erros.push('PAGEERROR: ' + e.message));
  await pag.goto(URL_RAIZ + 'site/mapa.html#cidade');
  await pag.waitForFunction(() => window.SV && SV.nav && SV.nav.vb(), null, { timeout: 20000 });
  await pag.waitForTimeout(1200);

  const c = await pag.evaluate(() => ({
    /* Subcaminhos, nao elementos: cada grupo de estilo e desenhado hoje
       num <path> so, com um M por feicao dentro do mesmo atributo d. Foi
       essa juncao que tirou o travamento de que o Wander reclamou, e
       contar elementos passou a medir o estilo do codigo, nao o mapa. */
    paths: [...document.querySelectorAll('#mapa path')]
             .reduce((n, el) => n + (el.getAttribute('d') || '').split('M').length - 1, 0),
    rotulos: [...document.querySelectorAll('#mapa text')].map(t => t.textContent),
    texto: document.querySelector('#painel').innerText,
    legenda: document.querySelectorAll('#legenda div').length
  }));
  ok(c.paths > 400, 'desenha os setores e as manchas', c.paths + ' paths');
  ['Ouro Preto (sede)', 'Cachoeira do Campo', 'Antônio Pereira', 'Miguel Burnier']
    .forEach(n => ok(c.rotulos.includes(n), `rotula ${n}`));
  // a distância é medida no código, não digitada: tem que sair com vírgula
  // decimal e bater com a geometria embarcada
  ok(/\b9,5 km\b/.test(c.texto), 'a distância até a mancha é a medida (9,5 km)',
     (c.texto.match(/[\d,]+ km/) || ['nenhuma'])[0]);
  ok(c.legenda >= 6, 'a legenda nomeia os três processos e a mancha', c.legenda);
  /* 168 setores recortados em 429 areas, 29 setores na sede. O teste
     anterior pedia "429" e "77" -- os dois numeros de AREA -- e por isso
     passou verde durante todo o tempo em que a tela chamava area de setor.
     Agora pede os quatro, com a palavra certa ao lado de cada um. */
  ok(/\b168 setores\b/.test(c.texto) && /\b429 áreas\b/.test(c.texto),
     'distingue os 168 setores das 429 áreas do município',
     (c.texto.match(/\d+ (?:setores|áreas)/g) || []).join(', '));
  ok(/\b29\b/.test(c.texto),
     'cita quantos setores caem dentro da sede');
  console.log('  erros: ' + (erros.length ? erros.join(' | ') : 'nenhum'));
  if (erros.length) falhas += erros.length;

  await navegador.close();
  console.log(`\n${feitos - falhas}/${feitos} checagens passaram`);
  process.exit(falhas ? 1 : 0);
})();
