---
name: carol-05-api-auth-storage-security
description: Contrato de consumo de API/Endpoints (OpenAPI 3.0, RFC 9457, Idempotency-Key), Autenticação SEM cookies de sessão com estado permanente, Segurança Client-Side (OWASP/anti-XSS/CSRF) e Política Estrita de Armazenamento de Dados no Frontend (@carol).
---

# Sub-Skill Core: API, Autenticação Efêmera & Armazenamento Seguro (`carol-05-api-auth-storage-security`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-003` (Segurança OWASP API Top 10 & Gateways), `ADR-004` (Resiliência, Timeouts, `traceparent`), `PAT-003`, `PAT-005` (Multi-Tenancy & Entitlements), `docs/SDD.md`.
- **Aplica-se a:** `web/node.yaml` e `web/python.yaml` (100% das aplicações web da Software House).

## 2. Política de Autenticação & Sessão (ZERO Cookies com Estado Permanente)
1. **Proibição Estrita de Sessão Permanente no Cliente:**
   - **PROIBIDO** emitir ou depender de cookies de sessão persistentes (`Max-Age` longo / `Expires` persistindo sessão em disco entre reinícios do browser).
   - **PROIBIDO** armazenar `access_token`, `refresh_token`, JWT, API keys ou credenciais em `localStorage`, `sessionStorage` ou `IndexedDB`.
2. **Modelo Canônico de Sessão Efêmera:**
   - **Padrão A (Memória Volátil + Token Curto):** `access_token` de vida curta (`≤ 15 min`) mantido **exclusivamente em memória RAM volátil** do cliente/runtime, descartado automaticamente ao recarregar/fechar ou no logout explícito.
   - **Padrão B (BFF Server-Side com Sessão Efêmera no Redis):** O cliente recebe apenas um identificador opaco de sessão **estritamente de sessão de navegador (sem `Expires`/`Max-Age`, `HttpOnly; Secure; SameSite=Strict`)** vinculado a uma sessão efêmera no **Redis com TTL rígido de inatividade (*idle timeout*)** e revogação instantânea no servidor (`DEL tenant:{tid}:sess:{sid}`) — nenhum dado de sessão ou estado permanente fica armazenado no cliente.
   - Ao receber `401 Unauthorized`, limpar imediatamente todo estado volátil em memória e redirecionar para autenticação limpa.

## 3. Consumo Seguro de API & Endpoints (`docs/SDD.md`)
1. **Contract-First (OpenAPI 3.0) & Anti-Tampering:**
   - Toda chamada usa o cliente tipado derivado de `docs/SDD.md` (zero URL hardcoded solta).
   - **Nunca** enviar `tenant_id`, `role`, `price` ou `discount` como fonte de verdade do cliente; enviar apenas IDs/slugs públicos (`core_slug`, `order_bump_ids[]`, `resource_id`) para resolução server-side.
2. **Resiliência, Correlação & Idempotência (`ADR-004`):**
   - Toda requisição envia `X-Correlation-ID` (e propaga `traceparent`), define **timeout explícito** (`AbortController` / `httpx.Timeout`) e cancela requisições obsoletas ao desmontar componente/trocar filtro.
   - Mutações críticas (`POST/PUT/PATCH` de pagamento, reserva, criação de pedido, aprovação) geram e enviam header **`Idempotency-Key` (UUID v4)** por intenção do usuário e travam o botão durante o envio (anti-duplo clique).
   - Retries automáticos no frontend só são permitidos em `GET` idempotentes (máx. 2 tentativas com backoff); **nunca** fazer retry cego em `POST` sem `Idempotency-Key`.
3. **Mapeamento Padronizado de Erros (RFC 9457):**
   - `401` → limpa estado volátil e exige nova autenticação;
   - `403` → exibe estado `permission_denied` sem expor dados sensíveis;
   - `409` → informa conflito de concorrência/estado e oferece recarga de dados atuais;
   - `422` → mapeia `errors[]` diretamente nos campos do formulário;
   - `429` → respeita `Retry-After` exibindo aviso claro de limite/quota (`PAT-006`).

## 4. Política de Armazenamento de Dados & Segurança Client-Side
1. **Zero Dados Sensíveis em Storage Persistente do Cliente:**
   - **PROIBIDO** gravar PII (CPF, e-mail, prontuário, autos, dados bancários), dados de negócio multi-tenant ou tokens em `localStorage`, `sessionStorage`, `IndexedDB` ou cookies persistentes.
   - **Permitido:** apenas preferências visuais não-sensíveis (ex.: tema claro/escuro, idioma) ou estado de navegação compartilhável na URL (`?cursor=...&status=...`).
   - Cache de dados de API existe **somente em memória volátil** com invalidação imediata no logout e na troca de `tenant_id`.
2. **Defesa Anti-XSS, Anti-CSRF & Higiene de Bundle:**
   - Zero `dangerouslySetInnerHTML`, `innerHTML` ou `unsafe_allow_html=True` com conteúdo vindo de API ou input de usuário (quando Markdown for exigido, usar renderizador seguro com sanitização estrita).
   - Zero chaves privadas/secrets em `NEXT_PUBLIC_*` ou variáveis expostas ao cliente; proteção CSRF obrigatória (header customizado + `SameSite=Strict` + verificação de `Origin`).

## 5. Anti-Patterns (NUNCA)
- Configurar cookie de autenticação com `Max-Age=2592000` (estado permanente no browser).
- Usar `zustand/middleware` `persist` salvando dados do usuário, tokens ou cache de tenant no `localStorage`.
- Salvar rascunhos com PII/dados clínicos/financeiros em `localStorage` ou confiar em validação apenas no frontend.

## 6. Gate Determinístico (`@judith`)
- [ ] Varredura estática confirma **0 ocorrências** de `localStorage`/`sessionStorage`/`IndexedDB` guardando token/JWT/PII e **0 cookies persistentes** (`Max-Age`/`Expires`) para sessão.
- [ ] Varredura de bundle/código confirma **0 secrets** em código client ou `NEXT_PUBLIC_*` e **0 XSS sinks** inseguros.
- [ ] Testes de integração/UI comprovam limpeza total da memória volátil em `401`/logout, envio de `Idempotency-Key` em mutações e tratamento completo de `401/403/409/422/429`.

## 7. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Implementar cliente HTTP + fluxo de autenticação efêmera e mutação de aprovação.
- **Saída:** `apiClient` enviando `X-Correlation-ID` + `AbortSignal.timeout(10000)` + `Idempotency-Key` em mutações, token curto apenas em memória volátil (zero `localStorage`, zero cookie permanente), interceptador de `401` zerando stores em memória e testes provando limpeza de estado no logout.

