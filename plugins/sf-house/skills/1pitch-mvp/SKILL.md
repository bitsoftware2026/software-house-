---
name: 1pitch-mvp
description: Roteador modular (Progressive Disclosure) das 16 micro-skills de Product Discovery "Do Zero ao MVP" (Estratégia, CSD, Requisitos, RICE, Casos de Uso, Épicos, North Star e Glossário), integradas às Fases 0, 1 e 2 da Software House (@morgan e @rosita).
---

# Skill Roteadora: Do Zero ao MVP (`1pitch-mvp`)

## 1. Princípio de Carregamento Progressivo (Zero Context Dilution)
**NUNCA** carregue as 16 sub-skills simultaneamente. Cada agente carrega **apenas as sub-skills da sua fase (RBAC/RACI)** para produzir entregáveis atômicos (ACID) que alimentam a fase seguinte.

---

## 2. Roteamento Oficial por Fase e Agente

### Fase 0 — Ideação, Domínio & Pitch (`@morgan` + Founder)
Carregar sob demanda para transformar ideia bruta em `docs/PITCH.md` (+ `docs/DOMINIO.md`):
- `1.1estrategia-negocios/1.1.1produto/SKILL.md` — Definição de proposta de valor e problema central.
- `1.1estrategia-negocios/1.1.2Canva/SKILL.md` — Business/Lean Canvas.
- `1.1estrategia-negocios/1.1.3TAM-SAM-SOM/SKILL.md` — Dimensionamento de mercado.
- `1.2requisito-problema/1.2.1CSD/SKILL.md` — Matriz CSD (Certezas, Suposições, Dúvidas) para guiar o Smoke Test.
- `1.6base-apoio/1.6.3glossario/SKILL.md` — Glossário / Linguagem Ubíqua (base para entidades `snake_case` do `@rick`).

### Fase 1 — Estratégia de Produto, Unit Economics & Growth (`@morgan`)
Carregar em conjunto com `ms-discovery-growth` (`PAT-004`, `PAT-009`) para emitir `docs/PRD.md` e `docs/GROWTH.md`:
- `1.1estrategia-negocios/1.1.4contabilidade/SKILL.md` — Unit Economics, margem, CAC, LTV e Payback.
- `1.2requisito-problema/1.2.2avaliacao/SKILL.md` — Avaliação crítica de viabilidade e riscos.
- `1.5metricas-resultado/1.5.1norte-estrela/SKILL.md` — Definição da North Star Metric.
- `1.5metricas-resultado/1.5.2arvore/SKILL.md` — Árvore de Métricas / Oportunidades.
- `1.5metricas-resultado/1.5.3produto/SKILL.md` — KPIs operacionais do produto.

### Fase 2 — Requisitos, Priorização RICE, Épicos & BDD (`@rosita`)
Carregar em conjunto com `ms-discovery-growth` para emitir `docs/EPICO.md`, `docs/BACKLOG.md` e `docs/ACCEPTANCE-CRITERIA.md`:
- `1.2requisito-problema/1.2.3requisitos/SKILL.md` — Requisitos Funcionais e Não-Funcionais.
- `1.3prioridade/1.3.1rice/SKILL.md` — Priorização RICE para cortar *scope creep* do MVP.
- `1.4entrega/1.4.1caso-uso/SKILL.md` — Casos de Uso e fluxos de exceção (insumo direto do Gherkin).
- `1.4entrega/1.4.2epico/SKILL.md` — Fatiamento em Épicos e User Stories.
- `1.6base-apoio/1.6.1flow/SKILL.md` — Fluxos de usuário (*User Flows*).
- `1.6base-apoio/1.6.2produto/SKILL.md` — Consolidação de escopo de produto.

---

## 3. Fronteira de Isolamento (Handoff Fase 2 → Fase 3)
- `@rick`, `@judith`, `@carol`, `@rj` e `@daryl` **não carregam `1pitch-mvp`**.
- Eles recebem exclusivamente os artefatos ACID consolidados em `docs/` (`PITCH.md`, `PRD.md`, `GROWTH.md`, `EPICO.md`, `BACKLOG.md`, `ACCEPTANCE-CRITERIA.md`) e executam a engenharia pelas skills `ms-architecture-archetypes`, `ms-security-gateways` e `ms-scale-ops-finops`.

