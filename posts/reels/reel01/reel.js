// Reel 01 (loadingconvert): animações determinísticas. render(t) desenha o quadro do instante t (segundos).
const TL = window.TL;
const $ = (id) => document.getElementById(id);
const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => 1 - Math.pow(1 - clamp(x), 3);
const prog = (lt, ini, dur) => ease((lt - ini) / dur);
const fmt = (n) => 'R$ ' + Math.round(n).toLocaleString('pt-BR');
const CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="#0e0e10" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';

// ---------- montagem dos elementos repetidos ----------
const GRADE = { cols: 10, rows: 10, passo: 50, x0: 302, y0: 862, vip: 54 };
for (let i = 0; i < 100; i++) {
  const d = document.createElement('div');
  d.className = 'ponto' + (i === GRADE.vip ? ' vip' : '');
  d.id = 'pt' + i;
  d.style.left = GRADE.x0 + (i % 10) * GRADE.passo + 'px';
  d.style.top = GRADE.y0 + Math.floor(i / 10) * GRADE.passo + 'px';
  $('a-grade').appendChild(d);
}
for (const lado of ['esq', 'dir']) {
  for (let i = 0; i < 9; i++) {
    const p = document.createElement('div');
    p.className = 'p';
    p.id = `c-${lado}-${i}`;
    $(`c-${lado}`).appendChild(p);
  }
}
const FUNIL = [['Visitas', 100], ['Página de produto', 55], ['Carrinho', 9], ['Checkout', 4], ['Compra', 1]];
FUNIL.forEach(([nome, v], i) => {
  const top = 690 + i * 118;
  $('f-linhas').insertAdjacentHTML('beforeend',
    `<div class="abs f-rot" id="f-r${i}" style="left:60px;top:${top + 8}px;width:312px">${nome}</div>` +
    `<div class="abs f-barra" id="f-b${i}" style="left:396px;top:${top}px;width:${Math.max(8, v * 4.8)}px"></div>` +
    `<div class="abs f-val" id="f-v${i}" style="left:${396 + Math.max(8, v * 4.8) + 18}px;top:${top + 8}px">${v}%</div>`);
});
const ITENS = ['Parcelas e Pix perto do preço', 'Frete e prazo pelo CEP', 'Avaliações perto do botão', 'Botão de compra sempre à vista'];
ITENS.forEach((txt, i) => {
  $('g-itens').insertAdjacentHTML('beforeend',
    `<div class="abs item" id="g-i${i}" style="left:80px;top:${640 + i * 160}px;width:920px;height:124px"><div class="check">${CHECK}</div><div>${txt}</div></div>`);
});

// ---------- utilidades de tempo ----------
function cena(t) {
  let s = 0;
  for (let i = 0; i < TL.scenes.length; i++) if (t >= TL.scenes[i].start) s = i;
  return s;
}
function cue(s, trecho, ocorrencia = 1) {
  const ws = TL.scenes[s].words;
  let n = 0;
  for (const w of ws) {
    if (w.w.toLowerCase().includes(trecho.toLowerCase())) { n++; if (n === ocorrencia) return w.t0; }
  }
  return 0;
}
function mostra(el, o, dy = 0, escala = 1) {
  el.style.opacity = o;
  const base = el.classList.contains('centro') ? 'translateX(-50%) ' : '';
  el.style.transform = `${base}translateY(${(1 - o) * dy}px) scale(${escala})`;
}

// ---------- grupos ----------
const GRUPO_DA_CENA = ['A', 'A', 'B', 'C', 'D', 'D', 'D', 'E', 'F', 'F', 'G', 'H', 'I', 'J'];
const INICIO_GRUPO = {};
GRUPO_DA_CENA.forEach((g, i) => { if (!(g in INICIO_GRUPO)) INICIO_GRUPO[g] = i; });

