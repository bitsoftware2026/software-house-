---
name: 2pitch-mvp-sdca
description: Padronização e estabilização pós-MVP (Standardize-Do-Check-Act). Congela o baseline operacional (bloqueadores c1, v1, f1, f2, Golden Dataset e1 e revisão semanal de 30 traces) antes de qualquer ciclo de otimização.
---

# Micro-Skill: SDCA — Estabilização & Baseline Operacional

- **Dono (`R`):** `@judith` + `@daryl` · **Consultado (`C`):** `@rick`
- **Etapa:** Pós-Fase 6 (`novo-projeto.graph.yaml`) e fechamento de cada release delta (`nova-feature.graph.yaml`)

---

## 1. Objetivo
Garantir que **nenhuma melhoria (PDCA) seja iniciada sobre um processo instável**. O SDCA congela o padrão mínimo que comprovadamente funciona em produção v1.

## 2. Cadeia de Pensamento Obrigatória (CoT)
Antes de emitir o baseline SDCA, execute passo a passo:
1. **Standardize (Padronizar):** Os 4 bloqueadores (`c1`, `v1`, `f1`, `f2`) e `v2` estão ativos e verdes via `run_preprod_gates.py`? O Golden Dataset (`e1`, 30–50 casos) e `docs/RUNBOOK.md` estão versionados no Git?
2. **Do (Executar sob Padrão):** O sistema está operando com snapshot pinado (`v1`), `X-Trace-Id` propagado (`t1`), PII mascarada (`t3`) e revisão manual semanal de 30 traces agendada?
3. **Check (Verificar Estabilidade):** Cobertura `≥ 95%`, CI `< 5 min`, zero erros críticos SAST e latência/custo dentro de `f1`?
4. **Act (Conter Desvio):** Se houver desvio do padrão, acionar rollback rápido (`v4`) ou abrir diagnóstico em `Ishikawa/SKILL.md` — **jamais** improvisar hotfix fora do grafo.

## 3. Formato de Saída (Contrato ACID)
Gerar ou atualizar seção `## Baseline SDCA` em `docs/RUNBOOK.md` e `.context.md` contendo:
- `baseline_tag`: commit/tag Git imutável (`v2`)
- `pinned_models`: LLM + embedding + índice vetorial (`v1`/`v3`)
- `gates_status`: saída do `run_preprod_gates.py` (`APPROVED`)
- `eval_baseline`: taxa de acerto em `e1`/`e2`/`e3`
- `rollback_cmd`: comando validado de reversão `< 5 min` (`v4`)

## 4. Restrições
- **NUNCA** iniciar ciclo `PDCA` sem baseline `SDCA` verde e versionado.
- **NUNCA** aceitar alias `-latest` ou bypass de RLS/schema para "subir mais rápido".

## 5. [EXEMPLOS] (Few-Shot)
- **Entrada:** Release `v1.0.0` aprovada na Fase 6 de `financas-api` (`Score 9.3`, cobertura `96.4%`, `e1` com `48/50` pass).
- **Saída:** Baseline `SDCA` travado na tag `v1.0.0`, `gemini-2.5-pro-001` pinado, `run_preprod_gates.py` = `APPROVED`, rotina semanal de 30 traces atribuída a `@judith` + `@rick`, rollback via tag Git testado em 2 min.

