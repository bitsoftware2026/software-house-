# Squad Contract Schema — `.agents/squads/`

- **Autores:** `@marco` (Arquiteto de Prompts) & `@rick` (Chief Architect)
- **Auditado por:** `@judith` (Quality Guardian)
- **Objetivo:** Padronizar o mapeamento de **times multidisciplinares** (Coordenadores, Desenvolvedores, Analistas, Vendedores/Growth e Conteúdo) para seus respectivos agentes, skills, plugins e grafos de execução, preservando isolamento RBAC, RACI e métricas auditáveis.

---

## 1. Catálogo Base de Squads

| Squad (`squad_ref`) | Domínio | Papéis / Agentes Base | Complexidade Típica | North Star / Gate Principal |
|---|---|---|---|---|
| `.agents/squads/produto.yaml` | Coordenação & Discovery | `@morgan`, `@rosita`, `@rick`, `@judith` | Complexo (multi-fase) | Score Gate `≥ 9.0` · Lead time Discovery→SDD |
| `.agents/squads/engenharia.yaml` | Desenvolvimento & SRE | `@carol`, `@rj`, `@daryl` | Complexo (paralelo RBAC) | Cobertura `≥ 95%` · CI `< 5 min` · 0 falhas OWASP |
| `.agents/squads/analistas.yaml` | Dados, BI, QA & Processos | Analista Dados, QA, Processos (`2pitch-mvp`) | Simples → Médio | Acurácia de KPI · Causa-raiz com evidência SQL/Log |
| `.agents/squads/vendas.yaml` | Comercial & Growth | `@glenn`, SDR, Closer, Copy (`copywriting/`) | Simples ou Complexo | Taxa de conversão · CAC/LTV · Aderência de script |
| `.agents/squads/conteudo.yaml` | Redação & Mídia | `redator/*`, `dublagem/*`, `content-production-flow` | Simples → Médio | Consistência de persona · Taxa de aprovação editorial |

---

## 2. Anatomia Obrigatória do Contrato YAML (5 Blocos)

Todo arquivo em `.agents/squads/{nome}.yaml` **deve** conter exatamente estes 5 blocos raiz:

```yaml
squad_metadata:
  id: "engenharia"                        # Identificador único snake_case
  domain: "produto | engenharia | analistas | vendas | conteudo"
  version: "1.0"
  coordinator_agent: "@judith"            # Agente responsável pela orquestração/gate da squad
  escalation_agent: "@rick"               # Escalonamento após falha recorrente ou bloqueio

routing_and_triggers:
  intents:                                # Intenções semânticas (usadas pelo Dispatcher Nível 2)
    - "implementar feature ou micro-servico"
    - "corrigir bug em producao"
  deterministic_triggers:                 # Gatilhos exatos (usados pelo Dispatcher Nível 1 — 0 tokens)
    - "workflow:novo-projeto:phase_5"
    - "git:pull_request:opened"
  complexity_scope: "simple | complex | both"
  min_routing_confidence: 0.85            # Abaixo disso, exige confirmação humana

roster_and_rbac:
  members:
    - agent_ref: ".agents/agents/dev/rj.json"
      handle: "@rj"
      role: "backend_developer"
      write_territory: ["backend/**", "prisma/**", "tests/**"]
    - agent_ref: ".agents/agents/dev/carol.json"
      handle: "@carol"
      role: "frontend_developer"
      write_territory: ["frontend/**", "public/**"]
  shared_skills:                          # Skills comuns à squad (carregadas sob demanda)
    - ".agents/skills/desenvolvimento/ms-security-gateways/SKILL.md"
  cross_squad_handoff_contract: ".agents/workflows/schema-handoff.json"

bound_plugins_and_graphs:
  allowed_plugins:                        # Apenas plugins declarados em .agents/plugins/
    - ".agents/plugins/software-factory/plugin.yaml"
  owned_graphs:                           # Grafos que esta squad pode iniciar ou executar
    - ".agents/graphs/novo-projeto.graph.yaml"
    - ".agents/graphs/nova-feature.graph.yaml"

metrics_and_slos:
  north_star_metric: "pr_approved_first_pass_rate"
  slos:
    min_quality_score: 9.0
    max_rework_rate_pct: 15
    max_tokens_per_run: 120000
    max_lead_time_minutes: 30
  audit_cadence: "per_run | daily | weekly"
```

---

## 3. Regras de Governança e Mapeamento (`@judith` Enforcement)

1. **Fronteira de Território (Zero Sobreposição):** Dois membros da mesma squad (ou squads distintas) **nunca** podem declarar o mesmo `write_territory` em execução paralela.
2. **Acesso Explícito a Plugins (Least Privilege):** Um agente da squad só pode acionar plugins listados em `bound_plugins_and_graphs.allowed_plugins` — e apenas se o plugin também autorizar a squad em seu `security_and_rbac.allowed_squads` (validação bidirecional).
3. **Handoff Entre Squads:** Comunicação entre squads (ex.: `produto` → `engenharia` → `vendas` → `analistas`) ocorre **exclusivamente** via artefato tipado compatível com `.agents/workflows/schema-handoff.json` e registrado no Control Plane.
4. **Roteamento Seguro:** Sempre priorizar `deterministic_triggers` (Nível 1). O roteamento semântico por `intents` (Nível 2) só entra para demandas abertas e trava o `squad_id` antes de carregar qualquer skill ou agente.
5. **Adicionar Nova Squad Futura:** Basta criar `.agents/squads/{nova}.yaml` seguindo os 5 blocos acima e vincular seus agentes, plugins e grafos — nenhum agente existente precisa ser reescrito.

