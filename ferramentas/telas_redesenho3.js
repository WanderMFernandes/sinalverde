/* TERCEIRO LOTE: Ouro Preto e a trilha do Itacolomi.
 *
 * Onze telas, nenhum número digitado. Tudo de telas.js, que por sua vez
 * saiu do Open-Meteo, do IEF, do CNES e da nossa própria medição sobre a
 * grade de elevação -- cada cartão diz de onde veio.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const M = require("./molde_novo.js");
const B = require("./bichos.js");
const G = require("./mapa_novo.js");

const RAIZ = path.resolve(__dirname, "..");
const DEST = path.join(RAIZ, "site", "maquete", "telas-novas");
global.window = {};
require(path.join(RAIZ, "site", "maquete", "dados", "telas.js"));
const T = global.window.TELAS;
const V = T.viagem;   // a viagem que o app responde
const C = M.C;
const virg = n => String(n).replace(".", ",");

/* ------------------------------------------------- 14. quando ir */
/* O mês não é detalhe de conforto: em dezembro chove dez vezes mais que
   em julho, e chuva forte em cidade de ladeira de pedra é o risco que
   mais atinge quem visita. O gráfico deixa a pessoa escolher sabendo. */
function telaDatas() {
  const ms = T.datas.meses;
  const maxChuva = Math.max(...ms.map(m => m.chuva));
  const esc = ms.find(m => m.escolhido) || ms[6];
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "Quando voc&ecirc; vai?",
    sub: "O m&ecirc;s muda tudo aqui",
    aba: "lugar",
    css: `
      .g{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:15px 14px 11px;margin-bottom:12px;position:relative}
      .bs{display:flex;align-items:flex-end;gap:3px;height:112px}
      .bs div{flex:1;height:100%;display:flex;flex-direction:column;
        justify-content:flex-end;align-items:center;gap:3px}
      .bs i{width:100%;min-height:3px;border-radius:4px 4px 0 0;
        display:block;background:${C.azul}}
      .bs .on i{background:${C.marca}}
      .bs b{font-size:9px;font-weight:900;color:${C.tinta3};
        text-transform:uppercase}
      .bs .on b{color:${C.marcaEsc}}
      .bs .on i{box-shadow:0 0 0 2.5px ${C.marca}}
      .seta{position:relative;transform:translateX(-50%);display:inline-block;
        background:${C.marca};color:${C.sobreMarca};font-size:10.5px;font-weight:900;
        border-radius:9px;padding:3px 8px;margin-top:5px;white-space:nowrap}
      .dois{display:flex;gap:9px;margin-top:12px}
      .dois div{flex:1;border-radius:15px;padding:10px;text-align:center}
      .dois b{display:block;font-size:20px;font-weight:900;line-height:1}
      .dois span{display:block;font-size:10px;font-weight:800;margin-top:4px}
      .sec{background:${C.marcaFundo}} .sec b{color:#78350F} .sec span{color:#92400E}
      .mol{background:${C.azulFundo}} .mol b{color:#075985} .mol span{color:#0C6E9B}`,
    miolo: `
      <div class="g">
        <div class="bs">${ms.map(m => `
          <div class="${m === esc ? "on" : ""}">
            <i style="height:${Math.round((m.chuva / maxChuva) * 100)}%"></i>
            <b>${m.mes[0]}</b></div>`).join("")}</div>
        <div class="seta" style="left:${(ms.indexOf(esc) + .5) / ms.length * 100}%">
          voc&ecirc; vai aqui</div>
        <div class="dois">
          <div class="sec"><b>${esc.chuva} mm</b>
            <span>EM ${esc.longo.toUpperCase()}</span></div>
          <div class="mol"><b>${Math.max(...ms.map(m => m.chuva))} mm</b>
            <span>NO PIOR M&Ecirc;S</span></div>
        </div>
      </div>` +
      M.fala(`Voc&ecirc; escolheu o m&ecirc;s <u>mais seco do ano</u>. ` +
        `Chuva n&atilde;o vai ser o seu problema.`, "aponta") + `
      <div class="ct amarelo"><div class="ic">${B.icone("casaco")}</div>
      <div class="tx">
        <div class="tt">Mas vai fazer frio</div>
        <div class="ds">${esc.noites} das ${esc.dias} noites abaixo de 15&nbsp;&deg;C.</div>
        <div class="fo">Open-Meteo &middot; normal de 2015&ndash;2024</div>
      </div></div>`,
  });
}

