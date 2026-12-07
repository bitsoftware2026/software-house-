---
name: carol-06-testing-rtl-playwright-node
description: Suíte de testes frontend >= 95% com Vitest/Jest + React Testing Library, Playwright E2E mapeado ao Gherkin, acessibilidade axe-core e auditoria anti-cookies permanentes / anti-secrets para web/node.yaml (@carol).
---

# Sub-Skill Node: Testing & Security Audit (`carol-06-testing-rtl-playwright-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (`npm test -- --coverage`, `coverage_min: 95`, ESLint, `tsc --noEmit`).
- **Herda:** `ADR-003`, `PAT-003`, `PAT-005`, `docs/ACCEPTANCE-CRITERIA.md` (BDD `@rosita`), `core/carol-05`.

## 2. Padrão Canônico de Execução
1. **Pirâmide de Testes Determinística (`≥ 95%` nas unidades críticas):**
   - **Unitários (Sistema Abstrato & Fechado):** testam schemas Zod `.strict()`, formatadores de dinheiro (`BIGINT → R$`), FSM de UI, `atoms/` e `molecules/` sem I/O.
   - **Integração de Organismos (Vitest/Jest + React Testing Library + MSW):** simulam contratos reais da API (RFC 9457 `200`, `401`, `403`, `409`, `422`, `429`, `500`), validando os **5 estados de UI** (`loading`, `empty`, `error`, `success`, `permission_denied`), envio de `Idempotency-Key` e limpeza de Zustand no `401`/logout.
   - **E2E (Playwright):** mapeia 1:1 os cenários Gherkin críticos de `docs/ACCEPTANCE-CRITERIA.md` usando dados 100% sintéticos (zero PII real).
2. **Testes Negativos de Segurança & Armazenamento (Obrigatórios):**
   - **Zero Cookies Permanentes & Storage Limpo:** asserção em Playwright/RTL comprovando que após login e navegação:
     - `localStorage` e `sessionStorage` contêm **0** tokens/JWT/PII;
     - Nenhum cookie de autenticação possui `expires`/`Max-Age` persistente (ou 0 cookies de sessão permanente).
   - **Anti-XSS:** enviar `<script>alert(1)</script>` em campos de texto e comprovar escape seguro na renderização.
   - **Higiene de Bundle:** inspecionar build `.next/static` garantindo zero vazamento de secrets (`sk-`, `WEBHOOK_SECRET`, `DATABASE_URL`).
3. **Acessibilidade Automatizada (`axe-core`):**
   - Rodar `vitest-axe` / `@axe-core/playwright` nas telas principais exigindo 0 violações `critical`/`serious`.

## 3. Anti-Patterns (NUNCA)
- Testar detalhes internos de implementação (nomes de classes CSS) em vez de comportamento acessível (`getByRole`, `getByLabelText`).
- Usar `.skip` / `.only` ou baixar threshold de cobertura abaixo de `95%`.
- Usar dados reais de produção ou credenciais verdadeiras em fixtures de teste.

## 4. Gate Determinístico (`@judith`)
- [ ] `npm test -- --coverage` atinge `≥ 95%` sem testes pulados (`0 skipped`).
- [ ] Testes comprovam 0 tokens/PII em `localStorage`/`sessionStorage`, 0 cookies de sessão persistentes e limpeza de estado em `401`/logout.
- [ ] `axe-core` retorna 0 violações críticas/sérias e cenários BDD de `docs/ACCEPTANCE-CRITERIA.md` passam integralmente.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Validar fluxo de aprovação de pedido e expiração de sessão `401`.
- **Saída:** Suite Vitest + RTL + MSW testando os 5 estados, duplo clique protegido por `Idempotency-Key`, resposta `401` zerando `authMemoryStore` + redirecionando, e asserção `expect(window.localStorage.length).toBe(0)` + `expect(document.cookie).not.toMatch(/token|jwt/i)`.

