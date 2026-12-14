---
name: 2pitch-mvp-5w2h
description: Conversão de diagnósticos (Ishikawa) ou hipóteses aprovadas (PDCA) em plano de ação atômico e atribuído (What, Why, Where, Who, When, How, How Much), alimentando diretamente docs/BACKLOG.md e docs/TASK-PR.md no fluxo nova-feature.graph.yaml.
---

# Micro-Skill: 5W2H — Plano de Ação Atômico para Evolução Delta

- **Dono (`R`):** `@rosita` + `@judith` · **Consultado (`C`):** `@rick`
- **Etapa:** Etapa 1 (`step_1_delta_product_bdd`) e Etapa 3 (`step_3_delta_routing`) de `nova-feature.graph.yaml`

---

## 1. Objetivo
Transformar qualquer decisão de manutenção, correção de causa-raiz ou evolução pós-MVP em uma **ordem de serviço sem ambiguidade**, respeitando territórios RBAC, `stack_ref` e teto de custo (`f1`).

## 2. Cadeia de Pensamento Obrigatória (CoT — Os 7 Campos)
Antes de emitir o bloco delta para `docs/BACKLOG.md` / `docs/TASK-PR.md`, preencha rigorosamente:
1. **What (O quê):** Entregável atômico (nova regra de validação, endpoint delta, ajuste de índice, novo caso em `e1`).
2. **Why (Por quê):** Evidência concreta (`trace_id`, resultado `Ishikawa`, score RICE ou métrica `PDCA`).
3. **Where (Onde):** Diretórios exatos dentro do território RBAC permitido (sem sobreposição entre `@carol`, `@rj`, `@daryl`).
4. **Who (Quem):** 1 único agente responsável (`R`) por tarefa + aprovador (`A`: `@judith`).
5. **When (Quando):** Sprint/release alvo e SLA de execução (`node_budget.timeout_sec`).
6. **How (Como):** Passo técnico + critério BDD Gherkin + verificadores determinísticos (`c1/v1/f1/f2/v2` + regressão `== 0`).
7. **How Much (Quanto custa):** Estimativa de tokens/custo (`f1`), impacto em latência (`t2`) e risco de migração (*expand-and-contract* `PAT-008`).

## 3. Formato de Saída (Contrato ACID)
Tabela Markdown estruturada pronta para colar em `docs/BACKLOG.md` e decompor em `docs/TASK-PR.md`:

| Task ID | What | Why (Evidência) | Where (RBAC) | Who (`R`) | When | How (Gate Binário) | How Much (`f1`) |
|---|---|---|---|---|---|---|---|

## 4. Restrições
- **NUNCA** criar tarefa com dois donos de escrita no mesmo diretório.
- **NUNCA** omitir o critério de regressão (`regression_failures_count == 0`) em tarefas de manutenção.

## 5. [EXEMPLOS] (Few-Shot)
- **Entrada:** `Ishikawa` determinou adicionar bloqueio de `float` monetário em `financas-api` e 2 casos no Golden Dataset.
- **Saída:**
  - `TASK-DELTA-01` | What: Migrar schema de transações para `BIGINT_CENTS` (`expand-and-contract`) | Why: `trace_id: tr_981` (`schema_error`) | Where: `projects/financas-api/backend/**` | Who: `@rj` | When: Sprint Delta 04 | How: `pytest >= 95%` + `run_preprod_gates.py` + `regression == 0` | How Much: `<= 25k tokens / $0.30`.

