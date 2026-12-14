# PAT-010: GenAI Telemetry, Eval Suite (`e1..e4`) & Bloqueadores Pré-Produção (`c1`, `v1`, `f1`, `f2`)

- **Status:** Padrão Oficial da Software House (v1 → v2)
- **Autores:** `@rick` (Chief Architect), `@marco` (Arquiteto de Prompts) & `@judith` (Quality Guardian)
- **Complementa:** `ADR-003` (Segurança/Multi-Tenant), `ADR-004` (PostgreSQL + Redis), `PAT-006` (FinOps), `PAT-007` (Observabilidade), `.agents/telemetry/SCHEMA.md` e `.agents/skills/2pitch-mvp/SKILL.md`

---

## 1. Os 4 Bloqueadores Absolutos de Pré-Produção (Zero Exceção)

Nenhum sistema com RAG, agentes ou chamadas LLM pode ir para produção sem validação determinística (`control-plane/validators/run_preprod_gates.py`) destes 4 controles:

1. **`c1` — Validação Rígida de Esquema na Entrada/Saída:** Pydantic `extra="forbid"`, Zod `.strict()` ou JSON Schema (`additionalProperties: false`) em toda resposta de modelo e argumento de tool, com retry limitado (`1..2x` com erro injetado) + fallback determinístico (`c2`).
2. **`v1` — Version Pinning de Modelo:** Snapshot exato fixado para LLM e embedding (proibido `-latest`, `auto`, `default`); versão do embedding acoplada à versão do índice vetorial (`v3`).
3. **`f1` — Teto Rígido de Iterações, Tempo e Custo:** `max_steps` no grafo/agente, timeout por tool, `max_tokens` e `max_cost_usd` por sessão + `circuit_breaker` escalando após falhas consecutivas.
4. **`f2` — Isolamento de Dados no Banco (Nunca no Prompt):** Row-Level Security (RLS) no PostgreSQL + filtro obrigatório `tenant_id` em SQL, `pgvector` e prefixos Redis (`tenant:{tenant_id}:...`).

---

## 2. Padrão de Eval Suite (`e1..e4`) & Versionamento (`v2`)

| Controle | Requisito Mínimo Obrigatório | Validador / Artefato |
|---|---|---|
| **`e1`** | Golden Dataset versionado no repo (**30 a 50 casos reais**: `happy_path`, `edge_case`, `out_of_scope`) | `evals/*/golden_set.jsonl` + `check_eval_datasets.py` |
| **`e2`** | Avaliar **retrieval (RAG Top-K)** ou **escolha de tool/skill** separadamente da geração final | Campos `expected_agent` e `expected_tool_or_skill` |
| **`e3`** | Smoke test adversarial pré-deploy (`prompt_injection`, `tenant_leak`, `secret_exfiltration`, `malformed_input`) | `evals/*/adversarial_smoke.jsonl` |
| **`e4`** | Trava de regressão no CI/CD bloqueando merge em queda de asserção determinística | `run_preprod_gates.py` + `check_eval_datasets.py` |
| **`v2`** | Prompts, templates, `temperature`, `top_p` e contratos versionados junto com o código no Git | `check_v2_versioning.py` |

---

## 3. Telemetria (`t1..t4`) & Fronteira v1 (Manual) → v2 (Automatizado)

- **Obrigatório na v1:**
  - `t1`: Propagação de `X-Trace-Id` ponta a ponta;
  - `t2`: Registro de tokens in/out e latência por etapa (`ttft`, `vector_search`, `tool_execution`, `total_p95`);
  - `t3`: Mascaramento de PII/credenciais antes de persistir logs e traces;
  - `t4`: Taxonomia padronizada de erros (`provider_timeout`, `rate_limit_429`, `schema_error`, `tool_failure`, `guardrail_triggered`);
  - **Ritual Semanal v1:** Leitura manual de **30 traces reais por semana** alimentando o ciclo `2pitch-mvp` (`SDCA → Ishikawa → PDCA → 5W2H → CMMI`).
- **Liberado apenas na v2 (CMMI Nível 4/5):**
  - `llm_as_a_judge`, dashboards de drift de embeddings e roteamento dinâmico multi-provedor.

---

## 4. Checklist Pré-Produção (Gate `@judith`)
- [ ] `python3 control-plane/validators/run_preprod_gates.py --agents-dir .agents` → `APPROVED`
- [ ] `python3 control-plane/validators/check_eval_datasets.py --evals-dir evals/software-house` → `APPROVED`
- [ ] HITL (`f3`) ativo para ações irreversíveis (pagamentos, exclusões, deploy em produção, disparos externos)
- [ ] Rollback rápido (`v4`) validado `< 5 min` e documentado em `docs/RUNBOOK.md`