/* ------------------------------------------------------ 15. a mala */
function telaMala() {
  const m = T.mala;
  const leva = m.itens.filter(i => i.leva);
  const deixa = m.itens.filter(i => !i.leva);
  const ICO = { clima: "casaco", ladeiras: "bota", trilha: "bota",
                socorro: "cruz" };
  const linha = (i, pos) => `
    <div class="it ${pos ? "sim" : "nao"}">
      <div class="ic">${B.icone(ICO[i.de_onde] || "lupa")}</div>
      <div class="tx"><div class="o">${i.o_que}</div>
        <div class="p">${i.porque}</div></div>
      <div class="n">${i.numero}</div>
    </div>`;
  return M.tela({
    viagem: { destino: V.destino + ", " + V.uf, quando: V.periodo_curto },
    lugar: "Ouro Preto",
    titulo: "O que cabe na mala",
    sub: `Para ${m.para} em ${m.mes}`,
    aba: "lugar",
    css: `
      .it{display:flex;gap:11px;align-items:center;border-radius:19px;
        padding:11px 13px;margin-bottom:9px}
      .it.sim{background:${C.marcaFundo}}
      .it.nao{background:#F1F5F2}
      .it .ic{flex:0 0 auto;width:38px;height:38px;border-radius:12px;
        display:grid;place-items:center}
      .it.sim .ic{background:${C.marca}}
      .it.nao .ic{background:${C.tinta3}}
      .it .tx{flex:1;min-width:0}
      .it .o{font-size:14.5px;font-weight:900;line-height:1.18}
      .it.sim .o{color:#78350F} .it.nao .o{color:${C.tinta2}}
      .it .p{font-size:11.5px;font-weight:700;line-height:1.25;
        color:${C.tinta2};margin-top:2px}
      .it .n{flex:0 0 auto;font-size:11px;font-weight:900;text-align:right;
        max-width:78px;line-height:1.15}
      .it.sim .n{color:${C.marcaEsc}} .it.nao .n{color:${C.tinta3}}
      .et{font-size:11px;font-weight:900;letter-spacing:.13em;
        color:${C.tinta3};margin:3px 0 7px}`,
    miolo: `
      <div class="et">LEVA</div>
      ${leva.slice(0, 3).map(i => linha(i, true)).join("")}
      <div class="et">DEIXA EM CASA</div>
      ${deixa.slice(0, 2).map(i => linha(i, false)).join("")}`,
  });
}

