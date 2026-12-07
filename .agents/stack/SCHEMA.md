# Stack Contract Schema — `.agents/stack/`

- **Autor:** `@marco` (Arquiteto de Prompts) & `@rick` (Chief Architect)
- **Auditado por:** `@judith` (Quality Guardian)
- **Objetivo:** Padronizar a declaração de qualquer stack da Software House (**Web**, **Mobile** e **Jogos**) em um contrato tipado e 100% puro da sua linguagem/runtime, consumido automaticamente nas **Fases 3, 4, 5 e 6**.

---

## 1. Perfis Oficiais Disponíveis

| Categoria | Arquivo (`stack_ref`) | Ecossistema Puro | Quando Escolher (`@rick`) |
|---|---|---|---|
| **Web (Python)** | `.agents/stack/web/python.yaml` | **100% Python** (FastAPI + Streamlit + Pydantic v2 + SQLAlchemy + ARQ/Celery) | APIs de IA/Dados, automações, OCR, Voice/Audio pipelines e apps 100% Python. |
| **Web (Node/TS)** | `.agents/stack/web/node.yaml` | **100% TypeScript/Node** (Node.js LTS + Next.js + Zod + Prisma + BullMQ) | Micro-SaaS Web fullstack, LPs Smoke Test, dashboards interativos e APIs Node. |
| **Mobile (App)** | `.agents/stack/mobile/mobile.yaml` | **100% React Native / Expo** (TypeScript Strict + Fabric + MMKV/SQLite + Zod) | Apps iOS/Android cross-platform com suporte offline-first e push notifications. |
| **Jogo (Game)** | `.agents/stack/jogo/jogo.yaml` | **100% Godot 4 / GDScript** (Scene Tree + Godot Physics + GUT Tests) | Jogos 2D/3D independentes (desktop, mobile ou exportação WebAssembly). |

---

## 2. Anatomia Obrigatória do Contrato YAML (5 Blocos)

Todo arquivo em `.agents/stack/{categoria}/{nome}.yaml` **deve** conter exatamente estes 5 blocos raiz:

```yaml
stack_metadata:          # Identificação e vínculo no docs/ADR.md e .context.md
  id: "<categoria>-<nome>"
  category: "web | mobile | jogo"
  purity: "100% <linguagem/engine>"
  version: "1.0"

core_layers:             # Stack executável consumida por @rick, @rj e @carol
  language: "..."
  runtime_or_engine: "..."
  backend_or_logic_framework: "..."
  frontend_or_ui_framework: "..."
  storage_or_database: "..."
  orm_or_persistence: "..."
  schema_validator: "..."       # Obrigatório (PAT-003): validação estrita sem campos extras
  cache_and_queues: "..."       # Apenas bibliotecas nativas do mesmo ecossistema

execution_model:         # Concorrência real da linguagem/engine (zero mistura de runtimes)
  async_io: [...]
  parallel_cpu: [...]
  distributed_or_background: [...]

quality_and_ci_gates:    # Comandos exatos lidos por @daryl (CI/CD) e @judith (Quality Gate)
  lint_cmd: "..."
  typecheck_cmd: "..."
  test_cmd: "..."
  coverage_min: 95
  build_cmd: "..."
  sast_tool: "semgrep"

security_defaults:       # Herança obrigatória do ADR-003 e PAT-003
  db_naming: "snake_case"
  money_type: "BIGINT_CENTS | DECIMAL"
  secrets_source: "env_server_only"
  auth_storage: "http_only_cookie | secure_keystore"
```

---

## 3. Como Integrar em Qualquer Projeto (Web, App ou Jogo)

1. **Declaração na Fase 3 (`@rick`):** No topo de `docs/ADR.md`, `docs/SDD.md` e `.context.md`, declarar:
   - **Projeto Monostack (100% na mesma linguagem):**
     ```yaml
     stack_ref: ".agents/stack/web/node.yaml"   # ou web/python.yaml | mobile/mobile.yaml | jogo/jogo.yaml
     ```
   - **Projeto Multi-Stack (Composição por Camada — sem criar YAML híbrido):**
     ```yaml
     stack_ref:
       backend: ".agents/stack/web/python.yaml"   # Território @rj (backend/)
       frontend: ".agents/stack/web/node.yaml"    # Território @carol (frontend/)
       contract_bridge: "OpenAPI 3.0 (FastAPI /openapi.json -> schemas Zod/TS)"
     ```
     *(Aplica-se igualmente a `backend: web/python.yaml` + `mobile: mobile/mobile.yaml` ou `backend: web/node.yaml` + `jogo: jogo/jogo.yaml`.)*
2. **Execução na Fase 5 (`@carol`, `@rj`, `@daryl`):**
   - Cada dev consome **apenas** o `stack_ref` do seu território (`@rj` → `backend`, `@carol` → `frontend`/`mobile`);
   - `@daryl` lê `quality_and_ci_gates` de cada camada declarada e monta jobs paralelos no `.github/workflows/ci-cd.yml` (`PAT-008`, total < 5 min).
3. **Auditoria na Fase 6 (`@judith`):**
   - Audita cada diretório pela régua do seu respectivo `stack_ref` e valida a integridade da `contract_bridge` (Pydantic ↔ OpenAPI 3.0 ↔ Zod).
4. **Adicionar Nova Stack Futura:** Basta criar `.agents/stack/{categoria}/{nova}.yaml` seguindo os 5 blocos acima — nenhum agente precisa ser reescrito.

