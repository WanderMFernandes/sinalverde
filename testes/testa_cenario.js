/* O cenário de decisão de Antônio Pereira (item 8 de docs/41, parte D).
 *
 * Por que este arquivo existe. Este é o único lugar do produto onde o site
 * CONVERSA com a pessoa sobre um rompimento de barragem -- e é por isso que
 * ele é o lugar mais fácil de estragar. As regras que o plano chama de não
 * negociáveis são todas de REDAÇÃO, e redação não quebra: ela envelhece,
 * alguém "melhora" uma frase, e o produto passa a dizer outra coisa sem
 * nenhum erro no console.
 *
 * Então o que este teste guarda são as promessas, não a aparência:
 *
 *   1. não é jogo -- sem pontuação, sem "você perdeu", sem parabéns;
 *   2. "+7 m" NUNCA vira "seguro": a frase inteira aparece sempre, e a
 *      palavra "seguro" só existe na negação dela;
 *   3. nenhum número é escrito à mão: os 7 m, as cotas, a classe, a
 *      porcentagem e a contagem de pontos saem de C -- os mesmos arquivos
 *      que a ficha e o mapa leem;
 *   4. o cenário NÃO manda ninguém por rua nenhuma, e diz que não manda;
 *   5. "isolado" é palavra do plano, e o cenário não finge saber o que ela
 *      significa;
 *   6. ligar o 3D aqui liga o caminho INTEIRO (modo + caixinha + camada), e
 *      a câmera chega onde foi pedido -- os dois defeitos reais deste item;
 *   7. o painel não some quando a pessoa arrasta o mapa;
 *   8. o registro não sai da tela: nenhum pedido de rede.
 */
const { chromium } = require('playwright');
const path = require('path');
const RAIZ = 'file://' + path.resolve(__dirname, '..') + '/site/';

let falhas = 0, feitos = 0;
function ok(cond, nome, extra) {
  feitos++;
  if (cond) console.log('  ok   ' + nome);
  else { falhas++; console.log('  FALHA ' + nome + (extra ? '  -> ' + extra : '')); }
}
const txt = pg => pg.evaluate(() => document.getElementById('painel').innerText);
/* A regra que estes testes cobram não é "a palavra não existe" -- é "a
   palavra só existe sendo NEGADA". "Não há pontuação" tem de passar;
   "sua pontuação" não. Então: quebra em frases, acha as que têm a
   palavra, e devolve as que NÃO negam. Lista vazia = a regra vale.
   (Em "seguro" a palavra é procurada com \b na frente, senão "Inseguro
   para veículos e pessoas" -- citação oficial, palavra por palavra -- se
   contaria como violação da regra que ela própria sustenta.) */
function soNaNegativa(texto, palavra) {
  const NEGA = /\b(não|nao|sem|nenhum|nenhuma|ninguém|nem)\b/i;
  return texto.split(/(?<=[.!?:;])\s+|\n+/)
    .filter(f => palavra.test(f))
    .filter(f => !NEGA.test(f));
}
const clica = (pg, sel) => pg.evaluate(s => {
  const b = document.querySelector(s);
  if (!b) throw new Error('não achei ' + s);
  b.click();
}, sel);