/* ------------------------------------------- 16. o frio, mês a mês */
function telaFrio() {
  const f = T.frio;
  const ms = f.meses;
  const max = Math.max(...ms.map(m => m.noites_frias));
  return M.tela({
    viagem: { destino: V.destino + ", " + V.uf, quando: V.periodo_curto },
    lugar: "Ouro Preto",
    titulo: `${f.noites_frias_ano} noites frias por ano`,
    sub: `Abaixo de ${f.limiar_c}&nbsp;&deg;C, em ${f.lugar}`,
    aba: "lugar",
    css: `
      .g{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:15px 14px 12px}
      .lin{display:flex;align-items:center;gap:9px;margin-bottom:6px}
      .lin b{flex:0 0 26px;font-size:11px;font-weight:900;
        color:${C.tinta3};text-transform:uppercase}
      .lin .tr{flex:1;height:14px;background:#F0F4F1;border-radius:7px;
        overflow:hidden}
      .lin .tr i{display:block;height:100%;border-radius:7px;
        background:${C.azul}}
      .lin .tr i.alto{background:${C.azulEscuro}}
      .lin span{flex:0 0 46px;font-size:11.5px;font-weight:900;
        text-align:right;color:${C.tinta2}}
      .pico{background:${C.azulFundo};border-radius:17px;padding:12px 14px;
        margin-top:11px}
      .pico b{font-size:15px;font-weight:900;color:#075985;display:block}
      .pico span{font-size:12.5px;font-weight:700;color:#0C6E9B;
        line-height:1.3;display:block;margin-top:3px}`,
    miolo: `
      <div class="g">
        ${ms.map(m => `<div class="lin"><b>${m.mes}</b>
          <div class="tr"><i class="${m.noites_frias > max * .7 ? "alto" : ""}"
            style="width:${Math.round((m.noites_frias / max) * 100)}%"></i></div>
          <span>${m.noites_frias}/${m.dias_do_mes}</span></div>`).join("")}
        <div class="pico"><b>${f.mes_mais_frio.longo}: m&iacute;nima m&eacute;dia de ${
          virg(f.mes_mais_frio.minima_media)}&nbsp;&deg;C</b>
          <span>${f.mes_mais_frio.noites_frias} das ${
            f.mes_mais_frio.dias_do_mes} noites. Os meses de ${
            f.meses_no_pico.join(" e ")} concentram quase tudo.</span></div>
      </div>`,
  });
}

/* --------------------------------------- 17. a ladeira, em números */
function telaLadeira() {
  const l = T.ladeiras;
  return M.tela({
    viagem: { destino: V.destino + ", " + V.uf, quando: V.periodo_curto },
    lugar: "Ouro Preto",
    titulo: "A ladeira, medida",
    sub: `${l.trechos} trechos de rua, de 45 em 45 m`,
    aba: "lugar",
    css: `
      .tres{display:flex;gap:8px;margin-bottom:12px}
      .tres div{flex:1;border-radius:17px;padding:12px 8px;text-align:center}
      .tres b{display:block;font-size:22px;font-weight:900;line-height:1}
      .tres span{display:block;font-size:9.5px;font-weight:800;margin-top:4px;
        line-height:1.2}
      .t1{background:${C.marcaFundo}} .t1 b{color:#78350F} .t1 span{color:#92400E}
      .t2{background:#FEF3C7} .t2 b{color:#854D0E} .t2 span{color:#9A6B10}
      .t3{background:#FFEDD5} .t3 b{color:#9A3412} .t3 span{color:#B45309}
      .rampa{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:15px;margin-bottom:11px}
      .rampa svg{width:100%;display:block}
      .rampa p{font-size:12.5px;font-weight:700;color:${C.tinta2};
        line-height:1.3;margin-top:9px}`,
    miolo: `
      <div class="tres">
        <div class="t1"><b>${virg(l.mediana)}%</b><span>A MEDIANA</span></div>
        <div class="t2"><b>${l.acima_de_10}%</b><span>PASSAM DE 10%</span></div>
        <div class="t3"><b>${virg(l.maior)}%</b><span>A MAIS &Iacute;NGREME</span></div>
      </div>
      <div class="rampa">
        <svg viewBox="0 0 300 96">
          <path d="M10 86 H290" stroke="#DCE9DF" stroke-width="2.5"
            stroke-linecap="round"/>
          <path d="M20 86 L150 86 L150 ${86 - 130 * l.mediana / 100} Z"
            fill="${C.marca}" fill-opacity=".3"/>
          <path d="M20 86 L150 ${86 - 130 * l.mediana / 100}"
            stroke="${C.marca}" stroke-width="3.4" stroke-linecap="round"/>
          <path d="M160 86 L288 86 L288 ${86 - 128 * 0.591} Z"
            fill="${C.laranja}" fill-opacity=".3"/>
          <path d="M160 86 L288 ${86 - 128 * 0.591}"
            stroke="${C.laranja}" stroke-width="3.4" stroke-linecap="round"/>
          <text x="85" y="82" font-size="11" font-weight="900"
            fill="${C.marcaEsc}" font-family="Nunito,sans-serif">a mediana</text>
          <text x="196" y="82" font-size="11" font-weight="900"
            fill="#9A3412" font-family="Nunito,sans-serif">a pior</text>
        </svg>
        <p>A cada 10 m andados voc&ecirc; sobe ${virg(l.sobe_por_10m)} m na
          mediana &mdash; e ${virg(l.sobe_por_10m_maior)} m na pior.</p>
      </div>
      <div class="ct azul"><div class="ic">${B.icone("lupa")}</div><div class="tx">
        <div class="tt">O que n&atilde;o sabemos</div>
        <div class="ds">${l.lacuna}</div>
      </div></div>`,
  });
}

