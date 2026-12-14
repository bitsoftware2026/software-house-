# GenAI Telemetry & Pre-Production Readiness Schema — `.agents/telemetry/`

- **Autores:** `@marco` (Arquiteto de Prompts) & `@rick` (Chief Architect)
- **Auditado por:** `@judith` (Quality Guardian)
- **Objetivo:** Padronizar o contrato de **GenAI Telemetry** e a régua de **Pré-Produção de Sistemas de IA (RAG & Agentes)** nos 5 pilares (`Contratos`, `Evals Mínimos`, `Telemetria`, `Versionamento` e `Contenção de Falhas`), separando **Bloqueadores Absolutos (v1)** do que entra como **Automação Avançada (v2)**.

---

## 1. Matriz de Pré-Produção (20 Controles em 5 Pilares)

### Bloqueadores Absolutos — Zero Exceção (Gate Binário de Produção)
Sem estes 4 controles ativos e validados por código/banco, o deploy é **bloqueado automaticamente** (`END_REJECTED`):

| ID | Pilar | Controle Obrigatório | Risco Mitigado |
|---|---|---|---|
| **`c1`** | Contratos | Validar entradas e saídas estruturadas por esquema rígido (**Pydantic `extra="forbid"`**, **Zod `.strict()`** ou JSON Schema) em toda resposta do modelo e argumento de ferramenta | Injeção de campos, quebra silenciosa de payload e alucinação de argumentos |
| **`v1`** | Versionamento | Fixar snapshot exato do modelo (**version pinning**); proibir aliases flutuantes (`-latest`) em produção; toda troca de versão passa pelo Golden Dataset | Regressão silenciosa causada por atualização invisível do provedor |
| **`f1`** | Contenção de Falhas | Impor limites rígidos de recursão (`max_steps`), timeout por tool e teto de tokens/custo por execução/sessão | Loop infinito de agente e fatura descontrolada (FinOps `PAT-006`) |
| **`f2`** | Contenção de Falhas | Garantir isolamento de dados na camada de banco (**PostgreSQL RLS** + filtro obrigatório `tenant_id` em SQL/`pgvector`/Redis) — **nunca** via instrução no prompt | Vazamento cross-tenant (`ADR-003` / `PAT-005`) |

---

### Catálogo Completo dos 5 Pilares (`c1..f4`)

| Pilar | ID | Controle | Obrigatoriedade |
|---|---|---|---|
| **Contratos** | `c1` | Validação de entradas e saídas por esquema rígido (Pydantic/Zod/JSON Schema) | **Bloqueador v1** |
| | `c2` | Tratamento explícito de falha de parsing ou recusa: retry limitado (máx. 1–2x com erro injetado) + fallback determinístico | Obrigatório v1 |
| | `c3` | Isolar regras de negócio determinísticas fora do prompt (cálculos, permissões, estados e filtros em código/SQL) | Obrigatório v1 |
| | `c4` | Contratos de ferramentas sem ambiguidade (nomes, tipos, enums, erros claros; zero tools sobrepostas para a mesma ação) | Obrigatório v1 |
| **Evals Mínimos** | `e1` | Versionar Golden Dataset enxuto no repo (30–50 casos reais: caminho feliz, bordas e fora de escopo) | Obrigatório v1 |
| | `e2` | Medir recuperação (RAG Top-K) ou escolha de ferramenta (Agentes + args) separadamente da geração | Obrigatório v1 |
| | `e3` | Rodar smoke test adversarial pré-deploy (prompt injection, tentativa de vazamento de contexto, entradas vazias/malformadas) | Obrigatório v1 |
| | `e4` | Configurar trava de regressão no CI/CD (bloquear deploy se cair asserção determinística ou taxa crítica de erro) | Obrigatório v1 |
| **Telemetria** | `t1` | Propagar `trace_id` ponta a ponta correlacionando entrada, chunks recuperados, tool calls, resposta final e versão ativa | Obrigatório v1 |
| | `t2` | Registrar custo (tokens in/out) e latência por etapa (TTFT, busca vetorial, latência de tools e P95 total) | Obrigatório v1 |
| | `t3` | Aplicar mascaramento de PII antes de gravar logs/traces (CPF, e-mails, tokens de API, credenciais) | Obrigatório v1 |
| | `t4` | Taxonomizar erros operacionais em categorias rastreáveis (`provider_timeout`, `rate_limit_429`, `schema_error`, `tool_failure`, `guardrail_triggered`) | Obrigatório v1 |
| **Versionamento** | `v1` | Fixar snapshot exato do modelo (`version pinning`), proibindo `-latest` em produção | **Bloqueador v1** |
| | `v2` | Versionar prompts, templates, `temperature`, `top_p` e schemas de tools junto com o código (commit/tag imutável) | Obrigatório v1 |
| | `v3` | Acoplar versão do modelo de embedding à versão do índice vetorial (`pgvector`) para evitar mistura silenciosa | Obrigatório v1 |
| | `v4` | Validar procedimento de rollback rápido (reverter prompt, modelo ou feature flag em minutos sem redeploy complexo) | Obrigatório v1 |
| **Contenção de Falhas** | `f1` | Limites rígidos de recursão (`max_steps`), timeout por tool e teto de tokens/custo por sessão | **Bloqueador v1** |
| | `f2` | Isolamento de dados no banco (PostgreSQL RLS + `tenant_id` obrigatório em consultas vetoriais/Redis), nunca no prompt | **Bloqueador v1** |
| | `f3` | Aprovação humana (HITL) obrigatória antes de ações irreversíveis (pagamentos, exclusões, produção, disparos externos) | Obrigatório v1 |
| | `f4` | Fallback de provedor e degradação graciosa (rota secundária ou resposta controlada em indisponibilidade / `429`) | Obrigatório v1 |

