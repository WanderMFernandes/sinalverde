/* A AULA · esquistossomose.
 *
 * O que este teste protege, e por quê:
 *
 *  1. NENHUM NÚMERO DIGITADO NO HTML. É a regra que a tela 3 da maquete
 *     quebrou e que custou cinco frases falsas na vitrine (docs/44 §4.7).
 *     Numa aula vale em dobro: um número errado aqui vira coisa que a
 *     criança repete em casa.
 *
 *  2. NENHUM PASSO SEM CITAÇÃO (docs/44). Cada passo e cada elo mostra na
 *     tela um trecho literal da diretriz do Ministério da Saúde, com a
 *     seção de onde saiu. Uma citação sem endereço não é verificável.
 *
 *  3. AUSÊNCIA NÃO É NEGAÇÃO. A aula nunca diz que o lugar não tem a
 *     doença. Zero notificações num ano é zero NOTIFICAÇÕES -- e em área
 *     endêmica notificar ao SINAN nem é obrigatório. É o mesmo defeito que
 *     derrubou três frases da ficha paga.
 *
 *  4. A CORRENTE QUEBRA PARA A FRENTE. Quebrar o elo N tem de apagar N e
 *     todos os seguintes. Se apagasse só o N, a aula ensinaria errado: a
 *     lição é que a ordem importa e que o elo mais barato de quebrar (o
 *     esgoto, que é o 2) derruba a corrente inteira.
 *
 *  5. O RODAPÉ DE SAÚDE EM TODA TELA (docs/44).
 *
 *  6. QUE ABRA DE PENDRIVE. O teste usa file://, sem servidor: é assim que
 *     a aula vai ser aberta numa escola sem internet.
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const RAIZ = path.join(__dirname, '..');
const ARQ = path.join(RAIZ, 'site', 'aula', 'esquistossomose.html');
const BANCO = path.join(RAIZ, 'site', 'dados', 'aula-esquistossomose.json');
let passou = 0, falhou = 0;
const ok = (c, oque, det) => {
  if (c) { passou++; console.log('  ok   ' + oque); }
  else { falhou++; console.log('  FALHOU ' + oque + (det ? '  -> ' + det : '')); }
};

(async () => {
  const html = fs.readFileSync(ARQ, 'utf8');
  const A = JSON.parse(fs.readFileSync(BANCO, 'utf8'));

  console.log('\n[1] o banco: cada passo e cada elo com citação e seção');
  const semCita = [];
  A.passos.forEach(p => { if (!p.cita || !p.secao) semCita.push('passo: ' + p.titulo); });
  A.elos.forEach(e => {
    if (!e.cita || !e.secao) semCita.push('elo: ' + e.titulo);
    if (!e.quebra_cita || !e.quebra_secao) semCita.push('quebra do elo: ' + e.titulo);
  });
  ok(semCita.length === 0, 'nada sem fonte citada', semCita.join(' | '));
  ok(!!(A.lacuna.cita && A.lacuna.secao && A.lacuna.cita2 && A.lacuna.secao2),
     'a lacuna também é citada');

  // E O ENDEREÇO TEM DE SER UM DOS CONFERIDOS NO PDF.
  // Três seções estavam erradas na primeira versão -- escritas pelo assunto
  // do trecho, não lidas no sumário. Os números existiam e apontavam para
  // outro conteúdo, que é pior do que não citar: quem for conferir acha a
  // seção, não acha a frase, e conclui que a citação foi inventada.
  const conferidas = new Set(A.secoes_conferidas || []);
  const usadas = new Set();
  A.passos.forEach(p => usadas.add(p.secao));
  A.elos.forEach(e => { usadas.add(e.secao); usadas.add(e.quebra_secao); });
  [A.lacuna.secao, A.lacuna.secao2, A.relogio.secao, A.sozinho.secao]
    .forEach(s => usadas.add(s));
  const naoConferidas = [...usadas].filter(s => !conferidas.has(s));
  ok(conferidas.size > 0 && naoConferidas.length === 0,
     'toda seção citada foi conferida no PDF', naoConferidas.join(' | '));

  console.log('\n[2] nenhum número solto no corpo do HTML');
  const corpo = html.replace(/<!--[\s\S]*?-->/g, '')
                    .replace(/<style>[\s\S]*?<\/style>/g, '')
                    .replace(/<script[\s\S]*?<\/script>/gi, '');
  const soltos = corpo.match(/\d+[\d.,]*\s*(casos?|notificad\w+|munic[íi]pios?|anos?|horas?)\b/gi) || [];
  ok(soltos.length === 0, 'nenhuma contagem escrita à mão', soltos.join(' | '));

  console.log('\n[3] a aula nunca nega a doença');
  // "não há casos", "está livre", "não tem a doença" -- qualquer forma de
  // ler silêncio no cadastro como ausência de fato.
  const nega = [...html.matchAll(/[^.\n]{0,70}(não (há|tem|existe|ocorre)|livre de|erradicad\w+|sem risco)[^.\n]{0,50}/gi)]
    .map(m => m[0].trim())
    .filter(t => /doença|caso|esquisto|caramujo|risco/i.test(t))
    // a aula PODE dizer que sem um elo não há transmissão: isso é a norma,
    // não uma afirmação sobre o lugar.
    .filter(t => !/transmiss|elo|sozinho/i.test(t));
  ok(nega.length === 0, 'nenhuma frase lê silêncio como ausência', nega.join(' | '));

  const nav = await chromium.launch();
  const pg = await nav.newPage({ viewport: { width: 1280, height: 860 } });
  const erros = [];
  pg.on('console', m => m.type() === 'error' && erros.push(m.text()));
  pg.on('pageerror', e => erros.push('uncaught: ' + e.message));
  // POR file://, DE PROPÓSITO: a aula roda de pendrive numa escola sem rede.
  await pg.goto('file://' + ARQ, { waitUntil: 'load' });
  await pg.waitForTimeout(400);

  console.log('\n[4] nove telas, nenhuma transbordando o projetor');
  const n = await pg.locator('.tela').count();
  ok(n === 9, 'nove telas', String(n));
  for (let i = 1; i <= n; i++) {
    await pg.evaluate(k => document.querySelector(`#pontos i[data-p="${k}"]`).click(), i - 1);
    await pg.waitForTimeout(140);
    const m = await pg.locator('.tela.on').evaluate(e => ({
      alt: Math.round(e.scrollHeight), caixa: Math.round(e.clientHeight),
      rodape: !!e.querySelector('.rodape'),
      titulos: [...e.querySelectorAll('h1,h2,h3,.gr,.palavrao,.boato,.n')]
                 .filter(x => !x.textContent.trim()).length,
      citaSemDe: [...e.querySelectorAll('.cita')]
                   .filter(c => !c.querySelector('.de')).length }));
    ok(m.alt <= m.caixa + 2, `tela ${i}: cabe na tela`, `${m.alt} > ${m.caixa}`);
    ok(m.rodape, `tela ${i}: tem rodapé`);
    ok(m.titulos === 0, `tela ${i}: nenhum título vazio`, String(m.titulos));
    ok(m.citaSemDe === 0, `tela ${i}: nenhuma citação sem fonte`, String(m.citaSemDe));
  }

  console.log('\n[5] o rodapé de saúde, com o 192, em toda tela');
  const rods = await pg.locator('.rodape').allTextContents();
  ok(rods.length === 9 && rods.every(t => /não substitui/.test(t) && /192/.test(t)),
     'as nove trazem "não substitui atendimento médico — ligue 192"');

  console.log('\n[6] a corrente quebra para a frente, não só no elo tocado');
  await pg.evaluate(() => document.querySelector('#pontos i[data-p="3"]').click());
  await pg.waitForTimeout(160);
  for (const alvo of [0, 1, 4]) {
    await pg.locator(`.tela.on .elo[data-elo="${alvo}"]`).click();
    await pg.waitForTimeout(200);
    const mortos = await pg.locator('.tela.on .elo').evaluateAll(
      els => els.map(e => e.classList.contains('morto')));
    const certo = mortos.every((m, i) => m === (i >= alvo));
    ok(certo, `elo ${alvo + 1} quebrado: ele e os seguintes apagam`,
       mortos.map(m => m ? 'x' : '-').join(''));
    const v = await pg.locator('.tela.on #ver').textContent();
    ok(v.includes(A.elos[alvo].quebra), `elo ${alvo + 1}: mostra como se quebra`);
  }

  console.log('\n[7] o gráfico tem uma barra por ano do banco, e os valores batem');
  await pg.evaluate(() => document.querySelector('#pontos i[data-p="5"]').click());
  await pg.waitForTimeout(160);
  const anos = Object.keys(A.lugares[0].anos).sort();
  const cols = await pg.locator('.tela.on .bcol').evaluateAll(
    els => els.map(e => [e.querySelector('.a').textContent.trim(),
                         e.querySelector('.v').textContent.trim()]));
  ok(cols.length === anos.length, 'uma barra por ano', `${cols.length} vs ${anos.length}`);
  const erradas = cols.filter(([a, v]) => {
    const esperado = A.lugares[0].anos[a];
    return String(esperado ? esperado : '') !== v; });
  ok(erradas.length === 0, 'todo valor desenhado vem do banco',
     erradas.map(e => e.join('=')).join(' '));

  console.log('\n[8] sem erro de console');
  ok(erros.length === 0, 'nenhum erro', erros.join(' | '));

  await nav.close();
  console.log(`\n${passou}/${passou + falhou} checagens passaram`);
  process.exit(falhou ? 1 : 0);
})();
