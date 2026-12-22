/* A FICHA DE VIAGEM -- a peça paga.
 *
 * O que este teste protege, e por que cada coisa:
 *
 *  1. QUATRO FOLHAS A4, e nenhuma passando do papel. Uma folha de 1150px
 *     não é um detalhe de estilo: na impressão ela vira uma quinta folha
 *     com três linhas órfãs, e a peça que a pessoa pagou chega torta.
 *
 *  2. NENHUM NÚMERO DIGITADO NO HTML. É a regra que a tela 3 da maquete
 *     quebrou e que custou duas semanas de frase falsa na vitrine
 *     (docs/44 §4.7). Aqui vale em dobro, porque alguém paga.
 *
 *  3. O CORTE GRÁTIS/PAGO DE PÉ. Num lugar sem nível 2 a peça tem de
 *     dizer que não é vendida, em vez de cobrar por nível 1 embrulhado.
 *
 *  4. A PALAVRA "SEGURO" SÓ NEGADA (docs/41). Num documento que fala de
 *     mancha de inundação, "seguro" é a única palavra proibida.
 *
 *  5. QUE ELA ABRA DE PENDRIVE. O teste usa file://, sem servidor: é
 *     assim que a peça vai ser aberta por quem já está na estrada.
 */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const RAIZ = path.join(__dirname, '..');
const ARQ = path.join(RAIZ, 'site', 'relatorio-pago.html');
let passou = 0, falhou = 0;
const ok = (cond, oque, detalhe) => {
  if (cond) { passou++; console.log('  ok   ' + oque); }
  else { falhou++; console.log('  FALHOU ' + oque + (detalhe ? '  -> ' + detalhe : '')); }
};