/* ------------------------------------------ 18. o mapa das ladeiras */
function telaMapaLadeiras() {
  const l = T.ladeiras;
  return M.tela({
    lugar: "Ouro Preto",
    titulo: "Onde s&atilde;o as piores",
    sub: "Centro hist&oacute;rico",
    aba: "mapa",
    css: `
      .m{border-radius:22px;overflow:hidden;height:336px;margin-bottom:11px;
        border:3px solid #E9EFE9}
      .leg{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:11px}
      .leg span{font-size:11px;font-weight:800;background:#fff;
        border:2px solid #E9EFE9;border-radius:12px;padding:4px 9px;
        display:flex;align-items:center;gap:5px}
      .leg s{width:14px;height:4px;border-radius:2px;display:block}`,
    miolo: `
      <div class="m">${G.desenha("op-ladeiras", {
        janela: { x: 92, y: 96, w: 206, h: 206 } })}</div>
      <div class="leg">
        <span><s style="background:${C.marca}"></s>at&eacute; 10%</span>
        <span><s style="background:${C.laranja}"></s>10 a 20%</span>
        <span><s style="background:#EA580C"></s>mais de 20%</span>
      </div>` +
      M.fala(`${l.aviso}`, "pensa"),
  });
}

/* --------------------------------------------- 19. o mapa da trilha */
function telaMapaTrilha() {
  const t = T.trilha;
  return M.tela({
    lugar: "Pico do Itacolomi",
    titulo: "A subida, em metros",
    sub: `${virg(t.publicado_km)} km pelo IEF &middot; ${t.medido_m} m tra&ccedil;ados no mapa`,
    aba: "mapa",
    css: `
      .m{border-radius:22px;overflow:hidden;height:224px;margin-bottom:11px;
        border:3px solid #E9EFE9}
      .perf{background:#fff;border:3px solid #E9EFE9;border-radius:21px;
        padding:14px 15px 11px;margin-bottom:11px}
      .perf svg{width:100%;display:block}
      .perf .rod{display:flex;justify-content:space-between;margin-top:7px;
        font-size:11px;font-weight:900;color:${C.tinta3}}`,
    miolo: `
      <div class="m">${G.desenha("itacolomi-trilha", {
        trilha: t.trilha, voce: false,
        janela: { x: 42, y: 8, w: 300, h: 224 } })}</div>
      <div class="perf">
        <svg viewBox="0 0 300 84">
          <path d="M8 76 Q70 70 120 52 Q180 32 292 10 L292 80 L8 80 Z"
            fill="${C.marca}" fill-opacity=".26"/>
          <path d="M8 76 Q70 70 120 52 Q180 32 292 10" stroke="${C.marca}"
            stroke-width="3.4" fill="none" stroke-linecap="round"/>
          <circle cx="292" cy="10" r="5.5" fill="${C.marca}"
            stroke="#fff" stroke-width="2.2"/>
        </svg>
        <div class="rod"><span>${t.altitude_cume_m - t.subida_m} m</span>
          <span>+${t.subida_m} m de subida</span>
          <span>${t.altitude_cume_m} m</span></div>
      </div>` +
      M.fala(`Sa&iacute;da <u>at&eacute; 11h</u>: o parque fecha &agrave;s 17h ` +
        `e a descida no escuro &eacute; outra coisa.`, "aponta"),
  });
}

