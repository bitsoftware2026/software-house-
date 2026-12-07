---
doc_type: "ACCEPTANCE-CRITERIA"
phase: "Fase 2"
owner_agent: "@rosita"
vertical: "comtech | fintech | saude"
consumes: ["docs/BACKLOG.md", "docs/design.md"]
handoff_to: "@rick, @judith"
acid_status: "DRAFT"
---

# ACCEPTANCE-CRITERIA — Contratos BDD / Gherkin (`1.4.1caso-uso`, `1.6.1flow`)

## Feature 1: <Nome do Fluxo — Vínculo US-01.1>

```gherkin
Funcionalidade: <Descrição objetiva do comportamento>

  Cenário: Happy Path — <caso principal>
    Dado que <pré-condição de estado / tenant autenticado>
    Quando <ação do usuário ou chamada de API>
    Então <resultado binário verificável em CI/CD>

  Cenário: Fluxo de Exceção / Segurança — <borda ou violação>
    Dado que <payload inválido ou acesso cross-tenant>
    Quando <ação executada>
    Então o sistema deve rejeitar com status HTTP/mensagem esperada sem vazar dados
```

---

## [EXIT GATE ACID]
- [ ] Cada User Story P0 de `docs/BACKLOG.md` possui Happy Path + Edge Case / Segurança em Gherkin binário.
- [ ] Todos os critérios são automatizáveis em testes sem falsos positivos.
- [ ] `acid_status` alterado para `READY_FOR_HANDOFF` e `.context.md` atualizado.

