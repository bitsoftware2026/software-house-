---
name: rj-01-typing-contracts-node
description: Tipagem estrita TypeScript 5+, validação de contratos com Zod (.strict()), env fail-fast e geração tipada OpenAPI para projetos com stack_ref web/node.yaml (@rj).
---

# Sub-Skill Node: Typing & Contracts (`rj-01-typing-contracts-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (TypeScript 5+ Strict Mode, Node.js 20+ LTS, Zod `.strict()`).
- **Herda:** `ADR-003` (Validação estrita OWASP), `PAT-003`, `PAT-008` (fail-fast env).
- **Regra de Pureza:** Usar exclusivamente em projetos cujo `stack_ref` backend é `web/node.yaml`. **Nunca** misturar com `rj-01-typing-contracts-python`.

## 2. Padrão Canônico de Execução
1. **TypeScript Strict Inegociável (`tsconfig.json`):**
   - Ativar `"strict": true`, `"noUncheckedIndexedAccess": true`, `"exactOptionalPropertyTypes": true`, `"noImplicitReturns": true`.
   - Proibido `any`, `@ts-ignore` ou `as unknown as T` para burlar validação de entrada — usar `unknown` na fronteira e estreitar via **Zod**.
2. **Validação de Borda com Zod (`.strict()`):**
   - Todo payload HTTP (`body`, `query`, `params`), resposta de webhook e DTO de fila passa por `z.object({...}).strict()`, rejeitando campos extras desconhecidos (anti-Mass Assignment).
   - Derivar tipos estáticos com `z.infer<typeof Schema>` e usar **Branded Types** (`TenantId`, `CentsAmount`) para evitar troca acidental de IDs ou mistura de reais com centavos.
   - Valores monetários chegam/saem como inteiros em centavos (`z.number().int().nonnegative()`) ou strings decimais validadas — **nunca** `float` para cálculo (`CAP-04`).
3. **Configuração *Fail-Fast* no Boot (`env.ts`):**
   - Validar `process.env` na inicialização com `EnvSchema.parse(process.env)` espelhando 100% o `.env.example`; se faltar secret/URL de PostgreSQL ou Redis, encerrar o processo imediatamente com erro claro.
4. **Anotações & Contrato OpenAPI:**
   - Centralizar schemas Zod compartilháveis (`src/contracts/`) gerando/sincronizando a spec OpenAPI 3.0 de `docs/SDD.md` (ex.: `zod-to-openapi`) para consumo tipado pela `@carol`.

## 3. Anti-Patterns (NUNCA)
- Usar `any`, `z.any()`, `z.passthrough()` em rotas públicas ou confiar em `req.json() as MyDto`.
- Acessar `process.env.FOO!` espalhado pelo código sem schema centralizado *fail-fast*.
- Misturar nomenclatura `camelCase` no contrato de banco PostgreSQL sem mapeamento explícito (`@map`).

## 4. Gate Determinístico (`@judith`)
- [ ] `npx tsc --noEmit` e `npm run lint` executam com 0 erros.
- [ ] 100% dos endpoints `POST/PUT/PATCH` usam `z.object(...).strict()` (teste confirma `422` ao enviar campo extra).
- [ ] Boot falha imediatamente se variável obrigatória de `.env.example` estiver ausente.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`SDD.md`):** Payload `CreateChargeInput` com `amount_cents` e `idempotency_key`.
- **Saída:** `export const CreateChargeSchema = z.object({ amount_cents: z.number().int().positive(), currency: z.literal("BRL"), description: z.string().min(3).max(140) }).strict();` + `export type CreateChargeInput = z.infer<typeof CreateChargeSchema>;`.

