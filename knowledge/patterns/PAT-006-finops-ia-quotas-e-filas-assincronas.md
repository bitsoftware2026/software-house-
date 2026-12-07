# PAT-006: FinOps de IA, Quotas & Filas Assíncronas (*Cost Guardrails*)

## Objetivo
Proteger a margem bruta (meta ≥ 80%) de micro-serviços que consomem APIs variáveis e caras (**LLMs, Voz Neural, WhatsApp, SMS/RCS, OCR e Renderização de Vídeo**), impedindo que abuso ou loops derrubem a operação ou estourem faturas.

---

## 1. Ledger de Quotas & Débito Atômico
- **Verificação Antes da Execução:** Nenhuma chamada externa paga é disparada antes de validar saldo/quota do `tenant_id`.
- **Débito Atômico (Reserva → Confirmação/Estorno):**
  1. Reservar créditos/minutos em transação atômica (ou `DECRBY` / Lua script no Redis + persistência no banco);
  2. Executar o job externo;
  3. Em caso de falha permanente do provedor, estornar a reserva automaticamente.
- **Hard Cap Diário (Circuit Breaker de Custo):** Limite máximo de gasto por tenant/dia e limite global por micro-serviço. Ao atingir 80%, dispara alerta + gatilho de Upsell (`PAT-009`); ao atingir 100%, pausa execuções pagas com resposta `429 Quota Exceeded`.

---

## 2. Roteamento Inteligente & Otimização de Custo de IA
- **Tiering de Modelos:** Classificação simples/extração usa modelos rápidos/econômicos; raciocínio complexo usa modelos maiores apenas quando necessário.
- **Cache & Deduplicação:** Respostas frequentes (ex.: FAQs no `OmniDesk`, interações medicamentosas no `DocInterações`, OCR de comprovante já processado por hash SHA-256) devem ser cacheadas antes de chamar a API externa.
- **Timeouts & Limite de Tokens:** Toda chamada externa define `timeout` explícito (ex.: 10s–30s) e `max_tokens` rígido para impedir respostas infinitas.

---

## 3. Filas Assíncronas, Retry & Dead Letter Queue (DLQ)
Operações demoradas ou sujeitas a rate limit externo **nunca** rodam de forma síncrona no request HTTP:
- **Enfileiramento:** Endpoint valida payload + quota, grava job e retorna `202 Accepted` com `job_id`.
- **Retry Exponencial com Jitter:** Máximo de 3 a 5 tentativas apenas para erros transitórios (`429`, `502`, `503`, timeout). Erros `4xx` de negócio não fazem retry.
- **Dead Letter Queue (DLQ):** Jobs que falham definitivamente vão para DLQ com alerta operacional e possibilidade de reprocessamento manual seguro.

---

## 4. Checklist Pré-Produção (`@backend` & `@devops`)
- [ ] Hard cap de quota por tenant e circuit breaker global configurados via variáveis de ambiente.
- [ ] Toda chamada de LLM/Voz/Mensageria/OCR possui `timeout`, `max_tokens` e registro de custo estimado por `tenant_id`.
- [ ] Jobs pesados rodam em fila assíncrona com idempotência e DLQ monitorada.
- [ ] Teste automatizado confirma que tenant sem saldo recebe `429`/`402` sem acionar a API paga externa.

