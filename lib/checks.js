// Checagens de CRO para páginas de produto de e-commerce brasileiro.
// Recebe o HTML da página e o resultado do PageSpeed; devolve checks, notas por categoria e nota geral.

export const CATEGORIAS = {
  velocidade: { nome: "Velocidade", peso: 25 },
  oferta: { nome: "Oferta e preço", peso: 20 },
  confianca: { nome: "Confiança", peso: 20 },
  entrega: { nome: "Frete e entrega", peso: 15 },
  conteudo: { nome: "Conteúdo e SEO", peso: 10 },
  mobile: { nome: "Mobile e técnico", peso: 10 },
};

function textoVisivel(html) {
  return html
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<noscript[\s\S]*?<\/noscript>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/\s+/g, " ")
    .trim();
}

const tem = (re, s) => re.test(s);

function tagConteudo(html, tag) {
  const m = html.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)</${tag}>`, "i"));
  return m ? textoVisivel(m[1]) : "";
}

function metaContent(html, name) {
  const re = new RegExp(`<meta[^>]+(?:name|property)=["']${name}["'][^>]*>`, "i");
  const tag = html.match(re)?.[0];
  return tag?.match(/content=["']([^"']*)["']/i)?.[1]?.trim() || "";
}

export function extrairPagina(html) {
  const texto = textoVisivel(html);
  const h1s = [...html.matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/gi)].map((m) => textoVisivel(m[1])).filter(Boolean);
  const imgs = [...html.matchAll(/<img\b[^>]*>/gi)].map((m) => m[0]);
  const comAlt = imgs.filter((i) => /\balt=["'][^"']{3,}["']/i.test(i)).length;
  return {
    texto,
    textoLower: texto.toLowerCase(),
    htmlLower: html.toLowerCase(),
    title: tagConteudo(html, "title"),
    metaDescription: metaContent(html, "description"),
    h1s,
    totalImagens: imgs.length,
    imagensComAlt: comAlt,
    palavras: texto ? texto.split(" ").length : 0,
  };
}