const grupos = {
  A(s, lt) {
    if (s === 0) {
      mostra($('a-card'), prog(lt, 0.05, 0.35), 30);
      const sv = prog(lt, 0.45, 0.35);
      $('a-seta').style.transform = `scaleY(${sv})`;
      $('a-seta').style.opacity = sv > 0 ? 1 : 0;
      $('a-rot').style.opacity = prog(lt, 0.6, 0.3);
      for (let i = 0; i < 100; i++) {
        const lin = Math.floor(i / 10), col = i % 10;
        const o = prog(lt, 0.75 + lin * 0.11 + col * 0.012, 0.25);
        const p = $('pt' + i);
        p.style.opacity = o;
        p.style.transform = `scale(${0.4 + 0.6 * o})`;
        p.style.borderColor = '#6a6a72';
        p.style.background = 'transparent';
        p.style.boxShadow = 'none';
      }
      $('a-ex').style.opacity = 0;
    } else {
      mostra($('a-card'), 1);
      $('a-seta').style.transform = 'scaleY(1)';
      $('a-seta').style.opacity = 1;
      $('a-rot').style.opacity = 1;
      const apaga = prog(lt, 0.15, 0.6);
      const vip = prog(lt, 0.55, 0.45);
      for (let i = 0; i < 100; i++) {
        const p = $('pt' + i);
        p.style.transform = 'scale(1)';
        if (i === GRADE.vip) {
          p.style.opacity = 1;
          p.style.background = `rgba(198,244,50,${vip})`;
          p.style.borderColor = vip > 0 ? `rgb(${106 + 92 * vip},${106 + 138 * vip},${114 - 64 * vip})` : '#6a6a72';
          p.style.boxShadow = `0 0 ${24 * vip}px rgba(198,244,50,${0.8 * vip})`;
          p.style.transform = `scale(${1 + 0.25 * vip})`;
        } else {
          p.style.opacity = 1 - 0.6 * apaga;
          p.style.background = 'transparent';
          p.style.boxShadow = 'none';
        }
      }
      $('a-ex').style.opacity = prog(lt, 0.9, 0.4);
    }
  },
  B(s, lt) {
    const o = prog(lt, 0.05, 0.4);
    $('b-cro').style.opacity = o;
    $('b-cro').style.transform = `scale(${0.86 + 0.14 * o})`;
    mostra($('b-sub'), prog(lt, cue(s, 'otimiza') - 0.1, 0.4), 24);
    $('b-barra').style.transform = `scaleX(${prog(lt, cue(s, 'conversão') - 0.2, 0.6)})`;
  },
  C(s, lt) {
    mostra($('c-esq'), prog(lt, 0.05, 0.35), 30);
    mostra($('c-esq-rot'), prog(lt, 0.15, 0.35), 10);
    $('c-s1').style.transform = `scaleX(${prog(lt, cue(s, 'você') - 0.3, 0.3)})`;
    mostra($('c-pill'), prog(lt, cue(s, 'você'), 0.3), 0, 0.8 + 0.2 * prog(lt, cue(s, 'você'), 0.3));
    $('c-s2').style.transform = `scaleX(${prog(lt, cue(s, 'paga') - 0.2, 0.3)})`;
    mostra($('c-dir'), prog(lt, cue(s, 'paga'), 0.35), 30);
    mostra($('c-dir-rot'), prog(lt, cue(s, 'paga') + 0.1, 0.35), 10);
    for (let i = 0; i < 9; i++) {
      $(`c-esq-${i}`).classList.toggle('on', i === 4);
      $(`c-dir-${i}`).classList.toggle('on', (i === 4 && lt > cue(s, 'vender') - 0.1) || (i === 2 && lt > cue(s, 'vender') + 0.25));
    }
  },
  D(s, lt) {
    const sub = s - INICIO_GRUPO.D; // 0: fórmula, 1: exemplo, 2: 1,5%
    const caixas = [$('d-b0'), $('d-b1'), $('d-b2')];
    caixas.forEach((c, i) => mostra(c, sub === 0 ? prog(lt, 0.1 + i * cueEspaco(s), 0.35) : 1, 30));
    const vals = caixas.map((c) => [...c.querySelectorAll('.val span')]);
    const entra = sub === 1 ? [cue(s, 'dez'), cue(s, 'um'), cue(s, 'cento')] : [1e9, 1e9, 1e9];
    vals.forEach((spans, i) => {
      let o1 = 0;
      if (sub === 1) o1 = prog(lt, entra[i] - 0.1, 0.3);
      if (sub === 2) o1 = 1;
      let o2 = 0;
      if (i === 1 && sub === 2) { o2 = prog(lt, cue(s, 'um') - 0.1, 0.35); o1 = 1 - o2; }
      spans[0].style.opacity = sub === 0 ? 1 : Math.max(0, 1 - (sub === 1 ? prog(lt, entra[i] - 0.1, 0.2) : 1));
      spans[1].style.opacity = o1;
      if (spans[2]) spans[2].style.opacity = o2;
      spans[0].style.color = 'var(--cinza)';
      if (spans[2]) spans[2].style.color = 'var(--acc)';
    });
    caixas[1].classList.toggle('acc', sub === 2 && lt > cue(s, 'um') - 0.1);
    let ores = 0, valor = 15000, acc = false;
    if (sub === 1) {
      const t0 = cue(s, 'Quinze') - 0.35;
      ores = prog(lt, t0, 0.3);
      valor = 15000 * ease((lt - t0) / 0.9);
    } else if (sub === 2) {
      ores = 1;
      const t0 = cue(s, 'vira') - 0.1;
      valor = 15000 + 7500 * ease((lt - t0) / 1.1);
      acc = lt > t0;
    }
    $('d-igual').style.opacity = ores;
    $('d-res').style.opacity = ores;
    $('d-res').textContent = fmt(valor);
    $('d-res').classList.toggle('acc', acc);
    $('d-mes').style.opacity = ores;
    mostra($('d-tag'), sub === 2 ? prog(lt, cue(s, 'mesmo'), 0.35) : 0, 16);
  },
  E(s, lt) {
    const t2 = cue(s, 'Com', 2);
    const u = 0.36; // 1 unidade = 36% do trilho
    mostra($('e-r1'), prog(lt, 0.05, 0.35), 24);
    $('e-hoje').style.opacity = prog(lt, 0.2, 0.3);
    $('e-v1').style.width = 100 * u * (1 + prog(lt, cue(s, 'paga') - 0.25, 0.6)) + '%';
    $('e-s1').style.width = 100 * u * (1 + prog(lt, cue(s, 'vender') - 0.1, 0.6)) + '%';
    mostra($('e-r2'), prog(lt, t2 - 0.15, 0.35), 24);
    $('e-v2').style.width = 100 * u + '%';
    $('e-s2').style.width = 100 * u * (1 + 0.65 * prog(lt, cue(s, 'ganho') - 0.1, 0.7)) + '%';
  },
  F(s, lt) {
    const sub = s - INICIO_GRUPO.F;
    $('f-ex').style.opacity = sub === 0 ? prog(lt, 0.05, 0.3) : 1;
    for (let i = 0; i < 5; i++) {
      const o = sub === 0 ? prog(lt, 0.15 + i * 0.32, 0.45) : 1;
      $('f-r' + i).style.opacity = o;
      $('f-v' + i).style.opacity = o;
      $('f-b' + i).style.transform = `scaleX(${o})`;
      const cor = sub === 1 && i === 2 && lt > 0.2;
      $('f-r' + i).classList.toggle('cor', cor);
      $('f-v' + i).classList.toggle('cor', cor);
      $('f-b' + i).classList.toggle('cor', cor);
    }
    mostra($('f-aviso'), sub === 1 ? prog(lt, cue(s, 'maior') - 0.1, 0.4) : 0, 16);
  },
  G(s, lt) {
    const cues = [cue(s, 'parcelas'), cue(s, 'frete'), cue(s, 'avaliações'), cue(s, 'botão', 2)];
    cues.forEach((c, i) => mostra($('g-i' + i), prog(lt, c - 0.2, 0.35), 28));
  },
  H(s, lt) {
    $('h-ex').style.opacity = prog(lt, 0.05, 0.3);
    mostra($('h-a'), prog(lt, 0.1, 0.35), 30);
    mostra($('h-b'), prog(lt, 0.3, 0.35), 30);
    $('h-ba').style.width = 100 * 0.5 * prog(lt, 0.6, 0.6) + '%';
    $('h-bb').style.width = 100 * 0.65 * prog(lt, 0.75, 0.6) + '%';
    const fica = cue(s, 'Fique') - 0.1;
    $('h-b').classList.toggle('acc', lt > fica);
    $('h-a').style.opacity = lt > fica ? 1 - 0.55 * prog(lt, fica, 0.4) : $('h-a').style.opacity;
    mostra($('h-fica'), prog(lt, fica, 0.35), 12);
  },
  I(s, lt) {
    const depois = cue(s, 'Depois');
    for (let i = 0; i < 3; i++) {
      const el = $('i-g' + i);
      mostra(el, prog(lt, 0.05 + i * 0.12, 0.3), 24);
      const ok = lt > cue(s, 'feche') + 0.15 + i * 0.28;
      const gota = el.querySelector('.gota');
      gota.classList.toggle('ok', ok);
      gota.innerHTML = ok ? CHECK.replace('stroke-width="3.2"', 'stroke-width="2.6"').replace('<svg ', '<svg width="80" height="80" ') : '!';
    }
    mostra($('i-seta'), prog(lt, depois - 0.1, 0.4), 40);
  },
  J(s, lt) {
    mostra($('j-card'), prog(lt, 0.05, 0.4), 30);
    mostra($('j-linha'), prog(lt, cue(s, 'Mande') - 0.15, 0.35), 20);
    mostra($('j-logo'), prog(lt, cue(s, 'Mande') + 0.5, 0.4), 16);
    mostra($('j-arroba'), prog(lt, cue(s, 'Mande') + 0.7, 0.4), 12);
  },
};
function cueEspaco() { return 0.3; }