/* ------------------------------------------------ 20. a cobra, o manual */
/* O manual mais importante do conjunto, e o que mais precisa ser curto:
   quem está lendo acabou de ser picado, ou está com alguém que foi.
   Nenhum passo aqui é invenção nossa -- todos saem de material do
   Ministério da Saúde, e o rodapé diz o que o app não é. */
function telaManualCobra() {
  const passos = [
    ["Lave com &aacute;gua e sab&atilde;o", "S&oacute; isso. Nada de torniquete, corte ou suc&ccedil;&atilde;o."],
    ["Mantenha o membro no alto", "Acima do n&iacute;vel do cora&ccedil;&atilde;o, parado."],
    ["Ligue 192 e v&aacute; ao soro", "O soro n&atilde;o est&aacute; em todo hospital."],
    ["Fotografe a cobra de longe", "S&oacute; se for seguro. N&atilde;o tente pegar."],
  ];
  return M.tela({
    lugar: "Pico do Itacolomi",
    titulo: "Picada de cobra",
    sub: "Quatro coisas, nesta ordem",
    aba: "lugar",
    css: `
      .p{display:flex;gap:12px;background:#fff;border:3px solid #E9EFE9;
        border-radius:20px;padding:12px 14px;margin-bottom:9px}
      .p .n{flex:0 0 auto;width:30px;height:30px;border-radius:50%;
        background:${C.marca};color:${C.sobreMarca};font-size:15px;font-weight:900;
        display:grid;place-items:center}
      .p .tt{font-size:15px;font-weight:900;line-height:1.18}
      .p .ds{font-size:12.5px;font-weight:700;color:${C.tinta2};
        line-height:1.28;margin-top:2px}
      .nao{background:#FFE4E6;border-radius:18px;padding:12px 14px;
        margin-bottom:10px}
      .nao b{display:block;font-size:11px;font-weight:900;letter-spacing:.12em;
        color:#9F1239;margin-bottom:4px}
      .nao p{font-size:14px;font-weight:800;color:#BE123C;line-height:1.3}
      .rod{font-size:11.5px;font-weight:800;color:${C.tinta3};
        text-align:center;line-height:1.35;margin-top:3px}`,
    miolo:
      passos.map(([t, d], i) => `<div class="p"><div class="n">${i + 1}</div>
        <div><div class="tt">${t}</div><div class="ds">${d}</div></div></div>`).join("") +
      `<div class="nao"><b>NUNCA</b><p>Torniquete, corte, suc&ccedil;&atilde;o, gelo,
        caf&eacute; nem folha de planta na ferida.</p></div>
      <p class="rod">Isto n&atilde;o substitui atendimento m&eacute;dico &mdash;
        ligue 192.<br>Passos conforme o Minist&eacute;rio da Sa&uacute;de.</p>`,
  });
}

/* -------------------------------------------- 21. o que levar na trilha */
function telaMochila() {
  const t = T.trilha;
  return M.tela({
    lugar: "Pico do Itacolomi",
    titulo: "O que vai na mochila",
    sub: t.trilha,
    aba: "lugar",
    css: `
      .it{display:flex;gap:11px;align-items:flex-start;background:#fff;
        border:3px solid #E9EFE9;border-radius:19px;padding:11px 13px;
        margin-bottom:9px}
      .it.dest{border-color:${C.amarelo};background:#FEFCE8}
      .it .n{flex:0 0 auto;min-width:56px;text-align:center;font-size:13px;
        font-weight:900;color:${C.marcaEsc};line-height:1.15}
      .it.dest .n{color:#854D0E}
      .it .tx{flex:1;min-width:0}
      .it .o{font-size:14.5px;font-weight:900;line-height:1.18}
      .it .p{font-size:11.5px;font-weight:700;color:${C.tinta2};
        line-height:1.25;margin-top:2px}
      .it .de{font-size:10px;font-weight:800;color:${C.tinta3};margin-top:3px}`,
    miolo: t.itens.slice(0, 4).map(i => `
      <div class="it ${i.destaque ? "dest" : ""}">
        <div class="n">${i.numero}</div>
        <div class="tx"><div class="o">${i.o_que}</div>
          <div class="p">${i.porque}</div>
          <div class="de">${i.de_onde}</div></div>
      </div>`).join(""),
  });
}

