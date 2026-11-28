// GET /api/crm/leads → lista para o kanban + resumo
import { sql, garantirTabelas, temBanco } from "../../lib/db.js";
import { exigirLogin } from "../../lib/auth.js";

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "GET") return res.status(405).json({ erro: "Use GET." });
  if (!exigirLogin(req, res)) return;
  if (!temBanco) return res.status(503).json({ erro: "Banco de dados não conectado ao projeto." });

  await garantirTabelas();
  const leads = await sql`
    SELECT l.id, l.criado_em, l.atualizado_em, l.nome, l.email, l.whatsapp, l.faturamento, l.url,
           l.nota, l.top3, l.status, l.valor, (l.ia IS NOT NULL) AS tem_ia,
           (SELECT count(*)::int FROM notas n WHERE n.lead_id = l.id) AS qtd_notas
    FROM leads l
    ORDER BY l.criado_em DESC
    LIMIT 2000`;
  return res.status(200).json({ leads });
}
