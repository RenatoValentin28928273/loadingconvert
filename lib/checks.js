// Checagens de CRO para páginas de produto de e-commerce brasileiro.
import { precoNoTexto } from "./produto.js";
// Recebe o HTML da página e o resultado do PageSpeed; devolve checks, notas por categoria e nota geral.

import { CATEGORIAS } from "./checklist.js";
export { CATEGORIAS };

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

// Conteúdo que o cliente vê mas não está no texto: selos e bandeiras em imagem (alt), botões (aria-label, value) e links
function conteudoExtra(html) {
  const itens = new Map();
  const add = (tipo, v) => {
    const t = textoVisivel(String(v || "")).slice(0, 120);
    if (t.length > 2 && !itens.has(t.toLowerCase())) itens.set(t.toLowerCase(), { tipo, texto: t });
  };
  for (const m of html.matchAll(/<img\b[^>]*?\balt=(?:"([^"]*)"|'([^']*)')/gi)) add("imagem", m[1] ?? m[2]);
  for (const m of html.matchAll(/<(?:button|a|input)\b[^>]*?\b(?:aria-label|title|value)=(?:"([^"]*)"|'([^']*)')/gi)) add("botão", m[1] ?? m[2]);
  for (const m of html.matchAll(/<a\b[^>]*?\bhref=(?:"([^"#?]*)|'([^'#?]*))/gi)) {
    const href = m[1] ?? m[2];
    if (/^(https?:)?\//i.test(href)) add("link", href.replace(/^(https?:)?\/\/[^/]+/i, "").split("/").filter(Boolean).pop()?.replace(/[-_]+/g, " "));
  }
  return [...itens.values()];
}

export function extrairPagina(html) {
  const texto = textoVisivel(html);
  const h1s = [...html.matchAll(/<h1[^>]*>([\s\S]*?)<\/h1>/gi)].map((m) => textoVisivel(m[1])).filter(Boolean);
  const imgs = [...html.matchAll(/<img\b[^>]*>/gi)].map((m) => m[0]);
  const comAlt = imgs.filter((i) => /\balt=["'][^"']{3,}["']/i.test(i)).length;
  return {
    texto,
    textoLower: texto.toLowerCase(),
    extras: conteudoExtra(html),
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
// problema = por que isso custa vendas · evidencia = o que encontramos nesta página · dica = o que fazer
export function rodarChecks(pagina, psi, url) {
  const t = pagina.textoLower;
  const h = pagina.htmlLower;
  const texto = pagina.texto;
  const lh = psi?.lighthouseResult;
  const audit = (id) => lh?.audits?.[id];
  const num = (id) => audit(id)?.numericValue;
  const score = (cat) => lh?.categories?.[cat]?.score;
  const semHtml = pagina.palavras < 80; // página renderizada só via JavaScript ou bloqueada
  const SEM_HTML = "Não conseguimos ler o texto desta página: ela é montada por JavaScript ou bloqueou a leitura automática.";
  const SEM_PSI = "O Google PageSpeed não respondeu nesta análise.";

  const c = (id, cat, peso, label, ok, dica, problema, evidencia) => ({ id, cat, peso, label, ok, dica, problema, evidencia });
  const sh = (v) => (semHtml ? null : v); // só confia em checks de texto quando há HTML

  // Trecho do texto da página em volta do que foi encontrado
  const trecho = (re) => {
    const r = new RegExp(re.source, "i");
    const m = r.exec(texto);
    if (!m) return null;
    const ini = Math.max(0, m.index - 35);
    const fim = Math.min(texto.length, m.index + m[0].length + 45);
    return (ini > 0 ? "…" : "") + texto.slice(ini, fim).trim() + (fim < texto.length ? "…" : "");
  };
  const trechoEm = (indice, tam) => {
    const ini = Math.max(0, indice - 35);
    const fim = Math.min(texto.length, indice + tam + 45);
    return (ini > 0 ? "…" : "") + texto.slice(ini, fim).trim() + (fim < texto.length ? "…" : "");
  };
  const precoTxt = precoNoTexto(texto);
  // Evidência para checks de texto: mostra o trecho encontrado ou diz o que procuramos
  const extra = (re) => pagina.extras.find((x) => new RegExp(re.source, "i").test(x.texto));
  const ev = (re, procurado) => {
    if (semHtml) return SEM_HTML;
    const tr = trecho(re);
    if (tr) return `Encontramos na página: “${tr}”`;
    const ex = extra(re);
    return ex
      ? `Encontramos em ${ex.tipo}: “${ex.texto}”. Se puder, escreva também em texto, perto do botão de compra.`
      : `Não encontramos ${procurado} no texto, nas imagens ou nos links da página.`;
  };
  const s1 = (ms) => `${(ms / 1000).toFixed(1).replace(".", ",")} s`;
  const tam = (b) => (b >= 1_000_000 ? `${(b / 1_048_576).toFixed(1).replace(".", ",")} MB` : `${Math.round(b / 1024)} KB`);

  const lcp = num("largest-contentful-paint");
  const cls = num("cumulative-layout-shift");
  const tbt = num("total-blocking-time");
  const bytes = num("total-byte-weight");
  const perf = score("performance");
  const acess = score("accessibility");
  const seo = score("seo");

  // Pontos que costumam aparecer como selo, bandeira, botão ou link
  const EM_EXTRAS = new Set(["pix", "botao", "troca", "seguranca", "prazo", "frete", "faq", "parcelas"]);
  const RE = {
    preco: /r\$\s?\d[\d.,]*/,
    parcelas: /\d{1,2}\s?x\s?(de\s)?r?\$?|sem juros|parcel/,
    pix: /\bpix\b/,
    botao: /adicionar (ao|à) (carrinho|sacola)|compre agora|comprar agora|add to cart|(?<!come[çc]ar a |continuar a? ?)\bcomprar\b/,
    avaliacoes: /avalia[çc][õo]es|avalia[çc][ãa]o|reviews?\b|estrelas/,
    troca: /troca|devolu[çc][ãa]o|garantia|reembolso/,
    seguranca: /compra (100% )?segura|site (seguro|blindado)|ambiente seguro|selos? de seguran|reclame ?aqui|google safe|loja confi[áa]vel|\bssl\b/,
    cnpj: /\d{2}\.\d{3}\.\d{3}\/\d{4}-\d{2}/,
    // Chamada para calcular o frete. Só citar o CEP ("calculado no checkout a partir do seu CEP") não conta.
    cep: /calcul(e|ar|o) (o |seu )?frete|simul(e|ar) (o |seu )?frete|consult(e|ar) (o |seu )?frete|(digite|informe|insira|coloque) (o |seu )?cep/,
    // Prazo concreto: dias, horas, data, hoje ou amanhã. "Prazo de entrega" sem número não conta.
    prazo: new RegExp([
      String.raw`(receb|cheg|entreg|envio|enviamos|enviado|despach|postag|prazo (estimado )?(de|para) (a )?(entrega|envio|chegada))[^.;!?]{0,40}?\b\d{1,2}(\s*(a|e|-|–|até)\s*\d{1,2})?\s*(dias?( [úu]teis| corridos)?|h\b|horas)`,
      String.raw`\b\d{1,2}(\s*(a|e|-|–|até)\s*\d{1,2})?\s*dias?( [úu]teis| corridos)?\s+(para|de|até a)\s+(a\s+)?(entrega|chegar|receber|recebimento)`,
      String.raw`(receb|cheg|entreg)[a-zãáéíóúç]*\s+(em|at[ée]|entre|no dia|dia)\s+(o dia\s+)?\d{1,2}(\s*(e|a|-)\s*\d{1,2})?(\/\d{1,2}| de [a-zç]{3,})`,
      String.raw`(receb|cheg|entreg)[a-zãáéíóúç]*\s+(ainda\s+)?(hoje|amanh[ãa])`,
    ].join("|")),
    frete: /frete gr[áa]tis|frete/,
    faq: /perguntas frequentes|d[úu]vidas frequentes|\bfaq\b|d[úu]vidas/,
  };
  const tem = (k) => RE[k].test(t) || (EM_EXTRAS.has(k) && !!extra(RE[k]));

  // CEP: só conta calculadora de verdade (campo de CEP, chamada para calcular o frete ou widget de frete).
  const campoCep = /<input\b[^>]*\b(?:name|id|placeholder|aria-label|autocomplete)=["'][^"']*(?:\bcep\b|zip|postal)[^"']*["']/.test(h);
  const widgetFrete = /shipping[-_ ]?calculator|calculadora[-_ ]?(?:de[-_ ])?frete|simulador[-_ ]?(?:de[-_ ])?frete|shipping[-_]simulator|calcul[ao][-_]?(?:de[-_])?frete|estimate[-_]shipping/.exec(h);
  const cepTexto = tem("cep");
  const cepOk = semHtml && !campoCep && !widgetFrete ? null : campoCep || !!widgetFrete || cepTexto;
  const cepEv = semHtml && !campoCep && !widgetFrete ? SEM_HTML
    : campoCep ? "Encontramos um campo de CEP para o cliente calcular o frete na página."
    : widgetFrete ? `Encontramos uma calculadora de frete na página (“${widgetFrete[0]}”).`
    : cepTexto ? ev(RE.cep, "")
    : /\bcep\b/.test(t) ? `A página só cita o CEP (“${trecho(/\bcep\b/)}”), mas não tem campo para o cliente calcular o frete antes do checkout.`
    : "Não encontramos um campo de CEP ou “calcular frete” no texto, nas imagens ou nos links da página.";

  // Prazo: precisa de prazo concreto e não pode ser prazo de troca ou devolução ("7 dias após o recebimento").
  const NAO_E_ENTREGA = /troc|devolu|devolv|arrepend|desist|reembols/;
  const achaPrazo = (s) => {
    const re = new RegExp(RE.prazo.source, "g");
    for (const m of s.matchAll(re)) {
      const ctx = s.slice(Math.max(0, m.index - 30), m.index + m[0].length + 30);
      if (!NAO_E_ENTREGA.test(ctx)) return m;
    }
    return null;
  };
  const prazoTexto = achaPrazo(t);
  const prazoExtra = prazoTexto ? null : pagina.extras.find((x) => achaPrazo(x.texto.toLowerCase()));
  const prazoOk = semHtml ? null : !!(prazoTexto || prazoExtra);
  const prazoEv = semHtml ? SEM_HTML
    : prazoTexto ? `Encontramos na página: “${trechoEm(prazoTexto.index, prazoTexto[0].length)}”`
    : prazoExtra ? `Encontramos em ${prazoExtra.tipo}: “${prazoExtra.texto}”. Se puder, escreva também em texto, perto do botão de compra.`
    : /prazo|entrega/.test(t) ? `A página fala em entrega ou prazo (“${trecho(/prazo de entrega|prazo|entrega/)}”), mas não diz em quantos dias ou até quando o pedido chega.`
    : "Não encontramos prazo de entrega (como “receba em até 5 dias úteis”) no texto, nas imagens ou nos links da página.";

  const temRating = /aggregaterating/.test(h);
  const avalOk = semHtml && !temRating ? null : tem("avaliacoes") || temRating;
  const avalEv = semHtml && !temRating ? SEM_HTML
    : trecho(RE.avaliacoes) ? `Encontramos na página: “${trecho(RE.avaliacoes)}”`
    : temRating ? "A página tem dados estruturados de avaliação (aggregateRating), mas elas não aparecem no texto visível."
    : "Não encontramos avaliações, notas ou estrelas no texto da página.";

  const tituloLen = pagina.title.length;
  const temViewport = /name=["']viewport["']/.test(h);
  const temSchema = /"@type"\s*:\s*"product"/.test(h);
  const temWhats = /wa\.me|api\.whatsapp|whatsapp/.test(h);

  return [
    // Velocidade
    c("perf", "velocidade", 3, "Nota de performance no celular (Google)", perf == null ? null : perf >= 0.5,
      "Comprima imagens (WebP), remova apps que não usa e adie scripts de terceiros.",
      "Página lenta no celular faz parte dos visitantes que vêm do anúncio desistir antes de ver o produto.",
      perf == null ? SEM_PSI : `Nota ${Math.round(perf * 100)}/100 no PageSpeed do Google, simulando um celular em 4G. Abaixo de 50 é considerado ruim; a partir de 90, bom.`),
    c("lcp", "velocidade", 3, "Conteúdo principal aparece em até 2,5 s (LCP)", lcp == null ? null : lcp <= 2500,
      "A primeira imagem do produto deve ser leve e carregar com prioridade. Evite vídeo ou carrossel pesado no topo.",
      "Enquanto o conteúdo principal não aparece, o cliente olha uma tela incompleta e tende a voltar para o anúncio.",
      lcp == null ? SEM_PSI : `O maior elemento da tela apareceu em ${s1(lcp)} no celular. O Google considera bom até 2,5 s.`),
    c("cls", "velocidade", 2, "Página não “pula” enquanto carrega (CLS)", cls == null ? null : cls <= 0.1,
      "Defina largura e altura das imagens e reserve espaço para banners e pop-ups.",
      "Quando os elementos mudam de lugar durante o carregamento, o cliente toca no lugar errado e perde a confiança.",
      cls == null ? SEM_PSI : `Índice de instabilidade de ${cls < 0.0005 ? "0" : cls.toFixed(cls < 0.01 ? 3 : 2).replace(".", ",")}. O Google considera bom até 0,1.`),
    c("tbt", "velocidade", 2, "Página responde rápido ao toque (TBT)", tbt == null ? null : tbt <= 300,
      "Excesso de JavaScript trava a página. Revise apps, pixels e chats instalados.",
      "Com JavaScript demais, a página demora a responder ao toque e parece travada.",
      tbt == null ? SEM_PSI : `A página ficou travada por ${Math.round(tbt).toLocaleString("pt-BR")} ms durante o carregamento. O ideal é até 300 ms.`),
    c("peso", "velocidade", 1, "Página com menos de 3 MB", bytes == null ? null : bytes <= 3_000_000,
      "Reduza o peso total: imagens otimizadas, fontes limitadas e menos scripts.",
      "Página pesada demora mais no 4G e consome o plano de dados do cliente.",
      bytes == null ? SEM_PSI : `A página tem ${tam(bytes)} no total. Acima de 3 MB é considerado pesado.`),

    // Oferta e preço
    c("preco", "oferta", 3, "Preço visível na página", sh(!!precoTxt),
      "O preço precisa aparecer perto do título, sem o cliente rolar a página.",
      "Sem o preço à vista, o cliente precisa procurar ou desiste antes de considerar a compra.",
      semHtml ? SEM_HTML
        : precoTxt ? `Encontramos o preço na página: “${trechoEm(precoTxt.indice, precoTxt.trecho.length)}”`
        : tem("preco") ? `Só encontramos valores ligados a frete ou promoção, não o preço do produto: “${trecho(RE.preco)}”`
        : "Não encontramos nenhum valor em R$ no texto da página."),
    c("parcelas", "oferta", 2, "Parcelamento visível", sh(tem("parcelas")),
      "Mostre “até 10x de R$ X sem juros” logo abaixo do preço.",
      "No Brasil, o valor da parcela pesa na decisão. Sem ele, o cliente compara só o preço cheio.",
      ev(RE.parcelas, "menção a parcelamento (como “10x” ou “sem juros”)")),
    c("pix", "oferta", 2, "Pagamento via Pix mencionado", sh(tem("pix")),
      "Destaque o Pix e, se possível, um desconto exclusivo (ex.: 5% no Pix).",
      "Muitos clientes preferem pagar no Pix. Se ele não aparece, o cliente não sabe se pode pagar assim nem se há desconto.",
      ev(RE.pix, "a palavra “Pix”")),
    c("botao", "oferta", 3, "Botão de compra claro", sh(tem("botao")),
      "Use um botão único, grande e com contraste: “Comprar agora” ou “Adicionar ao carrinho”.",
      "Se o botão de compra não é claro, o cliente não sabe qual é o próximo passo.",
      ev(RE.botao, "um botão com “Comprar” ou “Adicionar ao carrinho”")),

    // Confiança
    c("avaliacoes", "confianca", 3, "Avaliações de clientes", avalOk,
      "Mostre nota média e número de avaliações perto do preço, com fotos de clientes.",
      "Sem avaliações, o cliente não tem a opinião de outros compradores para confiar no produto.",
      avalEv),
    c("troca", "confianca", 2, "Política de troca ou garantia visível", sh(tem("troca")),
      "Escreva em uma frase: “Troca grátis em até 30 dias”. Perto do botão de compra.",
      "O medo de não conseguir trocar trava a compra online. Sem a política à vista, o cliente hesita.",
      ev(RE.troca, "menção a troca, devolução ou garantia")),
    c("seguranca", "confianca", 1, "Selos de compra segura", sh(tem("seguranca")),
      "Selos de site seguro e Reclame Aqui reduzem o medo de golpe.",
      "Loja que o cliente não conhece desperta medo de golpe. Selos de segurança e reputação reduzem essa desconfiança.",
      ev(RE.seguranca, "selos ou menções a compra segura ou Reclame Aqui")),
    c("cnpj", "confianca", 1, "CNPJ visível", sh(tem("cnpj")),
      "Coloque razão social e CNPJ no rodapé. No Brasil isso pesa muito na confiança.",
      "O CNPJ mostra que existe uma empresa real por trás da loja, e o comprador brasileiro procura isso.",
      ev(RE.cnpj, "um número de CNPJ")),
    c("https", "confianca", 1, "Site com HTTPS", url.startsWith("https://"),
      "Ative o certificado SSL (HTTPS).",
      "Sem HTTPS, o navegador marca o site como “não seguro”.",
      url.startsWith("https://") ? "A página abre em endereço seguro (https://)." : "A página abre em endereço sem segurança (http://)."),

    // Frete e entrega
    c("cep", "entrega", 3, "Cálculo de frete por CEP na página", cepOk,
      "Adicione o campo de CEP na página de produto. Surpresa no frete é a maior causa de carrinho abandonado.",
      "Quando o frete só aparece no checkout, a surpresa faz o cliente abandonar o carrinho.",
      cepEv),
    c("prazo", "entrega", 2, "Prazo de entrega informado", prazoOk,
      "Informe o prazo estimado (“Receba em até 5 dias úteis”).",
      "Sem saber quando o produto chega, o cliente adia a compra ou procura uma loja que informe.",
      prazoEv),
    c("frete", "entrega", 1, "Condição de frete comunicada", sh(tem("frete")),
      "Se houver frete grátis acima de um valor, deixe isso claro no topo e na página.",
      "Uma condição de frete clara, como frete grátis acima de um valor, incentiva a compra e aumenta o carrinho.",
      ev(RE.frete, "nenhuma menção a frete")),

    // Conteúdo e SEO
    c("title", "conteudo", 1, "Título da aba (title) com 30 a 65 caracteres",
      pagina.title ? tituloLen >= 30 && tituloLen <= 65 : false,
      "Escreva um title com produto + benefício + marca, entre 30 e 65 caracteres.",
      "O title aparece no Google e na aba do navegador. Curto ou longo demais, ele perde cliques na busca.",
      pagina.title ? `O title tem ${tituloLen} caracteres: “${pagina.title.slice(0, 90)}${tituloLen > 90 ? "…" : ""}”` : "A página não tem title."),
    c("metadesc", "conteudo", 1, "Meta description preenchida", !!pagina.metaDescription,
      "Escreva uma descrição de até 155 caracteres com o principal benefício e uma chamada.",
      "Sem meta description, o Google escolhe um trecho qualquer da página para mostrar nos resultados.",
      pagina.metaDescription ? `Meta description encontrada (${pagina.metaDescription.length} caracteres): “${pagina.metaDescription.slice(0, 110)}${pagina.metaDescription.length > 110 ? "…" : ""}”` : "A meta description está vazia ou não existe."),
    c("h1", "conteudo", 1, "Um único título principal (H1)", sh(pagina.h1s.length === 1),
      "A página deve ter um H1 só, com o nome ou a promessa do produto.",
      "O título principal (H1) diz ao cliente e ao Google do que se trata a página. Nenhum ou vários H1 confundem os dois.",
      semHtml ? SEM_HTML : pagina.h1s.length === 0 ? "Não encontramos nenhum H1 na página."
        : `Encontramos ${pagina.h1s.length} H1: ${pagina.h1s.slice(0, 3).map((x) => `“${x.slice(0, 60)}”`).join(", ")}${pagina.h1s.length > 3 ? "…" : ""}`),
    c("descricao", "conteudo", 2, "Descrição completa do produto", sh(pagina.palavras >= 300),
      "Explique benefícios, modo de uso, medidas e para quem é. Texto curto deixa dúvidas sem resposta.",
      "Descrição curta deixa dúvidas sem resposta, e dúvida sem resposta vira abandono ou mensagem no SAC.",
      semHtml ? SEM_HTML : `A página tem cerca de ${pagina.palavras.toLocaleString("pt-BR")} palavras de texto no total (consideramos completo a partir de 300).`),
    c("faq", "conteudo", 2, "Perguntas frequentes na página", sh(tem("faq")),
      "Responda na página as perguntas que mais chegam no WhatsApp e no SAC.",
      "As mesmas perguntas chegam no WhatsApp todo dia. Sem as respostas na página, parte dos clientes desiste antes de perguntar.",
      ev(RE.faq, "uma seção de perguntas frequentes ou dúvidas")),
    c("alt", "conteudo", 1, "Imagens com texto alternativo",
      pagina.totalImagens ? pagina.imagensComAlt / pagina.totalImagens >= 0.7 : null,
      "Descreva as imagens no atributo alt. Ajuda acessibilidade e Google Imagens.",
      "Imagens sem texto alternativo ficam invisíveis para leitores de tela e para o Google Imagens.",
      pagina.totalImagens ? `${pagina.imagensComAlt} de ${pagina.totalImagens} imagens têm texto alternativo (o mínimo recomendado é 70%).` : "Não encontramos imagens no HTML da página."),

    // Mobile e técnico
    c("viewport", "mobile", 2, "Página adaptada ao celular", semHtml ? null : temViewport,
      "Configure a meta tag viewport para o layout responsivo.",
      "Sem a configuração de viewport, a página pode abrir miniaturizada no celular.",
      semHtml ? SEM_HTML : temViewport ? "A página tem a configuração de viewport para celular." : "Não encontramos a meta tag viewport no HTML."),
    c("schema", "mobile", 2, "Dados estruturados de produto (Schema)", semHtml ? null : temSchema,
      "Adicione JSON-LD do tipo Product com preço, estoque e avaliações para aparecer melhor no Google.",
      "Sem dados estruturados de produto, o Google não mostra preço, estoque e estrelas nos resultados de busca.",
      semHtml ? SEM_HTML : temSchema ? "Encontramos dados estruturados do tipo Product (JSON-LD) no HTML." : "Não encontramos dados estruturados do tipo Product no HTML."),
    c("whatsapp", "mobile", 1, "Atendimento por WhatsApp acessível", semHtml ? null : temWhats,
      "Um botão de WhatsApp tira dúvidas na hora da compra.",
      "Na hora da dúvida, o cliente quer perguntar rápido. Sem WhatsApp à vista, ele pode sair da loja.",
      semHtml ? SEM_HTML : temWhats ? "Encontramos um link ou botão de WhatsApp na página." : "Não encontramos link ou botão de WhatsApp no HTML."),
    c("acess", "mobile", 1, "Acessibilidade (Google) acima de 80", acess == null ? null : acess >= 0.8,
      "Melhore contraste, tamanho de fonte e rótulos de botões.",
      "Contraste fraco, fonte pequena e botões sem rótulo dificultam a compra para parte dos clientes.",
      acess == null ? SEM_PSI : `Nota ${Math.round(acess * 100)}/100 de acessibilidade no Google.`),
    c("seo", "mobile", 1, "SEO técnico (Google) acima de 80", seo == null ? null : seo >= 0.8,
      "Revise title, meta description, links rastreáveis e indexação.",
      "Problemas técnicos de SEO reduzem as chances de a página aparecer bem no Google.",
      seo == null ? SEM_PSI : `Nota ${Math.round(seo * 100)}/100 de SEO técnico no Google.`),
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
    const todos = checks.filter((k) => k.cat === id);
    categorias[id] = { nome: cfg.nome, nota, verificados: itens.length, total: todos.length };
    if (nota !== null) {
      somaPesos += cfg.peso;
      somaNotas += nota * cfg.peso;
    }
  }
  const geral = somaPesos ? Math.round(somaNotas / somaPesos) : null;
  const vazamentos = checks
    .filter((k) => k.ok === false)
    .sort((a, b) => b.peso * (CATEGORIAS[b.cat]?.peso || 1) - a.peso * (CATEGORIAS[a.cat]?.peso || 1));
  return { geral, categorias, vazamentos };
}
