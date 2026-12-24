/* AS TELAS QUE FALTAVAM.
 *
 * Três partes do produto existiam só como página de texto no site, o que
 * é o oposto do que a maquete faz. Viram tela:
 *
 *   28  o que as pessoas procuram sobre o lugar  (era escuta.html)
 *   29  o que falta, e quem pode responder       (era lacunas.html)
 *   30  a ficha que imprime                      (era relatorio-pago.html)
 *
 * NENHUM NÚMERO DIGITADO: tudo é lido do banco aqui embaixo, como nas
 * outras telas.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const { tela, fotografa } = require("./molde_tela.js");

const RAIZ = path.resolve(__dirname, "..");
const D = p => JSON.parse(fs.readFileSync(
  path.join(RAIZ, "site", "dados", p), "utf8"));

const esc = s => String(s == null ? "" : s)
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

/* ---------------------------------------------------- os números */
const E = D("escuta.json");
const L = D("lacunas.json");
const P = D("placar.json");

/* a pauta da escuta que o banco responde, para Mariana */
const respondidas = E.pautas.filter(p => p.prefixo !== "notícia" && p.responde);
const mariana = respondidas.filter(p => /Mariana/i.test(p.lugar));
const frase = (mariana[0] || respondidas[0]).frase;
/* O CONTRASTE, que é melhor do que a lista que eu queria mostrar.
   Nenhum lugar tem ao mesmo tempo várias buscas respondidas e várias sem
   resposta: onde a gente responde, responde quase tudo (Mariana: 5 de 6);
   onde não entrou ainda, não responde nada (Brumadinho: 0 de 11). Esse par
   diz, numa tela, o que o produto é e onde ele ainda não chegou. */
const porLugar = {};
E.pautas.filter(p => p.prefixo !== "notícia").forEach(p => {
  const v = porLugar[p.lugar] || (porLugar[p.lugar] = { com: 0, tot: 0 });
  v.tot++; if (p.responde) v.com++;
});
const LUGAR = (mariana[0] || respondidas[0]).lugar;
const aqui = porLugar[LUGAR];
const vazio = Object.entries(porLugar)
  .filter(([l, v]) => v.com === 0)
  .sort((a, b) => b[1].tot - a[1].tot)[0];
if (!aqui || !vazio)
  throw new Error("a tela 28 compara um lugar atendido com um vazio, e o "
    + "banco não tem os dois");

/* O número de barragens de Mariana, lido do banco. */
const barragens = (() => {
  for (const arq of ["relatorios.json", "relatorios-semente.json"]) {
    const d = D(arq);
    for (const r of d.relatorios || [])
      if (/^Mariana/.test(r.lugar))
        for (const a of r.afirmacoes || [])
          if (a.molde === "barragens_no_municipio")
            return { n: a.numero, fonte: (a.fonte || {}).nome,
                     data: (a.fonte || {}).data };
  }
  return {};
})();
if (!barragens.n || !barragens.fonte)
  throw new Error("a tela 28 mostra o número de barragens de Mariana, e o "
    + "banco não tem");
const dataBR = s => s && s.length >= 10
  ? s.slice(8, 10) + "/" + s.slice(5, 7) + "/" + s.slice(0, 4) : s;

