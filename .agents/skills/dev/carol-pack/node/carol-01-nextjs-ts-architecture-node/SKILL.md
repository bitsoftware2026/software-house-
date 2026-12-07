---
name: carol-01-nextjs-ts-architecture-node
description: Arquitetura de aplicações web em Next.js App Router (RSC vs. Client), TypeScript 5 strict, Tailwind com tokens de style-guide e organização pelo Modelo Organismo + Sistemas para web/node.yaml (@carol).
---

# Sub-Skill Node: Next.js & TypeScript Architecture (`carol-01-nextjs-ts-architecture-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (TypeScript 5+ Strict Mode, React 18+, Next.js App Router, Tailwind CSS).
- **Herda:** `PAT-001` (Clean Architecture), `core/carol-03`, `core/carol-04` (Modelo Organismo & Sistemas), `knowledge/style-guide/*`.
- **Regra de Pureza:** Usar exclusivamente quando `stack_ref` (ou `stack_ref.frontend`) é `web/node.yaml`. **Nunca** misturar com `python/carol-*`.

## 2. Padrão Canônico de Execução
1. **Anatomia de Pastas pelo Modelo Organismo + Sistemas (`frontend/src/`):**
   - `contracts/` *(Sistema Abstrato)* — Schemas Zod (`.strict()`), tipos OpenAPI 3.0 e definições de estados/FSM.
   - `domain/` *(Sistema Fechado)* — Funções puras (formatação monetária de centavos, regras visuais de permissão), 0 I/O.
   - `components/atoms/` & `components/molecules/` *(Sistema Fechado)* — Componentes puros e acessíveis, zero `fetch`/store global.
   - `components/organisms/` & `app/` *(Sistema Aberto / Físico)* — Módulos conectados à API/SSE, *Error Boundaries* (`error.tsx`), `loading.tsx` e rotas protegidas.
   - `services/` *(Fronteira Aberta)* — `apiClient` centralizado com timeout, `X-Correlation-ID` e `Idempotency-Key`.
2. **Next.js App Router (RSC Primeiro, `'use client'` na Folha):**
   - Priorizar **React Server Components** para layouts e composição estrutural; marcar `'use client'` apenas nos componentes interativos mínimos na folha da árvore, reduzindo JS enviado ao navegador.
   - Evitar cache estático indevido (`force-cache`) em rotas autenticadas multi-tenant: usar `cache: "no-store"` para dados privados por tenant.
3. **TypeScript 5 Strict & Performance:**
   - `"strict": true`, `"noUncheckedIndexedAccess": true`, **zero `any`** e **zero `@ts-ignore`**.
   - Usar `next/image`, `next/font`, carregamento dinâmico (`next/dynamic`) para gráficos/editores pesados e tokens Tailwind derivados do `knowledge/style-guide/<guia>.md` do projeto.

## 3. Anti-Patterns (NUNCA)
- Colocar `'use client'` no topo de toda página ou no `layout.tsx` raiz.
- Habilitar cache compartilhado do Next.js (`revalidate` público) em respostas contendo dados de `tenant_id` autenticado.
- Usar `any`, `dangerouslySetInnerHTML` sem sanitização ou importar código de `backend/` / `prisma/`.

## 4. Gate Determinístico (`@judith`)
- [ ] `npx tsc --noEmit`, `npm run lint` e `npm run build` concluem com 0 erros.
- [ ] Zero ocorrências de `: any`, `as any` ou `@ts-ignore` em `frontend/src/`.
- [ ] `atoms/` e `molecules/` não fazem `fetch` nem importam stores de sessão.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Dashboard operacional multi-tenant com lista paginada por cursor e painel de detalhe.
- **Saída:** `app/(app)/orders/page.tsx` (RSC com `loading.tsx` e `error.tsx`) compondo `organisms/OrdersWorkspace.tsx` (`'use client'`) que delega renderização pura para `molecules/OrderRow.tsx` e `atoms/MoneyText.tsx` (recebendo `amountCents: number`).

