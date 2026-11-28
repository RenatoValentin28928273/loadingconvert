// GET /api/crm/limpeza — chamada 1x por dia pelo Cron da Vercel (ver vercel.json).
// Apaga leads sem nenhuma movimentação há mais de 24 meses (Política de Privacidade, item 7).
// Leads com status "cliente" são mantidos (relacionamento comercial ativo / obrigações legais).
// Protegida por CRON_SECRET: a Vercel envia "Authorization: Bearer <CRON_SECRET>" automaticamente.
import { timingSafeEqual } from "node:crypto";
import { sql, temBanco, garantirTabelas } from "../../lib/db.js";
import { autenticado } from "../../lib/auth.js";

const MESES = 24;

function cronAutorizado(req) {
  const segredo = process.env.CRON_SECRET;
  if (!segredo) return false;
  const a = Buffer.from(String(req.headers.authorization || ""));
  const b = Buffer.from(`Bearer ${segredo}`);
  return a.length === b.length && timingSafeEqual(a, b);
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  // Roda pelo cron (CRON_SECRET) ou manualmente por quem está logado no CRM
  if (!cronAutorizado(req) && !autenticado(req)) return res.status(401).json({ erro: "Não autorizado." });
  if (!temBanco) return res.status(503).json({ erro: "Banco de dados não conectado." });

  await garantirTabelas();
  await sql`CREATE TABLE IF NOT EXISTS limpezas (
    id SERIAL PRIMARY KEY,
    executado_em TIMESTAMPTZ NOT NULL DEFAULT now(),
    apagados INTEGER NOT NULL
  )`;

  const apagados = await sql`
    DELETE FROM leads
    WHERE status <> 'cliente'
      AND GREATEST(
            atualizado_em,
            COALESCE((SELECT max(n.criado_em) FROM notas n WHERE n.lead_id = leads.id), atualizado_em)
          ) < now() - make_interval(months => ${MESES})
    RETURNING id`;

  await sql`INSERT INTO limpezas (apagados) VALUES (${apagados.length})`;
  await sql`DELETE FROM limpezas WHERE executado_em < now() - interval '1 year'`;
  // Aproveita para limpar o controle de abuso (hash de IP), guardado por até 2 dias
  await sql`DELETE FROM limites WHERE criado_em < now() - interval '2 days'`.catch(() => {});

  console.log(`[limpeza] ${apagados.length} lead(s) apagado(s) por inatividade > ${MESES} meses`);
  return res.status(200).json({ apagados: apagados.length, criterio: `sem movimentação há mais de ${MESES} meses, exceto clientes` });
}
