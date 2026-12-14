---
name: 2pitch-mvp-cmmi
description: Régua de maturidade operacional da Software House (CMMI Níveis 1 a 5). Define critérios objetivos para evoluir a maturidade da telemetria e governança de IA da v1 manual (30 traces/semana) para a v2 automatizada sem overengineering.
---

# Micro-Skill: CMMI — Auditoria de Maturidade da Software House (v1 → v2)

- **Dono (`R`):** `@rick` + `@judith` · **Informado (`I`):** `@morgan`, Founder
- **Etapa:** Auditoria mensal de governança sobre `.agents/telemetry/software-house.telemetry.yaml`

---

## 1. Objetivo
Impedir *overengineering* prematuro (ligar automações caras antes de ter processo estável) e oferecer um **roadmap mensurável** para evoluir a Software House do Nível 1 ao Nível 5.

## 2. Régua CMMI Adaptada à Software House de IA

| Nível CMMI | Estado da House | Critérios Verificáveis (Evidência Obrigatória) | Automação Permitida (`telemetry.yaml`) |
|---|---|---|---|
| **Nível 1 — Inicial** | Ad-hoc / prompts soltos | Sem bloqueadores, aliases `-latest`, sem traces | **Proibido ir para produção** |
| **Nível 2 — Gerenciado (v1 Mínimo)** | Bloqueadores ativos | `c1`, `v1`, `f1`, `f2` verdes no CI + `trace_id` + PII scrubber (`t1..t4`) + revisão de **30 traces/semana** | `v1_manual_review` apenas (flags v2 = `false`) |
| **Nível 3 — Definido (v1 Maduro)** | Padrão replicável | `SDCA` + `Ishikawa` + `5W2H` ativos em 100% das squads + Golden Dataset `e1` (`≥ 30` casos) + `e2/e3/e4` no CI | Ainda `v1_manual_review`; habilita **RAG de Golden Examples** |
| **Nível 4 — Quantitativamente Gerenciado (v2)** | Controle estatístico | `≥ 4` semanas consecutivas com retrabalho `< 10%`, `0` falhas nos bloqueadores e `≥ 500` traces auditados | Pode habilitar `llm_as_a_judge: true` e `embedding_drift_dashboard: true` |
| **Nível 5 — Em Otimização (v2+)** | ML & Auto-refinamento | `PDCA` contínuo com holdout set (20%), classificador de roteamento e distilação/DPO auditados | Pode habilitar `dynamic_multi_provider_router: true` e SFT/DPO |

## 3. Cadeia de Pensamento Obrigatória (CoT)
1. **Coletar Evidências:** Ler os últimos 30 dias de `audit_log.jsonl`, relatórios de revisão dos 30 traces/semana e resultados de `run_preprod_gates.py`.
2. **Classificar Nível Atual:** A House só sobe de nível quando **100%** dos critérios do nível alvo forem atendidos (sem arredondamento).
3. **Emitir Parecer de Flags v2:** Autorizar ou manter bloqueadas as flags de `review_cadence.v2_advanced_automation` em `.agents/telemetry/software-house.telemetry.yaml`.
4. **Gerar Próximos Gaps:** Se faltar critério para o próximo nível, encaminhar os gaps para `5W2H/SKILL.md`.

## 4. Formato de Saída (Contrato ACID)
Emitir `docs/CMMI_AUDIT.md` contendo:
- `current_level`: `1 | 2 | 3 | 4 | 5`
- `target_level`: próximo nível imediato
- `evidence_summary`: métricas dos últimos 30 dias (taxa de retrabalho, bloqueadores, volume de traces auditados)
- `v2_flags_decision`: status explícito de `llm_as_a_judge`, `embedding_drift_dashboard`, `dynamic_multi_provider_router`
- `gaps_for_next_level`: lista objetiva de pendências

## 5. Restrições
- **NUNCA** pular nível CMMI (ex.: ligar `dynamic_multi_provider_router` estando no Nível 2).
- **NUNCA** desativar a leitura manual de traces antes de atingir Nível 4 com evidência estatística.

## 6. [EXEMPLOS] (Few-Shot)
- **Entrada:** Software House completou 3 semanas em produção v1 com `c1/v1/f1/f2/v2` 100% verdes, 90 traces revisados manualmente, mas ainda sem `e1` completo em todas as squads.
- **Saída:** `current_level: 2`, `target_level: 3`, `v2_flags_decision: todas false`, `gaps_for_next_level: completar Golden Dataset e1 (30–50 casos) + smoke adversarial e3 no CI (encaminhar para 5W2H)`.

