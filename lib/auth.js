// Sessão simples do CRM: senha única (CRM_SENHA) e cookie assinado com HMAC.
import { createHmac, timingSafeEqual } from "node:crypto";

const COOKIE = "lc_crm";
const DURACAO = 30 * 24 * 60 * 60; // 30 dias, em segundos

const chave = () => process.env.CRM_SENHA || "";
const assinar = (v) => createHmac("sha256", "crm:" + chave()).update(v).digest("hex");

function iguais(a, b) {
  const x = Buffer.from(String(a));
  const y = Buffer.from(String(b));
  return x.length === y.length && timingSafeEqual(x, y);
}

export function senhaConfere(senha) {
  return !!chave() && iguais(senha || "", chave());
}

export function criarSessao(res) {
  const exp = String(Math.floor(Date.now() / 1000) + DURACAO);
  const valor = `${exp}.${assinar(exp)}`;
  res.setHeader("Set-Cookie", `${COOKIE}=${valor}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${DURACAO}`);
}

export function encerrarSessao(res) {
  res.setHeader("Set-Cookie", `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`);
}

export function autenticado(req) {
  if (!chave()) return false;
  const cookies = Object.fromEntries(
    String(req.headers.cookie || "")
      .split(";")
      .map((c) => c.trim().split("="))
      .filter((p) => p.length === 2)
  );
  const [exp, sig] = String(cookies[COOKIE] || "").split(".");
  if (!exp || !sig) return false;
  if (Number(exp) < Date.now() / 1000) return false;
  return iguais(sig, assinar(exp));
}

// Uso: if (!exigirLogin(req, res)) return;
export function exigirLogin(req, res) {
  if (autenticado(req)) return true;
  res.status(401).json({ erro: "Faça login." });
  return false;
}