/* ============================================ 28 — o que procuram */
const t28 = tela({
  lugar: "Mariana, Minas Gerais",
  titulo: "O que as pessoas procuram sobre aqui",
  sub: "E o que a gente responde, com a fonte.",
  aba: "lugar",
  css: `
.busca{margin:0 22px 13px;background:#fff;border:1px solid var(--rule);
  border-radius:13px;padding:11px 14px;display:flex;gap:9px;align-items:center}
.busca svg{width:16px;height:16px;flex:0 0 auto}
.busca span{font-size:14.5px;color:var(--ink-3)}
.busca b{color:var(--ink);font-weight:700}
.resp{margin:0 22px;background:var(--verde-fundo);border-radius:13px;
  padding:14px 16px;border-left:4px solid var(--verde)}
.resp .n{font-family:var(--display);font-size:34px;line-height:1;
  color:var(--verde-escuro);letter-spacing:-.03em}
.resp .n span{font-size:15px;font-weight:600}
.resp .t{font-size:14.5px;color:#2C4435;line-height:1.38;margin-top:7px}
.resp .f{font-size:11.5px;color:var(--ink-3);margin-top:9px;line-height:1.35}
.cal{margin:13px 22px 0;background:#fff;border:1px solid var(--rule);
  border-radius:13px;padding:12px 15px;font-size:13px;color:var(--ink-2);
  line-height:1.4}
.cal b{font-family:var(--display);color:var(--ink)}
/* Empilhados e na largura toda: em 390px, dois cartões lado a lado deixam
   o número grande sem espaço e a legenda em três linhas. */
.par{margin:15px 22px 0}
.par .um{background:#fff;border:1px solid var(--rule);border-radius:13px;
  padding:12px 15px;margin-bottom:8px;display:flex;align-items:baseline;
  gap:12px}
.par .um b{flex:0 0 auto;font-family:var(--display);font-size:25px;
  line-height:1;letter-spacing:-.03em;color:var(--verde)}
.par .um span{flex:1;font-size:12.5px;color:var(--ink-2);line-height:1.35}
.par .um span b{display:inline;font-size:inherit;color:var(--azul-escuro)}
.par .frio{background:var(--azul-fundo);border-color:#C6DCF4}
.par .frio b{color:var(--azul-escuro)}`,
  miolo: `
<div class="busca">
  <svg viewBox="0 0 24 24" fill="none" stroke="#8AA092" stroke-width="2"
    stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>
  <span>${esc(frase)}</span>
</div>
<div class="resp">
  <div class="n">${barragens.n}<span> barragens</span></div>
  <div class="t">de dano potencial alto no munic&iacute;pio. A sede fica
    <b>fora</b> da mancha de inunda&ccedil;&atilde;o simulada.</div>
  <div class="f">${esc(barragens.fonte)}<br>consultado em ${dataBR(barragens.data)}</div>
</div>
<div class="par">
  <div class="um">
    <b>${aqui.com} de ${aqui.tot}</b>
    <span>buscas sobre ${esc(LUGAR.replace(/, [A-Z]{2}$/, ""))} t&ecirc;m
      resposta nossa</span>
  </div>
  <div class="um frio">
    <b>0 de ${vazio[1].tot}</b>
    <span>em ${esc(vazio[0].replace(/, [A-Z]{2}$/, ""))}. A gente
      <b>ainda n&atilde;o chegou l&aacute;</b></span>
  </div>
</div>
<div class="cal">A gente procura <b>o que as pessoas perguntam</b> antes de
  escolher o que responder — e mostra as que ficaram sem resposta, em vez de
  escond&ecirc;-las.</div>`,
});

/* ============================================ 29 — o que falta */
const emTodos = L.tipos.filter(t => t.em_todos);
const t29 = tela({
  lugar: "Catas Altas, Minas Gerais",
  titulo: "O que a gente ainda n&atilde;o sabe",
  sub: "E quem, a&iacute;, poderia responder.",
  aba: "lugar",
  css: `
.falta{margin:0 22px 9px;background:var(--azul-fundo);border-radius:13px;
  padding:13px 15px;border-left:4px solid var(--azul)}
.falta .q{font-family:var(--display);font-size:15px;color:#174f91;
  line-height:1.3}
.falta .quem{font-size:12.5px;color:#3E6AA0;margin-top:6px}
.falta .quem b{font-weight:700}
.tot{margin:0 22px 13px;display:flex;gap:9px}
.tot div{flex:1;background:#fff;border:1px solid var(--rule);
  border-radius:13px;padding:11px 13px}
.tot b{display:block;font-family:var(--display);font-size:26px;
  line-height:1;color:var(--azul-escuro);letter-spacing:-.03em}
.tot span{font-size:11.5px;color:var(--ink-2);line-height:1.3;display:block;
  margin-top:4px}
.bot{margin:4px 22px 0;background:var(--verde);border-radius:22px;
  padding:12px;text-align:center;font-family:var(--display);font-size:14.5px;
  color:#fff}
.pe{margin:11px 22px 0;font-size:12px;color:var(--ink-3);line-height:1.4;
  text-align:center}
.pe b{font-family:var(--display);color:var(--ink-2)}`,
  miolo: `
<div class="tot">
  <div><b>${L.total_lacunas}</b><span>perguntas abertas, em ${L.total_lugares} lugares</span></div>
  <div><b>${emTodos.length}</b><span>que ningu&eacute;m no pa&iacute;s responde</span></div>
</div>
${emTodos.slice(0, 3).map(t => `
<div class="falta">
  <div class="q">${esc(t.pergunta)}</div>
  <div class="quem">quem saberia: <b>${esc(((t.como || {}).quem) || "")}</b></div>
</div>`).join("")}
<div class="bot">Eu sei responder uma destas</div>
<div class="pe">A resposta entra com <b>o nome de quem respondeu</b> e a data.
  Nada entra an&ocirc;nimo, e nada vira n&uacute;mero sem fonte.</div>`,
});