// ---------- título e legenda ----------
let tituloAtual = '';
function desenhaTitulo(s, lt) {
  const ts = TL.scenes[s].titles;
  let idx = 0;
  for (let i = 0; i < ts.length; i++) if (lt >= ts[i][0]) idx = i;
  const html = ts[idx][1];
  if (html !== tituloAtual) { $('titulo').innerHTML = html; tituloAtual = html; }
  const desde = lt - ts[idx][0];
  // Título continua igual quando a cena seguinte repete o mesmo texto: sem nova animação
  const anterior = s > 0 ? TL.scenes[s - 1].titles.at(-1)[1] : '';
  const repete = idx === 0 && anterior === html;
  const o = repete ? 1 : prog(desde, 0, 0.3);
  $('titulo').style.opacity = o;
  $('titulo').style.transform = `translateY(${(1 - o) * 24}px)`;
}

function desenhaLegenda(s, lt) {
  const sc = TL.scenes[s];
  let ativo = -1;
  sc.words.forEach((w, i) => { if (lt >= w.t0) ativo = i; });
  const ch = sc.chunks.find(([a, b]) => ativo >= a && ativo <= b) || sc.chunks[0];
  const fim = sc.words.at(-1).t1;
  let html = '';
  for (let i = ch[0]; i <= ch[1]; i++) {
    const w = sc.words[i];
    let cls = 'w';
    if (lt > fim + 0.05) cls += ' dito';
    else if (i === ativo) cls += ' on';
    else if (i < ativo) cls += ' dito';
    html += `<span class="${cls}">${w.w}</span> `;
  }
  $('legenda').innerHTML = html;
  $('legenda').style.opacity = ativo < 0 ? prog(lt, 0, 0.15) : 1;
}

// ---------- quadro ----------
window.render = function (t) {
  const s = cena(t);
  const lt = t - TL.scenes[s].start;
  const g = GRUPO_DA_CENA[s];
  for (const k of 'ABCDEFGHIJ') {
    const el = $('g' + k);
    if (k !== g) { el.style.opacity = 0; continue; }
    const ini = INICIO_GRUPO[k];
    const ltGrupo = t - TL.scenes[ini].start;
    el.style.opacity = prog(ltGrupo, 0, 0.25);
    grupos[k](s, lt);
  }
  desenhaTitulo(s, lt);
  desenhaLegenda(s, lt);
  return s;
};
window.render(0);