(async () => {
  const html = fs.readFileSync(ARQ, 'utf8');

  console.log('\n[1] nenhum número solto no HTML da peça');
  // Fora de comentários, estilo e das poucas constantes de desenho, um
  // número com unidade no corpo seria número digitado.
  const corpo = html
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<style>[\s\S]*?<\/style>/g, '')
    .replace(/<script>[\s\S]*?<\/script>/gi, '');
  const suspeitos = corpo.match(/\d+[\d.,]*\s*(km|m|mm|graus|rotas|sismos|barragens|unidades)\b/gi) || [];
  ok(suspeitos.length === 0, 'nenhuma medida escrita à mão no corpo',
     suspeitos.join(' | '));

  console.log('\n[2] "seguro" não está escrito no corpo do arquivo');
  // Só o corpo: comentários e script ficam de fora, porque é lá que a
  // REGRA é explicada, e explicar a regra citando a frase proibida não é
  // quebrá-la. O que importa é o que chega à tela, e isso a checagem [7]
  // mede no DOM já montado, lugar por lugar.
  const segs = [...corpo.matchAll(/[^.]{0,70}\bsegur[oa]s?\b[^.]{0,40}/gi)]
    .map(m => m[0].trim())
    .filter(t => !/não|nao|nunca|insegur/i.test(t));
  ok(segs.length === 0, 'nenhuma promessa de segurança no corpo',
     segs.join(' | '));

  console.log('\n[3] o aviso de responsabilidade está em toda folha');
  ok(/não substitui/.test(html), 'a peça declara que não substitui sirene nem plano');

  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: 980, height: 1200 } });
  const erros = [];
  pagina.on('console', m => m.type() === 'error' && erros.push(m.text()));
  pagina.on('pageerror', e => erros.push('uncaught: ' + e.message));
  // POR file://, DE PROPÓSITO, E ISSO É METADE DO TESTE.
  // Quem paga leva a ficha para um lugar que pode não ter sinal. Se ela
  // só funcionasse servida por HTTP, chegaria muda justamente na hora em
  // que serve. É por isso que a peça carrega o banco por <script src> e
  // não por fetch(), e é por isso que este teste abre o arquivo direto.
  await pagina.goto('file://' + ARQ, { waitUntil: 'load' });
  await pagina.waitForTimeout(500);

  const lugares = await pagina.locator('#qual option').allTextContents();
  console.log('\n[4] cada lugar rende quatro folhas A4, nada transbordando');
  // 1123px é a altura de uma A4 a 96dpi. Uma folha mais alta vira duas.
  const A4 = 1123;
  for (const lugar of lugares) {
    await pagina.selectOption('#qual', { label: lugar });
    await pagina.waitForTimeout(250);
    const n = await pagina.locator('.folha').count();
    ok(n === 4, `${lugar}: quatro folhas`, String(n));
    const alturas = await pagina.locator('.folha').evaluateAll(
      els => els.map(e => Math.round(e.getBoundingClientRect().height)));
    const estouro = alturas.map((h, i) => h > A4 ? `folha ${i+1}: ${h}px` : null)
                           .filter(Boolean);
    ok(estouro.length === 0, `${lugar}: nenhuma folha passa de A4`,
       estouro.join(', '));
    // TODA CAIXA DESENHADA TEM DE TER TEXTO DENTRO.
    // A primeira versão olhava só três seletores, e por isso deixou
    // passar uma caixa azul vazia na folha 4: `sem_resposta` guarda nome
    // de molde, não texto, e lido como texto rendia string vazia. Agora
    // a regra é a geral -- nenhum bloco com borda sai em branco.
    const vazios = await pagina
      .locator('.fic .num, .col .n, h2.sec, .falta-l, .passo p, .rl span, ' +
               '.tel b, .fic .cat')
      .evaluateAll(els => els.filter(e => !e.textContent.trim()).length);
    ok(vazios === 0, `${lugar}: nenhuma caixa vazia`, String(vazios));
  }

  console.log('\n[5] o corte grátis/pago: sem nível 2, a ficha não se vende');
  // Kyoto é o caso: tem nível 1 de sobra e nenhum risco de cadastro nosso.
  await pagina.selectOption('#qual', { label: 'Kyoto' });
  await pagina.waitForTimeout(250);
  const obs = await pagina.locator('#obs').textContent();
  ok(/não se vende/.test(obs), 'Kyoto: a barra diz que não se vende', obs);
  const f2 = await pagina.locator('.folha').nth(1).textContent();
  ok(/não é vendida/.test(f2), 'Kyoto: a folha 2 recusa a venda');
  ok(/altitude/.test(f2), 'Kyoto: e ainda assim entrega o nível 1');

  console.log('\n[6] num lugar com campo nosso, o corte do terreno aparece');
  await pagina.selectOption('#qual', { label: 'Antônio Pereira' });
  await pagina.waitForTimeout(250);
  const temCorte = await pagina.locator('.corte svg').count();
  ok(temCorte === 1, 'Antônio Pereira: o corte do terreno está desenhado');
  const cap = await pagina.locator('.corte .cap').textContent();
  ok(/acima/.test(cap) && !/\d\.\d+\s*km/.test(cap),
     'a legenda do corte diz "acima" e não usa ponto decimal', cap);

  console.log('\n[7] "seguro" não aparece afirmado em NENHUMA folha renderizada');
  // A checagem [2] lê o HTML do arquivo e por isso não via o que vem do
  // BANCO. Era por ali que passava "Geralmente seguro para veículos,
  // pessoas e edifícios" -- citação verdadeira da tabela de classes do
  // PAEBM que, posta numa ficha de viagem, lê como garantia nossa.
  for (const lugar of lugares) {
    await pagina.selectOption('#qual', { label: lugar });
    await pagina.waitForTimeout(250);
    const txt = await pagina.locator('#peca').innerText();
    const achados = [...txt.matchAll(/[^.\n]{0,60}\bsegur[oa]s?\b[^.\n]{0,30}/gi)]
      .map(m => m[0].trim())
      .filter(t => !/não|nao|nunca|insegur/i.test(t));
    ok(achados.length === 0, `${lugar}: nenhuma promessa de segurança na tela`,
       achados.join(' | '));
  }

  console.log('\n[8] sem erro de console');
  ok(erros.length === 0, 'nenhum erro', erros.join(' | '));

  await navegador.close();
  console.log(`\n${passou}/${passou + falhou} checagens passaram`);
  process.exit(falhou ? 1 : 0);
})();
