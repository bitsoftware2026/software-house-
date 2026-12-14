---
name: rj-05-appsec-auth-multitenancy
description: Segurança de aplicação (OWASP API Top 10), autenticação efêmera sem cookies de sessão permanente, RBAC/Entitlements, isolamento multi-tenant (PostgreSQL RLS + pgvector + Redis) e AES-256-GCM para @rj.
---

# Sub-Skill Core: AppSec, Auth & Multi-Tenancy (`rj-05-appsec-auth-multitenancy`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-003`, `ADR-004`, `PAT-003`, `PAT-005` (Multi-Tenancy, SSO & Entitlements), `CAP-07` (RAG isolado).
- **Aplica-se a:** `web/node.yaml` e `web/python.yaml`.

## 2. Padrão Canônico de Execução
1. **Autenticação Segura & Sessão Efêmera (`ADR-003` / `PAT-005` — Zero Cookies Permanentes):**
   - `access_token` JWT de curta duração (`≤ 15 min`, algoritmo explícito `HS256`/`RS256`/`EdDSA`, jamais `alg: none`) mantido em memória volátil no client **ou** via BFF server-side com sessão efêmera no **Redis (TTL estrito + idle timeout + revogação instantânea no logout)** — **proibido** emitir cookies de sessão com estado permanente (`Max-Age`/`Expires` persistente no disco do browser).
   - Claims mínimos verificados no middleware: `sub`, `tenant_id`, `role`, `entitlements[]`, `exp`, `iat`.
2. **Isolamento Multi-Tenant em 3 Camadas (Zero BOLA/IDOR):**
   - **Camada API:** `tenant_id` é extraído **exclusivamente** do JWT/sessão efêmera validada no servidor — **nunca** do `req.body`, query string ou header manipulável.
   - **Camada PostgreSQL:** Toda query SQL e busca vetorial `pgvector` inclui `WHERE tenant_id = $jwt_tenant_id`; quando habilitado no banco, ativar **Row-Level Security (RLS)** com `SET LOCAL app.current_tenant_id`.
   - **Camada Redis:** Toda chave segue namespace estrito `tenant:{tenant_id}:{recurso}:{id}` com TTL obrigatório (`ADR-004`).
3. **RBAC, Entitlements & Segredos de Terceiros:**
   - Guard de autorização valida `role` e `entitlement` antes de executar o caso de uso (ex.: `owner` vs. `operator` vs. `accountant_readonly`).
   - Tokens OAuth, certificados A1 e chaves conectadas pelo cliente são cifrados em repouso com **AES-256-GCM** (nonce único por registro + tag de autenticação) e **nunca** retornados em endpoints `GET`.
4. **Defesa OWASP API Top 10 & IA Segura:**
   - Proteção contra **Mass Assignment** (validação estrita + whitelist explícita de campos atualizáveis), **SSRF** (bloqueio de IPs privados/loopback em URLs fornecidas pelo usuário), **SQLi** (queries 100% parametrizadas) e **Prompt Injection** (delimitar chunks recuperados do `pgvector` como dados não confiáveis em `CAP-07`).
   - Logs estruturados passam por redator de PII/secrets (`Authorization`, `Cookie`, `password`, `cpf`, `token`, `secret`).

## 3. Anti-Patterns (NUNCA)
- Emitir cookie de sessão com `Max-Age`/`Expires` persistente no navegador ou depender de estado permanente no client.
- Ler `tenant_id` ou `role` do body/params da requisição ou buscar por `WHERE id = $1` sem `AND tenant_id = $2`.
- Armazenar senhas com hash fraco (usar Argon2id/bcrypt) ou logar tokens/PII em claro.

## 4. Gate Determinístico (`@judith`)
- [ ] Teste negativo cross-tenant (Tenant A acessando ID do Tenant B via REST e `pgvector`) retorna `403` ou `404`.
- [ ] Teste de Mass Assignment enviando campos privilegiados (`role: "admin"`, `tenant_id`, `price`) é rejeitado com `400/422`.
- [ ] Headers `Set-Cookie` (quando via BFF) não definem `Max-Age`/`Expires` persistente e logout revoga a sessão no Redis imediatamente.
- [ ] Semgrep SAST e Secret Scan (`gitleaks`) retornam 0 achados críticos/altos.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Endpoint `GET /api/v1/documents/{id}`, busca RAG `POST /api/v1/rag/query` e `POST /api/v1/auth/logout`.
- **Saída:** Dependência/middleware extraindo `ctx.tenant_id` do token curto/sessão Redis, query filtrada `WHERE id = $1 AND tenant_id = $2` (e `pgvector` filtrado por `tenant_id`), logout executando `DEL tenant:{tid}:sess:{sid}` + teste negativo comprovando isolamento entre `tenant_a` e `tenant_b`.