---

## 2. Fronteira de Maturidade: v1 (Manual & Determinístico) vs. v2 (Automatizado)

Para evitar *overengineering* antes de ter volume real em produção:

- **Na v1 (Produção Enxuta):**
  - **100% ativo:** Os 4 bloqueadores (`c1`, `v1`, `f1`, `f2`) + telemetria estruturada (`t1..t4`) + Golden Dataset determinístico (`e1..e4`).
  - **Ritual Semanal Manual:** Ler **30 traces reais por semana** (amostragem de falhas + bordas) vale mais do que qualquer painel automatizado.
- **Adiado para v2 (Quando houver escala real):**
  - Avaliação semântica contínua com **LLM-as-a-Judge**;
  - Dashboards sofisticados de **drift de embeddings**;
  - **Roteamento dinâmico multi-provedor** baseado em ML/latência em tempo real.

---

## 3. Anatomia Obrigatória do Contrato YAML (5 Blocos)

Todo arquivo em `.agents/telemetry/{servico-ou-squad}.telemetry.yaml` **deve** conter exatamente estes 5 blocos raiz:

```yaml
telemetry_metadata:
  id: "genai-telemetry-core"
  maturity_stage: "v1_manual_review | v2_automated"
  owner_squad: "engenharia"
  version: "1.0"

hard_blockers_v1:                         # Zero exceção — falha aqui bloqueia CI/Deploy
  c1_strict_schema_validation:
    enabled: true
    validator: "pydantic_forbid | zod_strict | json_schema"
    parse_retry_max: 2                    # c2: máx 1–2 retries com erro injetado
    deterministic_fallback: "return_safe_error_payload"
  v1_model_version_pinning:
    allow_floating_aliases: false         # Proibido -latest
    pinned_llm_snapshot: "gemini-2.5-pro-001"
    pinned_embedding_snapshot: "text-embedding-004"
    vector_index_version: "pgvector_v1_768d"  # v3: acoplado ao modelo de embedding
  f1_execution_limits:
    max_steps: 8
    tool_timeout_sec: 15
    max_tokens_per_session: 40000
    max_cost_usd_per_session: 0.50
  f2_database_isolation:
    enforce_postgres_rls: true
    require_tenant_id_in_vector_query: true
    prompt_based_isolation_forbidden: true

trace_and_pii_contract:                   # t1..t4
  propagate_trace_id_header: "X-Trace-Id"
  stage_latencies_ms: ["ttft", "vector_search", "tool_execution", "total_p95"]
  pii_scrubber_before_sink:
    enabled: true
    redact_patterns: ["cpf", "email", "api_key", "bearer_token", "credit_card"]
  error_taxonomy:
    - "provider_timeout"
    - "rate_limit_429"
    - "schema_error"
    - "tool_failure"
    - "guardrail_triggered"
  sink: "control-plane/audit/traces.jsonl"

evals_and_rollback:                       # e1..e4 + v2 + v4 + f3 + f4
  golden_dataset_ref: "evals/golden_set.jsonl"  # 30–50 casos versionados no repo
  separate_retrieval_or_tool_eval: true   # e2
  adversarial_smoke_test_ref: "evals/adversarial_smoke.jsonl"  # e3
  ci_regression_gate: true                # e4
  hitl_required_actions: ["payment", "delete_data", "prod_deploy", "external_broadcast"]  # f3
  provider_fallback_mode: "graceful_degradation | secondary_pinned_model"  # f4
  rollback_mechanism: "git_tag_or_feature_flag_lt_5min"  # v4

review_cadence:
  v1_weekly_manual_trace_review:
    enabled: true
    traces_per_week: 30
    owner_roles: ["@judith", "@rick", "analista_dados"]
  v2_advanced_automation:
    llm_as_a_judge: false                 # Habilitar apenas na v2
    embedding_drift_dashboard: false      # Habilitar apenas na v2
    dynamic_multi_provider_router: false  # Habilitar apenas na v2
```

---

## 4. Integração com `.agents/squads/`, `.agents/plugins/` e `.agents/graphs/`

1. **No `plugins/SCHEMA.md`:** Toda ação `cognitive` herda `c1` (esquema rígido), `c4` (tool sem ambiguidade) e `f2` (isolamento no banco/tenant).
2. **No `graphs/SCHEMA.md`:** Todo grafo herda `f1` (`max_steps`, `timeout`, `max_cost_usd`), `v1` (`pinned_llm_snapshot`), `f3` (`human_approval` para ações irreversíveis) e `t1..t4` (`trace_id`, PII scrubbing e taxonomia de erro).
3. **Na Auditoria (`@judith`):** Na v1, o Quality Gate valida os 4 bloqueadores de forma **100% determinística** (via script) e agenda a revisão manual de **30 traces reais/semana**; `llm_judge` só é promovido a gate automatizado na v2.