/* ============================================ 30 — a ficha impressa */
const t30 = tela({
  lugar: "Antônio Pereira, Ouro Preto",
  titulo: "Sua ficha de viagem",
  sub: "Quatro folhas. Funciona sem internet.",
  aba: "manuais",
  css: `
.folhas{display:flex;gap:7px;justify-content:center;margin:2px 22px 15px;
  height:168px;align-items:flex-end}
.folhas i{display:block;background:#fff;border:1px solid var(--rule-forte);
  border-radius:4px;box-shadow:0 3px 10px rgba(20,61,43,.13);flex:1;
  position:relative;overflow:hidden}
.folhas i:nth-child(1){height:168px} .folhas i:nth-child(2){height:158px}
.folhas i:nth-child(3){height:150px} .folhas i:nth-child(4){height:142px}
.folhas i::before{content:"";position:absolute;left:7px;right:7px;top:9px;
  height:7px;background:var(--verde);border-radius:2px;opacity:.85}
.folhas i::after{content:"";position:absolute;left:7px;right:7px;top:22px;
  bottom:9px;background:repeating-linear-gradient(#DCE9DF 0 2px,
  transparent 2px 7px)}
.lista{margin:0 22px}
.lista div{display:flex;gap:9px;align-items:flex-start;font-size:13.5px;
  color:var(--ink-2);margin-bottom:7px;line-height:1.35}
.lista svg{width:15px;height:15px;flex:0 0 auto;margin-top:2px}
.lista b{color:var(--ink);font-weight:700}
.preco{margin:13px 22px 0;background:var(--verde-escuro);border-radius:14px;
  padding:13px 16px;display:flex;align-items:center;justify-content:space-between}
.preco b{font-family:var(--display);font-size:22px;color:#fff;
  letter-spacing:-.02em}
.preco span{font-size:12px;color:#BFD6C6;display:block;margin-top:2px}
.preco i{background:var(--verde-claro);color:var(--verde-escuro);
  border-radius:20px;padding:8px 16px;font-style:normal;font-weight:700;
  font-size:13.5px;font-family:var(--display)}
/* O aviso é obrigatório (docs/42 C.4) e não vai em rodapé cinza de 8px:
   vai na tela, no tamanho em que se lê. */
.aviso{margin:11px 22px 0;background:#FCF4E0;border-radius:12px;
  padding:11px 14px;font-size:12.5px;color:#7A5410;line-height:1.4}
.aviso b{font-family:var(--display);color:#5E4008}`,
  miolo: `
<div class="folhas"><i></i><i></i><i></i><i></i></div>
<div class="lista">
  ${[["O mapa das barragens e a sua posi&ccedil;&atilde;o"],
     ["O ponto de encontro, e quanto tempo at&eacute; ele"],
     ["Os telefones que funcionam aqui"],
     ["O que a gente <b>n&atilde;o</b> sabe deste lugar"]].map(([t]) => `
  <div><svg viewBox="0 0 24 24" fill="none" stroke="#1B7A43" stroke-width="2.4"
    stroke-linecap="round" stroke-linejoin="round"><path d="M4 12l6 6L20 6"/></svg>
    <span>${t}</span></div>`).join("")}
</div>
<div class="preco"><div><b>R$&nbsp;9,90</b>
  <span>onde a gente sabe o bastante. Onde n&atilde;o sabe, n&atilde;o vende.</span>
  </div><i>Baixar</i></div>
<div class="aviso">Esta ficha <b>n&atilde;o substitui</b> a sirene, a Defesa
  Civil nem o plano de emerg&ecirc;ncia da barragem. Em emerg&ecirc;ncia,
  siga o aviso oficial.</div>`,
});

/* ------------------------------------------------------------------ */
(async () => {
  const destino = path.join(RAIZ, "site", "maquete", "telas");
  const feitas = await fotografa([
    ["28-o-que-procuram.png", t28],
    ["29-o-que-falta.png", t29],
    ["30-a-ficha-impressa.png", t30],
  ], destino);
  feitas.forEach(([f, erros]) => {
    const b = fs.statSync(path.join(destino, f)).size;
    console.log(`  ${f.padEnd(30)} ${(b/1024).toFixed(0)} KB` +
      (erros.length ? "  COM ERRO" : ""));
  });
  console.log(`\n  frase usada: "${frase}"`);
  console.log(`  ${barragens.n} barragens, ${L.total_lacunas} lacunas, ${emTodos.length} universais`);
})();
