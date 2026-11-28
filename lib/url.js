// Validação de URL enviada pelo usuário (evita acesso a endereços internos).
export function validarUrl(entrada) {
  let s = String(entrada || "").trim();
  if (!s) throw new Error("Informe a URL da página.");
  if (!/^https?:\/\//i.test(s)) s = "https://" + s;
  let u;
  try {
    u = new URL(s);
  } catch {
    throw new Error("URL inválida.");
  }
  if (!["http:", "https:"].includes(u.protocol)) throw new Error("Use um endereço http ou https.");
  const host = u.hostname.toLowerCase();
  const privado =
    host === "localhost" ||
    host.endsWith(".local") ||
    host.endsWith(".internal") ||
    /^(127\.|10\.|192\.168\.|169\.254\.|0\.)/.test(host) ||
    /^172\.(1[6-9]|2\d|3[01])\./.test(host) ||
    host.includes(":") || // IPv6 literal
    !host.includes(".");
  if (privado) throw new Error("Endereço não permitido.");
  u.hash = "";
  return u.toString();
}
