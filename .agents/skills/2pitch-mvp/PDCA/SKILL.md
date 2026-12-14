---
name: 2pitch-mvp-pdca
description: Ciclo de melhoria contínua orientada a hipóteses e métricas (Plan-Do-Check-Act), validando toda evolução de prompt, skill, índice RAG ou modelo contra a Eval Suite (e1..e4) antes de promover para produção.
---

# Micro-Skill: PDCA — Melhoria Contínua Validada por Eval Suite

- **Dono (`R`):** `@rick` + `@morgan` + `@rosita` · **Aprovador (`A`):** `@judith`
- **Etapa:** Ciclo semanal/quinzenal pós-MVP e Etapas 1–2 de `nova-feature.graph.yaml`

---

## 1. Objetivo
Executar melhorias incrementais (novas features, troca de snapshot `v1`, ajuste de chunking `v3` ou refinamento de skill) **com prova quantitativa antes da promoção**, eliminando regressões silenciosas.

## 2. Cadeia de Pensamento Obrigatória (CoT)
Execute os 4 passos em ordem estrita:
1. **Plan (Hipótese & Régua):** Qual métrica alvo queremos melhorar (ex.: `e2` Top-K recall, latência P95 `t2`, custo por sessão `f1`, conversão)? Qual o baseline atual do `SDCA` e qual o critério mínimo de sucesso?
2. **Do (Experimento Isolado):** Aplicar **1 mudança controlada por ciclo** em branch isolada (sem misturar troca de modelo + mudança de prompt + mudança de chunking no mesmo experimento).
3. **Check (Auditoria na Eval Suite):** Rodar `run_preprod_gates.py` (`c1/v1/f1/f2/v2`) + Eval Suite completa (`e1` Golden Dataset, `e2` retrieval/tool, `e3` adversarial) + comparar custo/latência (`t2`).
4. **Act (Decisão Binária):**
   - **Se melhorou sem regressão e dentro do budget `f1`:** Converter em plano executável via `5W2H/SKILL.md` (se exigir sprint delta) e atualizar o novo baseline no `SDCA/SKILL.md`.
   - **Se piorou ou empatou com custo maior:** Descartar ou acionar rollback (`v4`) e registrar o aprendizado no `audit_log`.

## 3. Formato de Saída (Contrato ACID)
Registrar bloco `## Ciclo PDCA` em `.context.md` (ou `docs/PDCA_LOG.md`) com:
- `hypothesis`: mudança proposta + métrica alvo
- `baseline_vs_candidate`: tabela comparando `e1`, `e2`, `e3`, P95 ms e `cost_usd`
- `gates_check`: saída de `run_preprod_gates.py`
- `decision`: `PROMOTE | ROLLBACK | ITERATE`

## 4. Restrições
- **NUNCA** promover troca de snapshot de modelo (`v1`) ou prompt (`v2`) sem comparativo no Golden Dataset (`e1`).
- **NUNCA** alterar duas variáveis críticas ao mesmo tempo no mesmo ciclo PDCA.

## 5. [EXEMPLOS] (Few-Shot)
- **Entrada:** Diagnóstico `Ishikawa` apontou baixa precisão de retrieval (`e2 = 74%`) em perguntas financeiras; hipótese: alterar chunking para 512 tokens com overlap 64 em novo índice `pgvector_v2_768d`.
- **Saída:** Experimento isolado rodou `e1` (`49/50`), `e2` subiu de `74%` → `92%`, `e3` `100%`, latência P95 `+8ms` (dentro de `f1`), `run_preprod_gates.py = APPROVED` → `decision: PROMOTE` → atualizar `SDCA` com `vector_index_version: pgvector_v2_768d`.

