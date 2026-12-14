---
name: 2pitch-mvp
description: Roteador modular (Progressive Disclosure) das 5 micro-skills de Estabilidade, Diagnóstico, Melhoria Contínua e Maturidade Pós-MVP (SDCA, Ishikawa, PDCA, 5W2H e CMMI), integradas à Eval Suite (e1..e4), aos 4 bloqueadores (c1, v1, f1, f2), à revisão de 30 traces/semana e ao workflow nova-feature.graph.yaml.
---

# Skill Roteadora: Do MVP à Escala & Melhoria Contínua (`2pitch-mvp`)

- **Arquiteto de Skills:** `@marco`
- **Aprovação Técnica & Qualidade:** `@rick` & `@judith`
- **Complementa:** `.agents/skills/1pitch-mvp/SKILL.md` *(Zero → MVP)*, `.agents/telemetry/SCHEMA.md` e `.agents/graphs/nova-feature.graph.yaml`

---

## 1. Princípio de Carregamento Progressivo (Zero Context Dilution)

**NUNCA** carregue as 5 sub-skills simultaneamente. Cada agente carrega **apenas a sub-skill correspondente ao gatilho operacional** (estabilização, anomalia/`ESCALATE`, ciclo de melhoria, plano de ação delta ou auditoria de maturidade).

---

## 2. Roteamento Oficial por Gatilho, Etapa e Agente

| Gatilho / Etapa | Sub-Skill a Carregar | Agente(s) (`R`) | Entregável Atômico (ACID) |
|---|---|---|---|
| **Pós-Fase 6 (`novo-projeto`) / Entrada em Produção v1** | `SDCA/SKILL.md` | `@judith` + `@daryl` | Baseline congelado (`c1/v1/f1/f2/v2`, Golden Dataset `e1`, `docs/RUNBOOK.md`) |
| **`ESCALATE` (3x reprovação), queda em `e4` ou falha nos 30 traces/semana** | `Ishikawa/SKILL.md` | `@judith` + `@rick` | Diagnóstico de causa-raiz em 6 eixos (`docs/ROOT_CAUSE.md`) com destino da correção (script, skill ou ADR) |
| **Ciclo semanal/quinzenal de melhoria & Etapas 1–2 (`nova-feature`)** | `PDCA/SKILL.md` | `@rick` + `@morgan` + `@rosita` | Hipótese testada na Eval Suite (`e1..e4`) com decisão `PROMOTE` ou `ROLLBACK` (`v4`) |
| **Etapa 1 (Backlog Delta) & Etapa 3 (`step_3_delta_routing`)** | `5W2H/SKILL.md` | `@rosita` + `@judith` | Plano de ação atômico em `docs/BACKLOG.md` e `docs/TASK-PR.md` com RBAC e teto FinOps (`f1`) |
| **Auditoria mensal de governança (v1 Manual → v2 Automatizado)** | `CMMI/SKILL.md` | `@rick` + `@judith` | Relatório de maturidade (Níveis 1–5) autorizando ou bloqueando automações v2 |

---

## 3. Fluxo Fechado de Melhoria Determinística

```text
SDCA (Estabiliza v1: c1,v1,f1,f2 + e1..e4 + 30 traces/sem)
  └─► Anomalia / ESCALATE ──► Ishikawa (Causa-Raiz nos 6 eixos)
                                └─► PDCA (Hipótese validada na Eval Suite)
                                      └─► 5W2H (Delta atômico em nova-feature.graph.yaml)
                                            └─► Novo padrão no SDCA ──► Evolução CMMI (v1 → v2)
```

## 4. Fronteira de Isolamento (RBAC)
- Devs (`@carol`, `@rj`, `@daryl`) **não** carregam `Ishikawa`, `PDCA` ou `CMMI` durante implementação de sprint — eles recebem exclusivamente o plano executável já traduzido em `docs/TASK-PR.md` (saída do `5W2H`) e os critérios binários da Eval Suite.
- Nenhuma melhoria proposta por `2pitch-mvp` pode relaxar os 4 bloqueadores absolutos (`c1`, `v1`, `f1`, `f2`) nem pular o gate `python3 control-plane/validators/run_preprod_gates.py`.