/* ---------------------------------------------------- 22. onde tem soro */
function telaSoro() {
  const s = T.socorro;
  return M.tela({
    lugar: "Pico do Itacolomi",
    titulo: "Onde tem soro",
    sub: "A mais pr&oacute;xima da portaria",
    aba: "mapa",
    css: `
      .m{border-radius:22px;overflow:hidden;height:218px;margin-bottom:10px;
        border:3px solid #E9EFE9}
      .leg{display:flex;gap:6px;margin-bottom:10px}
      .leg span{font-size:10.5px;font-weight:800;background:#fff;
        border:2px solid #E9EFE9;border-radius:11px;padding:3px 7px;
        display:flex;align-items:center;gap:4px}
      .leg s{width:11px;height:11px;border-radius:3px;display:block}
      .card{background:${C.marcaFundo};border-radius:21px;padding:13px 15px;
        margin-bottom:10px}
      .card b{display:block;font-size:16.5px;font-weight:900;color:#78350F;
        line-height:1.2}
      .card .e{font-size:12.5px;font-weight:700;color:#92400E;margin-top:3px}
      .card .km{display:inline-block;background:${C.marca};color:${C.sobreMarca};
        font-size:12px;font-weight:900;border-radius:11px;padding:3px 10px;
        margin-top:8px}`,
    miolo: `
      <div class="m">${G.desenha("soro-minas", { rotuloVoce: false })}</div>
      <div class="leg">
        <span><s style="background:${C.marca}"></s>tem soro</span>
        <span><s style="background:${C.amarelo}"></s>tem parte</span>
        <span><s style="background:#E4EBE5"></s>nenhuma unidade</span>
      </div>
      <div class="card"><b>${s.nome}</b>
        <div class="e">${s.endereco} &middot; ${s.bairro}</div>
        <div class="km">${virg(s.km_em_linha_reta)} km de ${s.de_onde}</div>
      </div>` +
      M.fala(`${s.ressalva}`, "pensa"),
  });
}

/* ---------------------------------------- 23. a emergência, offline */
function telaOffline() {
  const e = T.emergencia;
  const br = (e.paises || []).find(p => p.pais === "br");
  return M.tela({
    titulo: "Sem sinal, sem bateria",
    sub: "O que continua funcionando",
    aba: "sos",
    css: `
      .n{display:flex;gap:9px;margin-bottom:10px}
      .n div{flex:1;background:#fff;border:3px solid #E9EFE9;
        border-radius:18px;padding:13px 9px;text-align:center}
      .n b{display:block;font-size:26px;font-weight:900;line-height:1;
        color:${C.marcaEsc}}
      .n span{display:block;font-size:10.5px;font-weight:800;
        color:${C.tinta2};margin-top:5px;line-height:1.2}
      .av{background:${C.marcaFundo};border-radius:19px;padding:14px 16px}
      .av b{display:block;font-size:11px;font-weight:900;letter-spacing:.12em;
        color:${C.marcaEsc};margin-bottom:5px}
      .av p{font-size:14.5px;font-weight:800;color:#78350F;line-height:1.32}`,
    miolo: `
      <div class="n">
        ${(br.numeros || []).slice(0, 3).map(x => `<div><b>${x.numero}</b>
          <span>${x.rotulo}</span></div>`).join("")}
      </div>` +
      M.fala(`Estes n&uacute;meros funcionam <u>de qualquer celular</u>, ` +
        `mesmo sem cr&eacute;dito e sem chip.`, "aponta") + `
      <div class="av"><b>JÁ BAIXADO</b>
        <p>A ficha do lugar onde voc&ecirc; est&aacute; fica no aparelho.
          Abre sem internet.</p></div>`,
  });
}

