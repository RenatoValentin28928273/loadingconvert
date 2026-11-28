# Publicar a ferramenta de diagnóstico (Vercel)

A LP (`/`) e a ferramenta (`/diagnostico/`) rodam juntas na Vercel. As funções `/api/analisar` e `/api/relatorio` só funcionam lá. No GitHub Pages a ferramenta abre, mas não analisa.

## 1. Importar o projeto
1. Entre em https://vercel.com com a conta do GitHub.
2. **Add New → Project**, escolha o repositório `loadingconvert` e clique em **Deploy**. Não precisa mudar nenhuma configuração.

## 2. Variáveis de ambiente (Project → Settings → Environment Variables)
| Nome | Para quê | Onde conseguir |
|---|---|---|
| `ANTHROPIC_API_KEY` | Plano de ajustes com IA (Claude Opus 5.5) | console.anthropic.com → API Keys |
| `PSI_API_KEY` | Velocidade e print do celular (Google PageSpeed) | console.cloud.google.com → APIs → ative "PageSpeed Insights API" → Credenciais → Criar chave de API (grátis, 25 mil/dia) |
| `LEAD_WEBHOOK_URL` | Para onde vão os leads | URL do Apps Script abaixo (ou Zapier/Make/n8n) |

Depois de salvar, faça **Redeploy** para as variáveis valerem.

## 3. Leads numa planilha do Google (opcional, recomendado)
1. Abra a planilha **loadingconvert · Leads do Diagnóstico** (já criada no Drive, aba "Leads") e vá em **Extensões → Apps Script**.
2. Apague o conteúdo do editor e cole:
```js
function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const d = JSON.parse(e.postData.contents);
    const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("Leads");
    sh.appendRow([
      new Date(d.data), d.nome, d.email, "'" + d.whatsapp, d.faturamento,
      d.url, d.nota, d.top3, "Novo", ""
    ]);
    return ContentService.createTextOutput("ok");
  } finally {
    lock.releaseLock();
  }
}
```
3. Clique em **Salvar** (ícone de disquete).
4. **Implantar → Nova implantação → engrenagem → App da Web**. Executar como **"Eu"**, quem pode acessar **"Qualquer pessoa"**. Clique em Implantar e autorize com a sua conta Google (o Google mostra um aviso de "app não verificado" porque o script é seu: Avançado → Acessar).
5. Copie a **URL do app da Web** (termina em `/exec`) e cadastre na Vercel como `LEAD_WEBHOOK_URL`.

## 4. Antes de divulgar
- Troque o número de WhatsApp em `diagnostico/index.html` (`const WHATSAPP = ...`) e em `index.html` (`5500000000000`).
- Custo estimado da IA: cerca de US$ 0,05 a 0,10 por relatório (só roda depois do cadastro).
