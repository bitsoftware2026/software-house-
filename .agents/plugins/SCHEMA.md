# Plugin & System Contract Schema — `.agents/plugins/`

- **Autores:** `@marco` (Arquiteto de Prompts) & `@rick` (Chief Architect)
- **Auditado por:** `@judith` (Quality Guardian)
- **Objetivo:** Padronizar **sistemas simples e complexos** (integrações, CLIs, conectores CRM/BI, pipelines de mídia e fábricas de código) como plugins plugáveis, tipados e auditáveis, consumidos pelo Control Plane sob RBAC, `ADR-003` (Segurança/Multi-Tenant) e `ADR-004` (PostgreSQL + Redis).

---

## 1. Classificação de Sistemas: Tier 1 (Simples) vs. Tier 2 (Complexo)

| Dimensão | Tier 1 — Sistema Simples (`tier: "simple"`) | Tier 2 — Sistema Complexo (`tier: "complex"`) |
|---|---|---|
| **Padrão de Execução** | Reativo / Linear (`1 Trigger → Script → 1 Agente → Validador`) | Orquestrado / Stateful (`DAG com paralelismo, branches, retry e rollback`) |
| **Exemplos** | Qualificar lead no CRM, gerar variação de copy, rodar query BI read-only, validar PR isolado | `novo-projeto` (Pitch → Deploy), funil completo de vendas + checkout, ciclo `PDCA` multi-squad |
| **Estado** | Stateless (entrada → saída idempotente) | Stateful (persiste `.context.md`, checkpoints e `audit_log`) |
| **Custo & Latência** | Baixo (`< 15s`, budget enxuto de tokens) | Controlado por nó e por `global_budget` no grafo |

---

## 2. Anatomia Obrigatória do Contrato YAML (5 Blocos)

Todo plugin em `.agents/plugins/{nome}/plugin.yaml` **deve** conter exatamente estes 5 blocos raiz:

```yaml
plugin_metadata:
  id: "crm-outbound"                      # Identificador único kebab-case
  tier: "simple | complex"
  category: "engineering | crm_sales | analytics_bi | content_media | ops_finops"
  owner_squad: "vendas"                   # Squad dona da manutenção do plugin
  version: "1.0"

capabilities_and_io:
  actions:
    - name: "fetch_lead_context"
      mode: "deterministic"               # deterministic (script/API) | cognitive (LLM)
      idempotent: true
      input_schema_ref: "schemas/lead_id.json"
      output_schema_ref: "schemas/lead_context.json"
    - name: "draft_qualification_pitch"
      mode: "cognitive"
      idempotent: false
      input_schema_ref: "schemas/lead_context.json"
      output_schema_ref: "schemas/pitch_payload.json"

execution_runtime:
  adapter_type: "cli_script | api_webhook | mcp_tool | db_readonly | workflow_pack"
  deterministic_scripts:                  # Scripts executados pelo Control Plane (0 tokens)
    - id: "fetch_lead"
      cmd: "python scripts/fetch_lead.py --lead-id {lead_id}"
      timeout_sec: 15
    - id: "validate_pitch_compliance"
      cmd: "python scripts/check_claims.py --input {payload_path}"
      timeout_sec: 10
  stack_ref: ".agents/stack/web/python.yaml"  # Opcional: vínculo com stack pura

security_and_rbac:
  allowed_squads: ["vendas", "analistas"] # Validação bidirecional com .agents/squads/*.yaml
  secrets_env_keys: ["CRM_API_KEY"]       # Apenas nomes de variáveis de ambiente (zero secrets no YAML)
  data_classification: "public | internal | pii | financial"
  tenant_isolation_required: true         # f2 (Bloqueador): RLS no Postgres + tenant_id em SQL/pgvector/Redis
  strict_io_schema_required: true         # c1 (Bloqueador): Pydantic extra="forbid" ou Zod .strict()
  irreversible_action_hitl: false         # f3: true exige aprovação humana antes da execução
  read_only: false                        # true para conectores analíticos/BI (proteção de escrita)

telemetry_and_finops:
  max_latency_ms: 15000
  max_tokens_per_call: 8000               # 0 para ações puramente determinísticas
  rate_limit_rpm: 60
  emitted_metrics:                        # Métricas obrigatórias enviadas ao Audit Log
    - "action_latency_ms"
    - "validation_pass_rate"
    - "token_cost_usd"
```

---

## 3. Regras Inegociáveis de Plugins (`ADR-003` & `PAT-003/006`)

1. **Zero Segredos no Contrato:** `secrets_env_keys` lista **apenas** o nome da variável de ambiente injetada server-side pelo Control Plane. Jamais salvar chaves, tokens ou URLs autenticadas no YAML.
2. **Isolamento Multi-Tenant Obrigatório:** Quando `tenant_isolation_required: true`, toda chamada de script/API/query do plugin deve receber `tenant_id` explícito e validado fora do LLM.
3. **Separação Determinístico vs. Cognitivo:** Tudo que pode ser feito por script/API/validador (`mode: "deterministic"`) **não pode** ser delegado ao LLM.
4. **Validação Bidirecional de Acesso:** O Control Plane bloqueia a execução se a squad não listar o plugin em `allowed_plugins` **ou** se o plugin não listar a squad em `allowed_squads`.
5. **Desacoplamento de Fornecedor:** Plugins que falam com gateways de pagamento, CRMs ou LLMs devem encapsular o provedor atrás de um adaptador (`PaymentGatewayAdapter`, `CRMAdapter`), preservando portabilidade sem alterar grafos ou agentes.

