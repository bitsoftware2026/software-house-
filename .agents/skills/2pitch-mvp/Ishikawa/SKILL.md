---
name: 2pitch-mvp-ishikawa
description: Análise de causa-raiz em 6 eixos (Ishikawa / Espinha de Peixe) para falhas na Eval Suite (e1..e4), anomalias nos 30 traces/semana ou eventos de ESCALATE (3 reprovações consecutivas).
---

# Micro-Skill: Ishikawa — Diagnóstico de Causa-Raiz (6 Eixos de IA)

- **Dono (`R`):** `@judith` + `@rick` · **Informado (`I`):** `@morgan`, `@rosita`
- **Etapa:** Gatilho de `ESCALATE` (circuit breaker `f1`), queda na Eval Suite (`e4`) ou falha recorrente nos 30 traces/semana

---

## 1. Objetivo
Impedir que falhas estruturais sejam "remendadas com mais texto no prompt". Classificar toda falha recorrente em sua **causa-raiz exata** e direcionar a correção para a camada certa (**script determinístico**, **skill/RAG** ou **ADR/arquitetura**).

## 2. Cadeia de Pensamento Obrigatória (CoT — Os 6 Eixos)
Pense passo a passo investigando evidências reais (`trace_id`, logs, diff, `e2`) nos 6 eixos:
1. **Contrato & Schema (`c1`/`c2`/`c4`):** Erro de parsing, campo extra, ambiguidade entre tools?
2. **Dados, RAG & Isolamento (`e2`/`f2`/`v3`):** Chunks errados no Top-K, mistura de embedding/índice ou ausência de filtro `tenant_id`/RLS?
3. **Prompt & Skill (`v2`):** Instrução contraditória, falta de few-shot ou skill desalinhada?
4. **Modelo & Parâmetros (`v1`):** Drift de snapshot, `temperature` inadequada ou limite de contexto?
5. **Arquitetura & Resiliência (`ADR-004`/`f1`/`f4`):** Timeout de tool, rate limit `429`, estouro de `max_steps` ou falta de Outbox/retry?
6. **Processo & Critério (`BDD`/`e1`):** Critério de aceite ambíguo ou Golden Dataset desatualizado?

**Regra de Determinização:** Se a mesma causa ocorrer **≥ 3 vezes** nos traces e for verificável por código, o destino obrigatório é **promover para validador/script determinístico** — não para prompt.

## 3. Formato de Saída (Contrato ACID)
Emitir `docs/ROOT_CAUSE.md` (ou bloco em `.context.md`) com:
- `incident_or_trace_ids`: lista de `trace_id` / PRs auditados
- `error_taxonomy`: categoria oficial (`t4`: `provider_timeout`, `rate_limit_429`, `schema_error`, `tool_failure`, `guardrail_triggered`)
- `root_cause_axis`: 1 eixo primário entre os 6 acima
- `evidence`: arquivo, linha, query ou trecho de trace (sem PII — `t3`)
- `fix_layer`: `deterministic_script | skill_update | adr_architecture | golden_dataset_update`
- `next_handoff`: `PDCA/SKILL.md` (se exigir experimento) ou `5W2H/SKILL.md` (se correção for direta)

## 4. Restrições
- **NUNCA** concluir diagnóstico sem citar `trace_id` ou evidência reproduzível.
- **NUNCA** sugerir correção via prompt para falhas de isolamento (`f2`) ou schema (`c1`).

## 5. [EXEMPLOS] (Few-Shot)
- **Entrada:** 7 de 30 traces semanais falharam com `schema_error` no nó `phase_5_backend` e `e2` mostrou 100% de acerto na escolha da tool.
- **Saída:** `root_cause_axis: Contrato & Schema (c1/c4)`, `evidence: tool retorna campo 'amount' como float sem .strict()`, `fix_layer: deterministic_script` (travar `BIGINT_CENTS` no validador `c1` + adicionar caso no `e1`), `next_handoff: 5W2H/SKILL.md`.

