# Deterministic Graph Contract Schema — `.agents/graphs/`

- **Autores:** `@marco` (Arquiteto de Prompts) & `@rick` (Chief Architect)
- **Auditado por:** `@judith` (Quality Guardian)
- **Objetivo:** Definir o **Grafo Determinístico de Atos e Ações (DAG / State Machine)** executado pelo Control Plane central. Garante que o fluxo, os contratos de entrada/saída, os checklists executáveis e a auditoria crítica de métricas sejam governados por código determinístico — nunca pela discricionariedade do LLM.

---

## 1. Conceitos Fundamentais: Ato, Ação e Gate

- **Ato (Node):** Uma unidade atômica de trabalho no grafo (ex.: gerar PRD, rodar Semgrep, qualificar lead, auditar KPI).
- **Ação (Execution):** Como o ato é executado:
  - `deterministic`: script, CLI, query ou chamada de API (0 tokens de LLM).
  - `cognitive`: chamada a um agente LLM sob contrato estrito (`input_contract` → `output_contract`).
  - `parallel_group`: execução simultânea de nós em territórios RBAC isolados (ex.: `@carol` + `@rj` + `@daryl`).
  - `human_approval`: pausa explícita aguardando aprovação humana.
- **Gate (Checklist Executável):** Conjunto de verificadores que decidem de forma binária (`PASS` / `FAIL`) se o grafo pode avançar para o próximo nó.

---

## 2. Anatomia Obrigatória do Contrato YAML (5 Blocos)

Todo grafo em `.agents/graphs/{nome}.graph.yaml` **deve** conter exatamente estes 5 blocos raiz:

```yaml
graph_metadata:
  id: "novo-projeto-v1"                   # Identificador único versionado
  tier: "simple | complex"
  owner_squad: "produto"
  entry_trigger: "workflow:novo-projeto"
  version: "1.0"

state_and_contracts:
  context_file: ".context.md"
  handoff_schema: ".agents/workflows/schema-handoff.json"
  telemetry_ref: ".agents/telemetry/SCHEMA.md"  # Herda bloqueadores c1, v1, f1, f2 e t1..t4
  pinned_model_snapshot: "gemini-2.5-pro-001"   # v1 (Bloqueador): proibido alias -latest
  global_budget:                                # f1 (Bloqueador): teto rígido de recursão/tempo/custo
    max_steps: 12
    max_tokens: 250000
    max_cost_usd: 2.50
    max_duration_sec: 1800
    max_retries_per_node: 2                     # c2: máx 1–2 tentativas com erro injetado + fallback

nodes:
  - id: "phase_5_backend_impl"
    type: "cognitive"                     # deterministic | cognitive | parallel_group | human_approval
    squad: "engenharia"
    agent: "@rj"                          # Obrigatório quando type == cognitive
    plugin_ref: ".agents/plugins/software-factory/plugin.yaml"
    input_contract: "schemas/task_pr.json"
    output_contract: "schemas/handoff_v1.json"
    node_budget:
      max_tokens: 45000
      timeout_sec: 300
    checklist_gates:
      - id: "rbac_diff_check"
        verifier: "script"                # Hard gate determinístico (exit code 0)
        cmd: "python control-plane/validators/check_rbac_diff.py --agent rj"
      - id: "coverage_min"
        verifier: "metric_threshold"      # Auditoria crítica quantitativa
        metric: "test_coverage_pct"
        operator: ">="
        value: 95
      - id: "quality_rubric"
        verifier: "llm_judge"             # Qualitativo controlado (agente distinto do executor)
        judge_agent: "@judith"
        rubric_ref: "rubrics/backend_quality.yaml"
        min_score: 9.0
    on_pass: "phase_6_quality_gate"
    on_fail: "retry_or_escalate"

  - id: "phase_6_sast_deterministic"
    type: "deterministic"                 # 0 tokens de LLM
    squad: "engenharia"
    plugin_ref: ".agents/plugins/software-factory/plugin.yaml"
    script_cmd: "semgrep --error --config auto backend/ frontend/"
    checklist_gates:
      - id: "zero_critical_vulns"
        verifier: "metric_threshold"
        metric: "sast_critical_count"
        operator: "=="
        value: 0
    on_pass: "END_APPROVED"
    on_fail: "phase_5_backend_impl"

transitions_and_escalation:
  start_node: "phase_5_backend_impl"
  terminal_states: ["END_APPROVED", "END_REJECTED", "END_ESCALATED"]
  circuit_breaker:
    max_consecutive_failures: 3           # Após 3 NEEDS_REFINEMENT -> ESCALATE automático
    escalate_to: "@rick"
    rollback_cmd: "git checkout -- ."     # Ação determinística de contenção se aplicável

audit_and_telemetry:
  audit_log_sink: "control-plane/audit/audit_log.jsonl"
  required_fields:
    - "run_id"
    - "graph_id"
    - "node_id"
    - "squad"
    - "agent"
    - "tokens_used"
    - "latency_ms"
    - "checklist_results"
    - "metrics_snapshot"
    - "decision"
  export_for_learning: true               # Habilita coleta de pares (input, output, gate_score) para evals/ML
```

---

## 3. Os 3 Tipos de Verificadores de Checklist

| Verificador (`verifier`) | Natureza | Quando Usar | Critério de Aprovação |
|---|---|---|---|
| **`script`** | 100% Determinístico | Schema JSON/Zod/Pydantic, `git diff` contra RBAC, lint, typecheck, SAST, migração SQL | `exit_code == 0` |
| **`metric_threshold`** | Quantitativo / SLO | Cobertura `≥ 95%`, p95 `< 200ms`, custo de tokens `≤ budget`, taxa de conversão, acurácia de KPI | Expressão matemática verdadeira (`>=`, `<=`, `==`, `<`, `>`) |
| **`llm_judge`** | Qualitativo Controlado *(v2)* | Clareza de PRD/ADR, aderência a objeção comercial, qualidade de copy/editorial *(na v1, substituir por revisão manual de 30 traces/semana)* | `score >= min_score` usando rubrica fechada e **agente avaliador diferente do executor** |

---

## 4. Regras de Ouro do Grafo (`@judith` Enforcement)

1. **Bloqueadores Absolutos de Pré-Produção (`.agents/telemetry/SCHEMA.md`):** Nenhum grafo executa em produção sem **`c1`** (esquema rígido na entrada/saída), **`v1`** (*version pinning* sem `-latest`), **`f1`** (`max_steps` + timeout + teto de custo/tokens) e **`f2`** (isolamento de dados no banco/RLS, nunca no prompt).
2. **Ações Irreversíveis Exigem HITL (`f3`):** Nós que disparam pagamento, exclusão de dados, deploy em produção ou envio externo devem obrigatoriamente preceder um nó `type: "human_approval"`.
3. **Quem Executa Nunca se Audita:** Em todo gate `llm_judge` (v2), `judge_agent` deve ser estritamente diferente de `node.agent`.
4. **Transição Governada pelo Control Plane:** O LLM retorna apenas o payload do `output_contract`; quem avalia `checklist_gates` e dispara `on_pass` / `on_fail` é o motor determinístico.
5. **Telemetria & PII (`t1..t4`):** Toda execução propaga `trace_id`, mascara PII antes do sink, classifica erros pela taxonomia oficial e grava evento imutável em `audit_log_sink`.

