---
name: carol-04-system-organism-architecture
description: Arquitetura de frontend orientada ao Modelo Organismo (Átomos -> Moléculas -> Organismos -> Sistemas) e Teoria Geral dos Sistemas (Sistema Abstrato, Físico, Fechado e Aberto) para aplicações web da Software House (@carol).
---

# Sub-Skill Core: Modelo Organismo & Teoria de Sistemas (`carol-04-system-organism-architecture`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `PAT-001` (Clean Architecture / Fronteiras Limpas), `PAT-009` (Onboarding & Lifecycle de Produto), `CAP-01..10`, `docs/SDD.md`.
- **Aplica-se a:** `web/node.yaml` e `web/python.yaml` (aplicações web reais da Software House).

## 2. Padrão Canônico: Os 4 Sistemas & o Modelo Organismo
Todo software frontend da casa é organizado separando explicitamente **natureza** (Abstrato vs. Físico) e **fronteira de I/O** (Fechado vs. Aberto), estruturado em camadas orgânicas:

1. **Sistema Abstrato (Contratos, Regras & Definições Puras):**
   - Vive em `contracts/` e `domain-ui/`: schemas `Zod`/`Pydantic`, tipos gerados do `OpenAPI 3.0`, máquinas de estado de interface (FSM), regras de permissão visual (`entitlements`) e tokens de design.
   - **Propriedade:** Não conhece DOM, navegador, React, Streamlit nem rede.
2. **Sistema Físico (Execução, Renderização & Infra de Runtime):**
   - Vive em `components/`, `app/` ou `pages/`: árvores DOM/HTML renderizadas, memória RAM volátil do processo/navegador, assets otimizados e adaptadores reais de HTTP/WebSocket/SSE.
   - **Propriedade:** Consome o Sistema Abstrato e traduz contratos em interface tangível e responsiva.
3. **Sistema Fechado (Núcleo Determinístico — Zero Efeito Colateral):**
   - Composto por **Átomos** (`Button`, `Input`, `Badge`, `CurrencyDisplay`), **Moléculas** (`FormField`, `MetricCard`, `SearchBar`) e funções puras (formatação de centavos `BIGINT → R$`, validadores locais, máquinas de estado puras).
   - **Regra:** Recebe props/inputs imutáveis e devolve sempre a mesma saída/evento; **zero `fetch`/`httpx`**, zero acesso a storage global, 100% testável em milissegundos.
4. **Sistema Aberto (Fronteira de Troca com o Ambiente & Homeostase):**
   - Composto por **Organismos** (`OrderCheckoutFlow`, `TenantAuditTable`, `RagChatWorkspace`) e **Sistemas/Páginas** que trocam dados com o ambiente externo (API REST do `@rj`, streams SSE/WS, eventos de usuário, telemetria `lifecycle.*` sem PII do `PAT-009`).
   - **Homeostase (Auto-regulação):** Toda entrada/saída na fronteira aberta é validada por schema estrito (Sistema Abstrato), protegida por timeout/abort controller, tratamento RFC 9457, *Error Boundary* isolando falhas por organismo e limpeza completa de memória volátil no logout/troca de tenant.

```text
[Sistema Abstrato: OpenAPI / Zod-Pydantic / FSM / Tokens]
          │
          ├──► [Sistema Fechado: Átomos + Moléculas + Funções Puras (0 I/O)]
          │
          └──► [Sistema Aberto: Organismos + Páginas (API, SSE/WS, lifecycle.*)]
                       │
                       └──► [Sistema Físico: DOM / Browser / Runtime Volátil]
```

## 3. Anti-Patterns (NUNCA)
- Fazer chamadas `fetch`/`httpx` dentro de Átomos ou Moléculas (quebra o isolamento do Sistema Fechado).
- Misturar lógica de negócio crítica (cálculo de preço final, regra tributária, permissão real) no Sistema Físico do browser em vez de consumir a verdade do backend.
- Deixar falha de um Organismo derrubar a aplicação inteira por ausência de isolamento de erro (homeostase).
- Emitir telemetria `lifecycle.*` contendo PII (nome, CPF, e-mail, telefone).

## 4. Gate Determinístico (`@judith`)
- [ ] Átomos, Moléculas e formatadores puros (Sistema Fechado) possuem 0 imports de cliente HTTP ou estado global de sessão.
- [ ] Organismos (Sistema Aberto) validam entradas/saídas via schemas do Sistema Abstrato e isolam falhas sem quebrar a página inteira.
- [ ] Fluxos de ativação emitem eventos `lifecycle.*` (`PAT-009`) 100% livres de PII.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Tela de aprovação de workflow (`CAP-08`) com histórico e ação de aprovar/rejeitar.
- **Saída:** `contracts/workflow.ts` (Abstrato: schemas Zod + transições) → `atoms/StatusBadge.tsx` + `molecules/TransitionRow.tsx` (Fechado: puros) → `organisms/ApprovalWorkspace.tsx` (Aberto: chama API com `Idempotency-Key`, trata `409 Conflict` e isola erro em boundary).