(async () => {
  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 860 } });
  const erros = [], pedidos = [];
  pg.on('pageerror', e => erros.push(e.message));
  pg.on('console', m => m.type() === 'error' && erros.push('console: ' + m.text()));
  pg.on('request', r => { if (!/^file:/.test(r.url())) pedidos.push(r.url()); });

  await pg.goto(RAIZ + 'mapa.html', { waitUntil: 'load' });
  await pg.waitForTimeout(1200);

  /* ================================================================
     [1] O CENÁRIO ABRE, E A PRIMEIRA COISA QUE DIZ É O QUE ELE NÃO É
     ---------------------------------------------------------------- */
  console.log('\n[1] abre dizendo o que não é');
  ok(await pg.evaluate(() => !!document.querySelector('button[data-vista="cenario"]')),
     'o botão existe na barra');
  await clica(pg, 'button[data-vista="cenario"]');
  await pg.waitForTimeout(3500);
  const abertura = await txt(pg);
  ok(/Isto não é um jogo/.test(abertura),
     'a abertura diz, com todas as letras, que não é um jogo');
  ok(/Nada aqui foi validado pela Defesa Civil/.test(abertura),
     'e repete o aviso de validação antes de começar');
  ok(/ligue 199/.test(abertura), 'e o 199');

  /* ================================================================
     [2] AS TRÊS DECISÕES, E CADA NÚMERO CONFERIDO CONTRA O DADO
     ----------------------------------------------------------------
     Nenhum número é escrito à mão. O teste lê C -- o mesmo registro que a
     ficha e o mapa usam -- e exige que o texto na tela seja aquele. */
  console.log('\n[2] a decisão 1 e os números que ela afirma');
  await clica(pg, '[data-cen="comeca"]');
  await pg.waitForTimeout(500);
  const p1 = await txt(pg);
  ok(/Onde fica a sua casa/.test(p1), 'a decisão 1 pergunta onde a casa fica');
  ok(/decisão 1 de 3/.test(p1), 'e se anuncia como 1 de 3');
  await clica(pg, '[data-cen-op="0"]');          // Vila Samarco
  await pg.waitForTimeout(6000);
  const r1 = await txt(pg);
  const dado = await pg.evaluate(() => {
    const f = SV.dados.fichas.municipios['Ouro Preto']
      .find(x => x.nome === 'Antônio Pereira');
    const m = f.margem.por_ponto.find(x => x.ponto === 'Vila Samarco');
    const pe = SV.dados.pontos_encontro.f
      .map(ft => ft.d).filter(d => d && d.publico && d.chave === 'doutor' &&
                                   d.municipio === 'Ouro Preto');
    return {
      cota: m.cota_ponto, cotaMancha: m.cota_mancha, margem: m.margem_m,
      metros: Math.round(m.km_ate_mancha * 1000), classe: m.classe,
      efeito: m.classe_texto.efeito_oficial,
      pctH6: SV.dados.risco_hidro.area_por_classe.doutor.H6.pct_area,
      publicos: pe.length,
      isolados: pe.filter(d => d.isolado === 'Sim').length,
      fichaPublicos: f.pontos_encontro.filter(x => x.publico).length,
      rotas: SV.dados.rotas.f.length
    };
  });
  ok(r1.indexOf(dado.cota + ' m') >= 0 && r1.indexOf(dado.cotaMancha + ' m') >= 0,
     `as duas cotas na tela são as do dado (${dado.cota} e ${dado.cotaMancha})`);
  ok(r1.indexOf(dado.metros + ' m') >= 0,
     `a distância até a mancha é a do dado (${dado.metros} m)`);
  ok(new RegExp('\\b' + dado.margem + ' m\\b').test(r1),
     `a margem na tela é a do dado (${dado.margem} m)`);
  ok(r1.indexOf(dado.classe) >= 0, `a classe é a do dado (${dado.classe})`);
  ok(r1.indexOf(dado.efeito) >= 0,
     'o efeito oficial está citado palavra por palavra');
  ok(r1.indexOf(String(dado.pctH6).replace('.', ',') + '%') >= 0,
     `a porcentagem de H6 é a do dado (${dado.pctH6}%)`);

  /* ================================================================
     [3] "+7 m" NUNCA VIRA "SEGURO"
     ----------------------------------------------------------------
     A regra de redação de docs/41 que o plano chama de não negociável. A
     frase longa tem de aparecer INTEIRA, e a palavra "seguro" só pode
     existir dentro da negação dela. */
  console.log('\n[3] a regra de redação que não é negociável');
  const FRASE = 'acima do terreno no ponto mais próximo que a simulação oficial alcançou';
  ok(r1.indexOf(FRASE) >= 0, 'a frase do método aparece inteira, colada no número');
  ok(/não quer dizer “seguro”/.test(r1),
     'e a tela diz, explicitamente, que isto não quer dizer seguro');
  ok(/não declara teto de profundidade/.test(r1),
     'com o motivo: H6 não declara teto de profundidade');
  const soltas = soNaNegativa(r1, /\bseguros?\b/i);
  ok(soltas.length === 0,
     'a palavra "seguro" só aparece sendo negada, em lugar nenhum da tela',
     JSON.stringify(soltas.slice(0, 2)));

  /* ================================================================
     [4] O 3D LIGOU PELO CAMINHO INTEIRO, E A CÂMERA CHEGOU
     ----------------------------------------------------------------
     Os dois defeitos reais deste item, os dois silenciosos:
     1. R3D.liga() direto acendia o selo e a rosa e deixava a caixinha
        DESMARCADA e a camada `terreno` apagada -- a tela dizia "3D
        desligado" e estava inclinada;
     2. ligar o 3D reenquadra, e reenquadrar CANCELA o voo em curso: a
        câmera parava a 5,4 km em vez dos 2,2 km pedidos. */
  console.log('\n[4] o 3D ligou inteiro e a câmera chegou onde foi pedido');
  const est = await pg.evaluate(() => ({
    modo: SV.nav.tresD().ligado,
    caixinha: !![...document.querySelectorAll('#camadas label')]
      .find(l => /Inclinar o mapa/.test(l.textContent) && l.querySelector('input').checked),
    terreno: !!document.querySelector('g[data-camada="terreno"] path'),
    km: SV.nav.km()
  }));
  ok(est.modo === true, 'o modo 3D está ligado');
  ok(est.caixinha === true, 'e a caixinha do interruptor está marcada junto');
  ok(est.terreno === true, 'e a camada de terreno está desenhada');
  ok(Math.abs(est.km - 2.22) < 0.25,
     `e a câmera chegou nos ~2,2 km pedidos (${est.km.toFixed(2)} km)`);
  const camadas = await pg.evaluate(() => SV.nav.camadas());
  ok(camadas.some(c => /mancha/.test(c)),
     'a mancha está acesa: falar de "7 m acima" com ela apagada seria falar do nada',
     camadas.join(','));

  /* ================================================================
     [5] ARRASTAR O MAPA NÃO APAGA A PERGUNTA
     ---------------------------------------------------------------- */
  console.log('\n[5] o painel é do cenário enquanto ele durar');
  await pg.mouse.move(500, 500); await pg.mouse.down();
  for (let i = 0; i < 25; i++) await pg.mouse.move(500 + i * 6, 500 + i * 3);
  await pg.mouse.up();
  await pg.waitForTimeout(1200);
  ok((await txt(pg)).indexOf(FRASE) >= 0,
     'depois de arrastar o mapa, a resposta continua no painel');
  await pg.evaluate(() => SV.nav.vaiCaixa(-43.49, -20.31, -43.46, -20.28, 1));
  await pg.waitForTimeout(1200);
  ok((await txt(pg)).indexOf(FRASE) >= 0, 'e depois de mover a câmera também');

  /* ================================================================
     [6] A DECISÃO 2: A CONTAGEM BATE COM A FICHA
     ---------------------------------------------------------------- */
  console.log('\n[6] a decisão 2 e a coluna "Isolado" do plano');
  await clica(pg, '[data-cen="proximo"]');
  await pg.waitForTimeout(1200);
  const p2 = await txt(pg);
  ok(/A sirene tocou/.test(p2), 'a decisão 2 começa na sirene');
  const ops = await pg.evaluate(() =>
    [...document.querySelectorAll('#painel [data-cen-op]')].length);
  ok(ops === 4, 'oferece os quatro pontos públicos mais próximos', String(ops));
  await clica(pg, '[data-cen-op="1"]');
  await pg.waitForTimeout(2500);
  const r2 = await txt(pg);
  ok(dado.publicos === dado.fichaPublicos,
     `a contagem do cenário é a mesma da ficha (${dado.publicos})`);
  ok(r2.indexOf(dado.publicos + ' pontos de encontro públicos') >= 0,
     `a tela diz ${dado.publicos} pontos públicos`);
  ok(r2.indexOf('em ' + dado.isolados + ' deles') >= 0,
     `e ${dado.isolados} marcados como isolados`, r2.slice(0, 200));
  ok(/não define/.test(r2) && /não vamos inventar/.test(r2),
     'e diz que o documento não define o termo, em vez de inventar um sentido');

  /* ================================================================
     [7] A DECISÃO 3: O CENÁRIO NÃO MANDA NINGUÉM POR LUGAR NENHUM
     ---------------------------------------------------------------- */
  console.log('\n[7] a decisão 3 não manda ninguém por rua nenhuma');
  await clica(pg, '[data-cen="proximo"]');
  await pg.waitForTimeout(2000);
  await clica(pg, '[data-cen-op="1"]');
  await pg.waitForTimeout(800);
  const r3 = await txt(pg);
  ok(/este site não diz por onde ir/i.test(r3),
     'diz, com todas as letras, que não diz por onde ir');
  ok(r3.indexOf('Nenhuma das ' + dado.rotas) >= 0,
     `e cita o número de rotas do dado (${dado.rotas})`);
  ok(/Nenhuma das \d+ foi validada por Defesa Civil/.test(r3),
     'e que nenhuma delas foi validada');
  ok(!/vá por|siga pela|pegue a|tome a/i.test(r3),
     'e não há nenhuma instrução de caminho na tela', r3.slice(0, 200));

  /* ================================================================
     [8] O REGISTRO: SEM NOTA, E SEM SAIR DA TELA
     ---------------------------------------------------------------- */
  console.log('\n[8] o registro é registro, não placar');
  await clica(pg, '[data-cen="proximo"]');
  await pg.waitForTimeout(800);
  const reg = await txt(pg);
  ok(/Não há nota/.test(reg), 'o registro diz que não há nota');
  ok(/Na Vila Samarco/.test(reg) && /Iria a pé/.test(reg),
     'e traz as respostas que a pessoa deu', reg.slice(0, 300));
  ok(/não foi enviado para lugar nenhum/.test(reg),
     'e diz que não foi enviado para lugar nenhum');
  ok(pedidos.length === 0,
     'e de fato nenhum pedido saiu da página em todo o percurso',
     pedidos.slice(0, 3).join(' '));
  const PROIBIDAS = /pontuação|placar|parabéns|você (ganhou|perdeu|venceu|morreu)|acertou|errou|próximo nível|vidas|pontos ganhos/i;
  const tudo = [abertura, p1, r1, p2, r2, r3, reg].join('\n');
  const jogo = soNaNegativa(tudo, PROIBIDAS);
  ok(jogo.length === 0,
     'em nenhuma das sete telas há palavra de jogo fora da negação',
     JSON.stringify(jogo.slice(0, 2)));
  ok(/Mariana e Brumadinho/.test(reg),
     'e o fecho diz por que rompimento de barragem não vira jogo');

  /* ================================================================
     [9] SAIR DEVOLVE O MAPA
     ---------------------------------------------------------------- */
  console.log('\n[9] sair devolve o painel ao mapa');
  await clica(pg, '[data-cen="sai"]');
  await pg.waitForTimeout(1500);
  const depois = await txt(pg);
  ok(depois.indexOf(FRASE) < 0 && depois.length > 40,
     'o painel voltou a ser do lugar, não do cenário', depois.slice(0, 120));

  /* ================================================================
     [10] O NÚMERO É LIDO, NÃO ESCRITO
     ----------------------------------------------------------------
     A seção [2] confere que a tela diz 7 m e que o dado diz 7 m -- e uma
     mutação mostrou que isso não prova nada: trocar `m.margem_m` por um
     "7 m" literal passava nos dois. O único teste que separa "lê o dado"
     de "concorda com o dado por coincidência" é MEXER NO DADO e exigir
     que a tela mude junto. */
  console.log('\n[10] mexer no dado muda a tela (senão o número está escrito à mão)');
  const antes = await pg.evaluate(() => {
    const f = SV.dados.fichas.municipios['Ouro Preto']
      .find(x => x.nome === 'Antônio Pereira');
    const m = f.margem.por_ponto.find(x => x.ponto === 'Vila Samarco');
    const g = { margem: m.margem_m, cota: m.cota_ponto, km: m.km_ate_mancha };
    m.margem_m = 42; m.cota_ponto = 1234; m.km_ate_mancha = 0.987;
    return g;
  });
  await clica(pg, 'button[data-vista="cenario"]');
  await pg.waitForTimeout(1500);
  await clica(pg, '[data-cen="comeca"]');
  await pg.waitForTimeout(400);
  await clica(pg, '[data-cen-op="0"]');
  await pg.waitForTimeout(2500);
  const falso = await txt(pg);
  ok(/\b42 m\b/.test(falso) && !/\b7 m\b/.test(falso),
     'a margem na tela seguiu o dado trocado (42 m, e o 7 sumiu)',
     falso.slice(0, 200));
  ok(/1234 m/.test(falso), 'a cota também');
  ok(/987 m/.test(falso), 'e a distância até a mancha também');
  await pg.evaluate(g => {
    const f = SV.dados.fichas.municipios['Ouro Preto']
      .find(x => x.nome === 'Antônio Pereira');
    const m = f.margem.por_ponto.find(x => x.ponto === 'Vila Samarco');
    m.margem_m = g.margem; m.cota_ponto = g.cota; m.km_ate_mancha = g.km;
  }, antes);

  ok(erros.length === 0, 'nenhum erro de página em todo o percurso',
     erros.slice(0, 3).join(' | '));
  await nav.close();
  console.log(`\n${feitos - falhas}/${feitos} verificações passaram`);
  process.exit(falhas ? 1 : 0);
})();