/* --------------------------------------------- 24. o que sabemos daqui */
function telaSabemos() {
  const b = T.barragem;
  const lac = T.lacunas;
  return M.tela({
    lugar: "Ant&ocirc;nio Pereira",
    titulo: "O que sabemos daqui",
    sub: "E de onde cada coisa veio",
    aba: "lugar",
    css: `
      .n3{display:flex;gap:8px;margin-bottom:13px}
      .n3 div{flex:1;border-radius:17px;padding:12px 7px;text-align:center}
      .n3 b{display:block;font-size:21px;font-weight:900;line-height:1}
      .n3 span{display:block;font-size:9px;font-weight:800;margin-top:4px;
        line-height:1.2}
      .a{background:${C.marcaFundo}} .a b{color:#78350F} .a span{color:#92400E}
      .c{background:#FEF3C7} .c b{color:#854D0E} .c span{color:#9A6B10}
      .d{background:${C.azulFundo}} .d b{color:#075985} .d span{color:#0C6E9B}
      .fonte{display:flex;align-items:center;gap:10px;background:#fff;
        border:3px solid #E9EFE9;border-radius:17px;padding:10px 13px;
        margin-bottom:8px}
      .fonte .q{flex:0 0 auto;width:30px;height:30px;border-radius:9px;
        background:${C.marca};display:grid;place-items:center}
      .fonte .t{flex:1;font-size:13.5px;font-weight:800;line-height:1.2}
      .fonte .y{font-size:10.5px;font-weight:800;color:${C.tinta3}}`,
    miolo: `
      <div class="n3">
        <div class="a"><b>${b.barragens.length}</b><span>BARRAGENS NO RAIO</span></div>
        <div class="c"><b>${b.margem.metros} m</b><span>ACIMA DA MANCHA</span></div>
        <div class="d"><b>${lac.catalogados}</b><span>PERGUNTAS ABERTAS</span></div>
      </div>
      <div class="fonte"><div class="q">${B.icone("cruz")}</div>
        <div class="t">Mancha e sirene</div><div class="y">PAEBM / Vale</div></div>
      <div class="fonte"><div class="q">${B.icone("montanha")}</div>
        <div class="t">Altura do terreno</div><div class="y">SRTM / NASA</div></div>
      <div class="fonte"><div class="q">${B.icone("casaco")}</div>
        <div class="t">Clima e chuva</div><div class="y">Open-Meteo</div></div>
      <div class="fonte"><div class="q">${B.icone("posto")
        .replace(/#1E40AF/g, "#fff").replace(/fill="#fff"\/>/, 'fill="#B45309"/>')}</div>
        <div class="t">Quem socorre</div><div class="y">CNES / MS</div></div>` +
      M.fala(`Cada n&uacute;mero tem dono. <u>Nenhum &eacute; nosso palpite.</u>`,
        "normal"),
  });
}

/* A VIAGEM -- a tela que mostra a pergunta, nao so a resposta.
 *
 * Vinte telas respondiam a "Ouro Preto, julho" e nenhuma dizia que
 * havia uma viagem marcada. Quem abria a maquete via numeros bons sem
 * saber a que pergunta serviam. Esta tela e a pergunta. */