// Cada check: ok = true | false | null (não foi possível verificar)
export function rodarChecks(pagina, psi, url) {
  const t = pagina.textoLower;
  const h = pagina.htmlLower;
  const lh = psi?.lighthouseResult;
  const audit = (id) => lh?.audits?.[id];
  const num = (id) => audit(id)?.numericValue;
  const score = (cat) => lh?.categories?.[cat]?.score;
  const semHtml = pagina.palavras < 80; // página renderizada só via JavaScript ou bloqueada

  const c = (id, cat, peso, label, ok, dica) => ({ id, cat, peso, label, ok, dica });
  const sh = (v) => (semHtml ? null : v); // só confia em checks de texto quando há HTML

  const lcp = num("largest-contentful-paint");
  const cls = num("cumulative-layout-shift");
  const tbt = num("total-blocking-time");
  const bytes = num("total-byte-weight");
  const perf = score("performance");

  return [
    // Velocidade
    c("perf", "velocidade", 3, "Nota de performance no celular (Google)", perf == null ? null : perf >= 0.5,
      "Comprima imagens (WebP), remova apps que não usa e adie scripts de terceiros."),
    c("lcp", "velocidade", 3, "Conteúdo principal aparece em até 2,5 s (LCP)", lcp == null ? null : lcp <= 2500,
      "A primeira imagem do produto deve ser leve e carregar com prioridade. Evite vídeo ou carrossel pesado no topo."),
    c("cls", "velocidade", 2, "Página não “pula” enquanto carrega (CLS)", cls == null ? null : cls <= 0.1,
      "Defina largura e altura das imagens e reserve espaço para banners e pop-ups."),
    c("tbt", "velocidade", 2, "Página responde rápido ao toque (TBT)", tbt == null ? null : tbt <= 300,
      "Excesso de JavaScript trava a página. Revise apps, pixels e chats instalados."),
    c("peso", "velocidade", 1, "Página com menos de 3 MB", bytes == null ? null : bytes <= 3_000_000,
      "Reduza o peso total: imagens otimizadas, fontes limitadas e menos scripts."),

    // Oferta e preço
    c("preco", "oferta", 3, "Preço visível na página", sh(tem(/r\$\s?\d/, t)),
      "O preço precisa aparecer perto do título, sem o cliente rolar a página."),
    c("parcelas", "oferta", 2, "Parcelamento visível", sh(tem(/\d{1,2}\s?x\s?(de\s)?r?\$?|sem juros|parcel/, t)),
      "Mostre “até 10x de R$ X sem juros” logo abaixo do preço."),
    c("pix", "oferta", 2, "Pagamento via Pix mencionado", sh(tem(/\bpix\b/, t)),
      "Destaque o Pix e, se possível, um desconto exclusivo (ex.: 5% no Pix)."),
    c("botao", "oferta", 3, "Botão de compra claro", sh(tem(/comprar|adicionar (ao|à) (carrinho|sacola)|add to cart|compre agora/, t)),
      "Use um botão único, grande e com contraste: “Comprar agora” ou “Adicionar ao carrinho”."),

    // Confiança
    c("avaliacoes", "confianca", 3, "Avaliações de clientes",
      semHtml && !/aggregaterating/.test(h) ? null : tem(/avalia[çc][õo]es|avalia[çc][ãa]o|reviews?\b|estrelas|aggregaterating/, t + h),
      "Mostre nota média e número de avaliações perto do preço, com fotos de clientes."),
    c("troca", "confianca", 2, "Política de troca ou garantia visível", sh(tem(/troca|devolu[çc][ãa]o|garantia|reembolso/, t)),
      "Escreva em uma frase: “Troca grátis em até 30 dias”. Perto do botão de compra."),
    c("seguranca", "confianca", 1, "Selos de compra segura", sh(tem(/compra segura|site seguro|ambiente seguro|selo|reclame aqui|ssl/, t)),
      "Selos de site seguro e Reclame Aqui reduzem o medo de golpe."),
    c("cnpj", "confianca", 1, "CNPJ visível", sh(tem(/\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}/, t)),
      "Coloque razão social e CNPJ no rodapé. No Brasil isso pesa muito na confiança."),
    c("https", "confianca", 1, "Site com HTTPS", url.startsWith("https://"), "Ative o certificado SSL (HTTPS)."),

    // Frete e entrega
    c("cep", "entrega", 3, "Cálculo de frete por CEP na página", sh(tem(/\bcep\b|calcular frete|calcule o frete|simular frete/, t)),
      "Adicione o campo de CEP na página de produto. Surpresa no frete é a maior causa de carrinho abandonado."),
    c("prazo", "entrega", 2, "Prazo de entrega informado", sh(tem(/prazo|dias [úu]teis|entrega em|receba em|chega em/, t)),
      "Informe o prazo estimado (“Receba em até 5 dias úteis”)."),
    c("frete", "entrega", 1, "Condição de frete comunicada", sh(tem(/frete gr[áa]tis|frete/, t)),
      "Se houver frete grátis acima de um valor, deixe isso claro no topo e na página."),

    // Conteúdo e SEO
    c("title", "conteudo", 1, "Título da aba (title) com 30 a 65 caracteres",
      pagina.title ? pagina.title.length >= 30 && pagina.title.length <= 65 : false,
      "Escreva um title com produto + benefício + marca, entre 30 e 65 caracteres."),
    c("metadesc", "conteudo", 1, "Meta description preenchida", !!pagina.metaDescription,
      "Escreva uma descrição de até 155 caracteres com o principal benefício e uma chamada."),
    c("h1", "conteudo", 1, "Um único título principal (H1)", sh(pagina.h1s.length === 1),
      "A página deve ter um H1 só, com o nome ou a promessa do produto."),
    c("descricao", "conteudo", 2, "Descrição completa do produto", sh(pagina.palavras >= 300),
      "Explique benefícios, modo de uso, medidas e para quem é. Texto curto deixa dúvidas sem resposta."),
    c("faq", "conteudo", 2, "Perguntas frequentes na página", sh(tem(/perguntas frequentes|d[úu]vidas frequentes|\bfaq\b|d[úu]vidas/, t)),
      "Responda na página as perguntas que mais chegam no WhatsApp e no SAC."),
    c("alt", "conteudo", 1, "Imagens com texto alternativo",
      pagina.totalImagens ? pagina.imagensComAlt / pagina.totalImagens >= 0.7 : null,
      "Descreva as imagens no atributo alt. Ajuda acessibilidade e Google Imagens."),

    // Mobile e técnico
    c("viewport", "mobile", 2, "Página adaptada ao celular", semHtml ? null : /name=["']viewport["']/.test(h),
      "Configure a meta tag viewport para o layout responsivo."),
    c("schema", "mobile", 2, "Dados estruturados de produto (Schema)", semHtml ? null : /"@type"\s*:\s*"product"/.test(h),
      "Adicione JSON-LD do tipo Product com preço, estoque e avaliações para aparecer melhor no Google."),
    c("whatsapp", "mobile", 1, "Atendimento por WhatsApp acessível", semHtml ? null : /wa\.me|api\.whatsapp|whatsapp/.test(h),
      "Um botão de WhatsApp tira dúvidas na hora da compra."),
    c("acess", "mobile", 1, "Acessibilidade (Google) acima de 80", score("accessibility") == null ? null : score("accessibility") >= 0.8,
      "Melhore contraste, tamanho de fonte e rótulos de botões."),
    c("seo", "mobile", 1, "SEO técnico (Google) acima de 80", score("seo") == null ? null : score("seo") >= 0.8,
      "Revise title, meta description, links rastreáveis e indexação."),
  ];
}

export function pontuar(checks) {
  const categorias = {};
  let somaPesos = 0;
  let somaNotas = 0;
  for (const [id, cfg] of Object.entries(CATEGORIAS)) {
    const itens = checks.filter((k) => k.cat === id && k.ok !== null);
    const total = itens.reduce((s, k) => s + k.peso, 0);
    const feitos = itens.filter((k) => k.ok).reduce((s, k) => s + k.peso, 0);
    const nota = total ? Math.round((feitos / total) * 100) : null;
    categorias[id] = { nome: cfg.nome, nota, verificados: itens.length };
    if (nota !== null) {
      somaPesos += cfg.peso;
      somaNotas += nota * cfg.peso;
    }
  }
  const geral = somaPesos ? Math.round(somaNotas / somaPesos) : null;
  const vazamentos = checks
    .filter((k) => k.ok === false)
    .sort((a, b) => b.peso * CATEGORIAS[b.cat].peso - a.peso * CATEGORIAS[a.cat].peso);
  return { geral, categorias, vazamentos };
}
