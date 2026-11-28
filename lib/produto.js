// Extrai os dados do produto da página (para montar os exemplos "no formato da PDP do cliente").
// Fontes, em ordem: dados estruturados (JSON-LD Product) → Open Graph → texto da página.

const limpa = (s, max = 160) => String(s ?? "").replace(/\s+/g, " ").trim().slice(0, max);

function meta(html, chave) {
  const re = new RegExp(`<meta[^>]+(?:name|property|itemprop)=["']${chave}["'][^>]*>`, "i");
  const tag = html.match(re)?.[0];
  return tag?.match(/content=["']([^"']*)["']/i)?.[1]?.trim() || "";
}

function decodeEnt(s) {
  return String(s || "")
    .replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#39;|&#039;/g, "'")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&nbsp;/g, " ");
}

// Procura um objeto @type Product em todos os blocos JSON-LD (inclui @graph e listas)
function produtoJsonLd(html) {
  const blocos = [...html.matchAll(/<script[^>]+type=["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)];
  for (const [, bruto] of blocos) {
    let dados;
    try { dados = JSON.parse(bruto.trim()); } catch { continue; }
    const fila = [dados];
    while (fila.length) {
      const x = fila.shift();
      if (!x || typeof x !== "object") continue;
      if (Array.isArray(x)) { fila.push(...x); continue; }
      const tipo = [].concat(x["@type"] || []).map(String);
      if (tipo.some((t) => t.toLowerCase() === "product")) return x;
      if (x["@graph"]) fila.push(x["@graph"]);
    }
  }
  return null;
}

const numero = (v) => {
  if (v == null || v === "") return null;
  let s = String(v).replace(/[^\d.,]/g, "");
  if (s.includes(",") && s.lastIndexOf(",") > s.lastIndexOf(".")) s = s.replace(/\./g, "").replace(",", ".");
  else s = s.replace(/,/g, "");
  const n = Number(s);
  return Number.isFinite(n) && n > 0 && n < 1_000_000 ? n : null;
};

const urlValida = (u, base) => {
  try {
    const x = new URL(decodeEnt(u), base);
    return x.protocol === "https:" || x.protocol === "http:" ? x.href : null;
  } catch { return null; }
};

const corValida = (c) => (/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(c || "") ? c : null);

// Preço visível no texto, ignorando valores ligados a frete ("faltam R$ 250 para frete grátis")
export function precoNoTexto(texto) {
  for (const m of String(texto).matchAll(/R\$\s?(\d{1,3}(?:\.\d{3})*,\d{2}|\d+(?:,\d{2})?)/gi)) {
    const antes = texto.slice(Math.max(0, m.index - 30), m.index).toLowerCase();
    const depois = texto.slice(m.index + m[0].length, m.index + m[0].length + 25).toLowerCase();
    // só as palavras imediatamente antes do valor ("Faltam R$", "acima de R$", "Ganhe R$")
    if (/(faltam|acima de|ganhe|economize|desconto de|cupom de)\s*$/.test(antes)) continue;
    if (/^\s*(para (ganhar )?frete|de frete|em frete|de cashback|de desconto|off\b)/.test(depois)) continue;
    return { valor: numero(m[1]), indice: m.index, trecho: m[0] };
  }
  return null;
}

export function extrairProduto(html, texto, url) {
  if (!html) return null;
  const ld = produtoJsonLd(html);
  const oferta = ld ? [].concat(ld.offers || [])[0] : null;
  const ofertaPreco = oferta?.price ?? oferta?.lowPrice ?? oferta?.priceSpecification?.price;

  const nomeBruto = limpa(decodeEnt(ld?.name || meta(html, "og:title") || ""), 160);
  const preco =
    numero(ofertaPreco) ??
    numero(meta(html, "product:price:amount")) ??
    numero(meta(html, "og:price:amount")) ??
    precoNoTexto(texto)?.valor ?? null;

  const imgLd = [].concat(ld?.image || [])[0];
  const imagem = urlValida((typeof imgLd === "object" ? imgLd?.url : imgLd) || meta(html, "og:image") || meta(html, "og:image:secure_url"), url);

  let dominio = "";
  try { dominio = new URL(url).hostname.replace(/^www\./, ""); } catch {}
  const titulo = limpa(decodeEnt(html.match(/<title[^>]*>([\s\S]*?)<\/title>/i)?.[1] || ""), 160);
  const partesTitulo = titulo.split(/\s[|–—-]\s/).map((s) => s.trim()).filter(Boolean);
  const loja = limpa(decodeEnt(meta(html, "og:site_name")) || (partesTitulo.length > 1 ? partesTitulo.at(-1) : "") || dominio.split(".")[0], 40);

  // Fonte do Google Fonts usada pela loja (só o nome da família)
  // Remove o nome da loja do fim do nome do produto ("Camisa Polo — Minimal Club" → "Camisa Polo")
  const semLoja = (n) => {
    if (!n) return n;
    const partes = n.split(/\s[|–—-]\s/).map((x) => x.trim()).filter(Boolean);
    if (partes.length < 2) return n;
    const ult = partes.at(-1).toLowerCase();
    const ref = [loja, dominio.split(".")[0]].filter(Boolean).map((x) => x.toLowerCase());
    return ref.some((r) => ult.includes(r) || r.includes(ult)) ? partes.slice(0, -1).join(" - ") : n;
  };
  const nome = limpa(semLoja(nomeBruto), 120);

  // (ignora fontes de ícones, como Material Icons e Font Awesome)
  let fonte = null;
  for (const m of html.matchAll(/fonts\.googleapis\.com\/css2?\?[^"'>]*/gi)) {
    for (const f of m[0].matchAll(/family=([A-Za-z0-9+%]+)/gi)) {
      let nomeFonte;
      try { nomeFonte = decodeURIComponent(f[1]); } catch { continue; }
      nomeFonte = nomeFonte.replace(/\+/g, " ").replace(/[^A-Za-z0-9 ]/g, "").trim().slice(0, 40);
      if (nomeFonte && !/icon|symbol|awesome|emoji/i.test(nomeFonte)) { fonte = nomeFonte; break; }
    }
    if (fonte) break;
  }

  if (!nome && !preco) return null;
  return {
    nome: nome || null,
    preco,
    imagem,
    qtdImagens: new Set([].concat(ld?.image || []).map((x) => (typeof x === "object" ? x?.url : x)).filter(Boolean)).size,
    loja: loja || null,
    dominio,
    marca: limpa(decodeEnt(typeof ld?.brand === "object" ? ld.brand?.name : ld?.brand), 40) || null,
    cor: corValida(meta(html, "theme-color")),
    fonte,
    fontePreco: ofertaPreco != null ? "dados estruturados" : null,
  };
}
