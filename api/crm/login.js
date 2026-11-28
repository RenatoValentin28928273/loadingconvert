// POST /api/crm/login {senha} · DELETE /api/crm/login (sair) · GET /api/crm/login (checa sessão)
import { senhaConfere, criarSessao, encerrarSessao, autenticado } from "../../lib/auth.js";

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method === "GET") return res.status(200).json({ logado: autenticado(req) });
  if (req.method === "DELETE") {
    encerrarSessao(res);
    return res.status(200).json({ ok: true });
  }
  if (req.method !== "POST") return res.status(405).json({ erro: "Método não permitido." });

  if (!process.env.CRM_SENHA) return res.status(503).json({ erro: "Defina CRM_SENHA nas variáveis da Vercel." });
  // Pequeno atraso para dificultar tentativas em sequência
  await new Promise((r) => setTimeout(r, 600));
  if (!senhaConfere(req.body?.senha)) return res.status(401).json({ erro: "Senha incorreta." });
  criarSessao(res);
  return res.status(200).json({ ok: true });
}