function telaViagem() {
  const prontos = [
    ["casaco", "O que levar na mala",
     T.mala.itens.length + " itens, com o porqu&ecirc; de cada um"],
    ["bota", "Que cal&ccedil;ado usar",
     T.ladeiras.acima_de_10 + "% das ruas passam de 10% de inclina&ccedil;&atilde;o"],
    ["cruz", "Onde tem socorro",
     T.socorro.tipo + " 24 h a " +
     String(T.socorro.km_em_linha_reta).replace(".", ",") + " km"],
    ["lupa", "O que ningu&eacute;m publica",
     T.lacunas.esperando_dado + " coisas, ditas na cara"],
  ];
  return M.tela({
    viagem: { destino: V.destino + ", " + V.uf, quando: V.periodo_curto },
    lugar: "Seus bichos",
    titulo: "Sua viagem",
    sub: `${V.destino}, ${V.uf} &middot; ${V.periodo_longo}`,
    aba: "lugar",
    css: `
      .cart{background:${M.C.base};border-radius:20px;padding:14px 17px 13px;
        color:#fff;margin-bottom:12px}
      .cart .de{font-size:11px;font-weight:900;letter-spacing:.17em;
        text-transform:uppercase;color:${M.C.claro};opacity:.85}
      .cart .on{font-size:25px;font-weight:900;line-height:1.08;margin-top:5px}
      .cart .qd{display:flex;align-items:center;gap:8px;margin-top:9px;
        font-size:14px;font-weight:800;color:#E6E9EE}
      .cart .qd b{background:${M.C.marca};color:${M.C.sobreMarca};
        border-radius:9px;padding:3px 9px;font-size:13px;font-weight:900}
      .gr{display:grid;grid-template-columns:1fr 1fr;gap:9px;
        margin-bottom:12px}
      .gr div{background:#fff;border:3px solid #E9ECEF;border-radius:16px;
        padding:10px 12px}
      .gr b{display:block;font-size:21px;font-weight:900;line-height:1.05;
        color:${M.C.marcaEsc}}
      .gr span{display:block;font-size:11.5px;font-weight:700;
        color:${M.C.tinta2};margin-top:2px;line-height:1.25}
      .ja{font-size:11px;font-weight:900;letter-spacing:.15em;
        text-transform:uppercase;color:${M.C.tinta3};margin-bottom:7px}
      .pr{display:flex;align-items:center;gap:11px;background:#fff;
        border:3px solid #E9ECEF;border-radius:16px;padding:7px 12px;
        margin-bottom:7px}
      .pr .q{width:35px;height:35px;background:${M.C.marca};
        border-radius:11px;padding:7px;flex:0 0 auto}
      .pr .q svg{width:100%;height:100%;display:block}
      .pr .tx{flex:1;min-width:0}
      .pr .o{font-size:14.5px;font-weight:900;line-height:1.2}
      .pr .p{font-size:12px;font-weight:700;color:${M.C.tinta2};
        margin-top:1px}
      .pr i{font-size:20px;font-style:normal;color:${M.C.tinta3}}`,
    miolo: `
      <div class="cart">
        <div class="de">voc&ecirc; vai para</div>
        <div class="on">${V.destino}, ${V.uf}</div>
        <div class="qd"><b>${V.dia_ini}&ndash;${V.dia_fim} ${V.mes_longo
          }</b>${V.noites} noites</div>
      </div>
      <div class="gr">
        <div><b>${V.noites_frias}/${V.dias_do_mes}</b><span>noites abaixo de
          15&nbsp;&deg;C em ${V.mes_longo}</span></div>
        <div><b>${V.chuva}&nbsp;mm</b><span>de chuva no m&ecirc;s, o mais
          seco do ano</span></div>
      </div>
      <div class="ja">o app j&aacute; respondeu</div>
      ${prontos.map(([ic, o, p]) => `
        <div class="pr"><div class="q">${B.icone(ic)}</div>
          <div class="tx"><div class="o">${o}</div><div class="p">${p}</div></div>
          <i>&rsaquo;</i></div>`).join("")}` +
      M.fala(`A data <u>decide o que vai na mala</u>.`, "aponta"),
  });
}

(async () => {
  const telas = [
    ["n50-sua-viagem", telaViagem()],
    ["n14-quando-ir", telaDatas()],
    ["n15-a-mala", telaMala()],
    ["n16-o-frio", telaFrio()],
    ["n17-a-ladeira", telaLadeira()],
    ["n18-mapa-ladeiras", telaMapaLadeiras()],
    ["n19-mapa-trilha", telaMapaTrilha()],
    ["n20-manual-cobra", telaManualCobra()],
    ["n21-mochila", telaMochila()],
    ["n22-onde-tem-soro", telaSoro()],
    ["n23-sem-sinal", telaOffline()],
    ["n24-o-que-sabemos", telaSabemos()],
  ];
  console.log("terceiro lote:");
  await M.fotografa(telas, DEST);
})();
