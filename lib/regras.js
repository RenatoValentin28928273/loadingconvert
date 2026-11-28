// Regras automáticas dos itens novos do checklist (os 28 originais ficam em lib/checks.js → rodarChecks).
// Cada regra devolve { ok: true | false | null, evidencia }.

const SEM_HTML = "Não conseguimos ler o texto desta página: ela é montada por JavaScript ou bloqueou a leitura automática.";
const SEM_PSI = "O Google PageSpeed não respondeu nesta análise.";

export function regrasExtras({ pagina, html, psi, url, produto }) {
  const t = pagina.textoLower;
  const h = pagina.htmlLower;
  const texto = pagina.texto;
  const semHtml = pagina.palavras < 80;
  const lh = psi?.lighthouseResult;
  const r = {};

  const trecho = (re) => {
    const m = new RegExp(re.source, "i").exec(texto);
    if (!m) return null;
    const ini = Math.max(0, m.index - 30), fim = Math.min(texto.length, m.index + m[0].length + 40);
    return (ini > 0 ? "…" : "") + texto.slice(ini, fim).trim() + (fim < texto.length ? "…" : "");
  };
  // Regra de texto: procura no texto visível
  const porTexto = (id, re, procurado) => {
    if (semHtml) return (r[id] = { ok: null, evidencia: SEM_HTML });
    const tr = trecho(re);
    r[id] = tr ? { ok: true, evidencia: `Encontramos na página: “${tr}”` } : { ok: false, evidencia: `Não encontramos ${procurado} no texto da página.` };
  };
  // Regra de HTML: procura no código da página
  const porHtml = (id, re, achou, naoAchou) => {
    if (!html) return (r[id] = { ok: null, evidencia: SEM_HTML });
    r[id] = re.test(h) ? { ok: true, evidencia: achou } : { ok: false, evidencia: naoAchou };
  };
  // Regra do Google: usa a primeira auditoria disponível da lista (o Lighthouse muda nomes entre versões)
  const porAuditoria = (id, ids, bomTexto, ruimTexto) => {
    if (!lh) return (r[id] = { ok: null, evidencia: SEM_PSI });
    const existentes = ids.map((x) => lh.audits?.[x]).filter(Boolean);
    if (!existentes.length) return (r[id] = { ok: null, evidencia: "O Google não devolveu esta verificação nesta análise." });
    const a = existentes.find((x) => x.score != null);
    if (!a) {
      // "não se aplica" = nada a corrigir; informativa = sem nota, não dá para afirmar
      return (r[id] = existentes.some((x) => x.scoreDisplayMode === "notApplicable")
        ? { ok: true, evidencia: bomTexto }
        : { ok: null, evidencia: "O Google trouxe esta verificação sem nota, então não dá para dizer se passou." });
    }
    const ok = a.score >= 0.9;
    // O Google devolve o detalhe em inglês ("Est savings of 640 KiB"): aproveitamos só o número
    const m = /([\d.,]+)\s*(KiB|MiB|ms|s)\b/.exec(a.displayValue || "");
    const un = { KiB: "KB", MiB: "MB", ms: "ms", s: "s" };
    const economia = m ? ` Economia estimada pelo Google: ${m[1].replace(/,/g, "").replace(".", ",")} ${un[m[2]]}.` : "";
    r[id] = { ok, evidencia: ok ? bomTexto : ruimTexto + economia };
  };

  // ── Velocidade
  const exp = psi?.loadingExperience;
  if (!psi) r.exp_real = { ok: null, evidencia: SEM_PSI };
  else if (!exp?.overall_category || exp.origin_fallback) {
    r.exp_real = { ok: null, evidencia: "O Google ainda não tem dados suficientes de visitantes reais desta página (é comum em lojas com menos tráfego)." };
  } else {
    const m = exp.metrics || {};
    const lcp = m.LARGEST_CONTENTFUL_PAINT_MS?.percentile;
    const inp = m.INTERACTION_TO_NEXT_PAINT?.percentile;
    const partes = [lcp != null ? `carregamento em ${(lcp / 1000).toFixed(1).replace(".", ",")} s` : null, inp != null ? `resposta ao toque em ${inp} ms` : null].filter(Boolean).join(" e ");
    const nome = { FAST: "boa", AVERAGE: "média", SLOW: "ruim" }[exp.overall_category] || exp.overall_category;
    r.exp_real = { ok: exp.overall_category === "FAST", evidencia: `Nos últimos 28 dias, a experiência real dos visitantes foi ${nome}${partes ? ` (${partes}, para 75% das visitas)` : ""}.` };
  }
  porAuditoria("img_formato", ["image-delivery-insight", "modern-image-formats", "uses-optimized-images"], "As imagens já estão em formato, compressão e tamanho adequados.", "O Google encontrou imagens que podem ficar mais leves (formato, compressão ou tamanho).");
  porAuditoria("bloqueio", ["render-blocking-insight", "render-blocking-resources"], "Nenhum arquivo relevante bloqueia a exibição inicial.", "O Google encontrou arquivos que seguram a exibição da página.");
  porAuditoria("terceiros", ["third-parties-insight", "third-party-summary"], "Os scripts de terceiros não pesam de forma relevante.", "O Google apontou scripts de terceiros pesando na página.");
  porAuditoria("cache", ["cache-insight", "uses-long-cache-ttl"], "Os arquivos já têm cache adequado.", "O Google encontrou arquivos com cache curto ou sem cache.");
  porAuditoria("fontes", ["font-display-insight", "font-display"], "As fontes não escondem o texto durante o carregamento.", "O Google apontou fontes que atrasam a exibição do texto.");

  // ── Preço e pagamento
  porTexto("bandeiras", /visa|mastercard|\belo\b|american express|amex|hipercard|boleto|cart[ãa]o de cr[ée]dito/, "as formas de pagamento aceitas (bandeiras, boleto)");
  if (r.bandeiras.ok === false && /visa|mastercard|hipercard|boleto/.test(h)) {
    r.bandeiras = { ok: true, evidencia: "As formas de pagamento aparecem como imagens (bandeiras) no código da página." };
  }

  // ── Variações e compra
  porTexto("cp_estoque", /em estoque|dispon[ií]vel|[úu]ltimas unidades|pronta entrega|esgotad|indispon[ií]vel|restam \d|apenas \d+ unidade/, "informação de estoque ou disponibilidade");
  if (r.cp_estoque.ok === false && /"availability"\s*:\s*"[^"]*instock/.test(h)) {
    r.cp_estoque = { ok: false, evidencia: "O estoque só aparece nos dados estruturados (para o Google), não no texto visível para o cliente." };
  }

  // ── Confiança
  porHtml("cf_privacidade", /<a\b[^>]*href=["'][^"']*privac|pol[ií]tica de privacidade/, "Encontramos link ou menção à política de privacidade.", "Não encontramos link para política de privacidade.");
  if (semHtml) r.cf_contato = { ok: null, evidencia: SEM_HTML };
  else {
    const tel = /\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b/.exec(texto);
    const email = /[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/i.exec(texto);
    const ach = tel?.[0] || email?.[0] || (/mailto:|tel:/.test(h) ? "link de e-mail ou telefone" : null);
    r.cf_contato = ach ? { ok: true, evidencia: `Encontramos contato na página: “${ach}”` } : { ok: false, evidencia: "Não encontramos telefone ou e-mail de contato na página." };
  }
  porTexto("cf_endereco", /\b\d{5}-\d{3}\b/, "um endereço com CEP");

  // ── Prova social
  porTexto("pv_qtd", /\d[\d.]*\s*(avalia[çc][õo]es|avalia[çc][ãa]o|reviews?|coment[áa]rios|opini[õo]es)/, "a quantidade de avaliações (ex.: “123 avaliações”)");
  porHtml("pv_schema", /aggregaterating/, "Os dados estruturados incluem a nota média (aggregateRating).", "Os dados estruturados não incluem nota de avaliações (aggregateRating).");

  // ── Entrega
  if (semHtml) r.en_politica = { ok: null, evidencia: SEM_HTML };
  else {
    const re = /pol[ií]tica de (entrega|envio|frete)|prazos? de entrega|envio e entrega|informa[çc][õo]es de (entrega|envio)|formas de envio/;
    const tr = trecho(re);
    const noLink = pagina.extras.some((x) => re.test(x.texto.toLowerCase()));
    r.en_politica = tr || noLink
      ? { ok: true, evidencia: tr ? `Encontramos na página: “${tr}”` : "Encontramos link para informações de entrega." }
      : { ok: false, evidencia: "Não encontramos link ou seção com informações de entrega." };
  }

  // ── Conteúdo
  porTexto("especificacoes", /especifica[çc][õo]es|ficha t[ée]cnica|dimens[õo]es|medidas|composi[çc][ãa]o|material|peso l[ií]quido|informa[çc][õo]es t[ée]cnicas|tabela nutricional|informa[çc][ãa]o nutricional|ingredientes|caracter[ií]sticas t[ée]cnicas|voltagem|pot[êe]ncia/, "especificações técnicas (medidas, material, composição)");

  // ── Fotos e vídeo
  if (!html) r.md_fotos = { ok: null, evidencia: SEM_HTML };
  else {
    const srcs = new Set();
    for (const m of html.matchAll(/<img\b[^>]*?\s(?:data-)?src=["']([^"']+)["']/gi)) {
      const s = m[1].split("?")[0];
      if (/\/products?\/|\/produtos?\/|upload\/produto|cdn\.shopify\.com\/s\/files|vteximg|\/arquivos\/ids\/|mitiendanube|nuvemshop|cdn\.awsli|\/catalog\/product/i.test(s) && !/logo|icon|sprite|selo|banner/i.test(s)) {
        srcs.add(s.replace(/_\d+x\d*|-\d+x\d+|\/\d+x\d+\//g, ""));
      }
    }
    const n = srcs.size;
    const nLd = produto?.qtdImagens || 0;
    r.md_fotos = nLd >= 3
      ? { ok: true, evidencia: `Os dados estruturados listam ${nLd} fotos deste produto.` }
      : n >= 3
      ? { ok: null, evidencia: `Há ${n} imagens de produto na página, mas algumas podem ser de produtos relacionados. Conte as fotos da galeria.` }
      : { ok: n === 0 ? null : false, evidencia: n === 0 ? "Não conseguimos identificar as fotos do produto no código (a galeria pode ser carregada por JavaScript)." : `Encontramos só ${n} foto(s) do produto.` };
  }
  porHtml("md_video", /<video\b|youtube(-nocookie)?\.com\/embed|youtu\.be\/|player\.vimeo\.com|vimeo\.com\/\d/, "A página tem vídeo do produto.", "Não encontramos vídeo na página.");

  // ── Mobile
  porAuditoria("mb_toque", ["target-size"], "Os botões e links têm tamanho de toque adequado.", "O Google encontrou botões ou links pequenos ou próximos demais uns dos outros.");
  if (!html) r.mb_lang = { ok: null, evidencia: SEM_HTML };
  else {
    const lang = /<html[^>]*\blang=["']([^"']+)["']/i.exec(html)?.[1];
    r.mb_lang = lang ? { ok: /^pt/i.test(lang), evidencia: `O idioma da página está definido como “${lang}”.` } : { ok: false, evidencia: "A página não define o idioma (atributo lang)." };
  }

  // ── Dúvidas
  porHtml("dv_canal", /href=["'](mailto:|tel:|https?:\/\/(wa\.me|api\.whatsapp))|fale conosco|central de (ajuda|atendimento)/, "Encontramos canal de atendimento na página.", "Não encontramos chat, telefone, e-mail ou WhatsApp na página.");

  // ── SEO
  if (!html) {
    for (const id of ["se_indexavel", "se_canonical", "se_breadcrumb", "se_og"]) r[id] = { ok: null, evidencia: SEM_HTML };
  } else {
    const robots = /<meta[^>]+name=["']robots["'][^>]*>/i.exec(html)?.[0] || "";
    r.se_indexavel = /noindex/i.test(robots)
      ? { ok: false, evidencia: "A página tem a meta tag robots com “noindex”: o Google não vai mostrá-la." }
      : { ok: true, evidencia: "A página está liberada para aparecer no Google." };
    const can = /<link[^>]+rel=["']canonical["'][^>]*>/i.exec(html)?.[0];
    const canHref = can && /href=["']([^"']+)["']/i.exec(can)?.[1];
    r.se_canonical = canHref ? { ok: true, evidencia: `URL canônica: ${canHref.slice(0, 120)}` } : { ok: false, evidencia: "Não encontramos a tag canonical." };
    r.se_breadcrumb = /class=["'][^"']*breadcrumb|breadcrumblist|aria-label=["']breadcrumb/i.test(h)
      ? { ok: true, evidencia: "Encontramos trilha de navegação (breadcrumb) na página." }
      : { ok: false, evidencia: "Não encontramos trilha de navegação (breadcrumb)." };
    const og = ["og:title", "og:description", "og:image"].filter((k) => new RegExp(`(property|name)=["']${k}["']`, "i").test(html));
    r.se_og = og.length === 3
      ? { ok: true, evidencia: "Título, descrição e imagem de compartilhamento estão configurados." }
      : { ok: false, evidencia: `Faltam: ${["og:title", "og:description", "og:image"].filter((k) => !og.includes(k)).join(", ")}.` };
  }
  try {
    const u = new URL(url);
    const legivel = /[a-z]{3,}-[a-z]{2,}/i.test(decodeURIComponent(u.pathname)) || /\/[a-z]{4,}[^/]*$/i.test(u.pathname);
    const ruim = /[?&](id|product_id|produto_id|sku|pid)=/i.test(u.search) || /\/\d{5,}\/?$/.test(u.pathname);
    r.se_url = { ok: legivel && !ruim, evidencia: `Endereço analisado: ${u.pathname}${u.search ? u.search.slice(0, 40) : ""}` };
  } catch {
    r.se_url = { ok: null, evidencia: "Não foi possível ler o endereço." };
  }

  // ── Medição (as tags podem estar dentro do Google Tag Manager, que não dá para ver no HTML)
  if (!html) {
    for (const id of ["me_ga4", "me_meta", "me_gads", "me_heatmap"]) r[id] = { ok: null, evidencia: SEM_HTML };
  } else {
    const gtm = /googletagmanager\.com\/gtm\.js|\bgtm-[a-z0-9]{4,}/i.test(h);
    const medir = (id, re, nome) => {
      if (re.test(h)) r[id] = { ok: true, evidencia: `Encontramos ${nome} no código da página.` };
      else if (gtm) r[id] = { ok: null, evidencia: `Não vimos ${nome} direto no código, mas a página usa Google Tag Manager, onde ele pode estar configurado. Confira no GTM.` };
      else r[id] = { ok: false, evidencia: `Não encontramos ${nome} no código da página.` };
    };
    medir("me_ga4", /googletagmanager\.com\/gtag\/js\?id=g-|gtag\(\s*['"]config['"]\s*,\s*['"]g-/, "o Google Analytics 4");
    medir("me_meta", /connect\.facebook\.net\/[^"']*fbevents\.js|fbq\(\s*['"]init/, "o Pixel da Meta");
    medir("me_gads", /\baw-\d{6,}|googleadservices\.com\/pagead\/conversion/, "a tag do Google Ads");
    medir("me_heatmap", /clarity\.ms|static\.hotjar\.com|mouseflow|smartlook|luckyorange/, "uma ferramenta de mapa de calor (Clarity, Hotjar ou similar)");
  }

  return r;
}
