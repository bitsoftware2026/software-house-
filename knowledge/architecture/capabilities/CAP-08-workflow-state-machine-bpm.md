# CAP-08: Arquétipo de Arquitetura — Workflow, State Machine & SLA

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Processos de negócio de longa duração — aprovações multi-nível, prazos judiciais, fechamento contábil, ordens de serviço, protocolos governamentais e fluxos de logística — quebram rapidamente quando controlados por campos soltos de `status` espalhados em `if/else` sem validação formal de transições, trilha de auditoria ou controle de SLA.

### Micro-Serviços Aplicáveis
- **GovTech & LegalTech:** tramitação de licitações, aprovações, assinatura de peças e controle de prazos fatais
- **Accountech, LogTech & AutoTech:** fechamento mensal, ocorrências de entrega e ordens de serviço de oficina

---

## Decisão Arquitetural (PostgreSQL + Redis)

1. **Máquina de Estados Determinística (FSM) no Domínio:**
   - Toda entidade de fluxo possui grafo explícito de transições permitidas (`from_state → event → to_state`), validado por matriz declarativa e permissões RBAC do ator (`role` + `tenant_id`). Transições inválidas retornam `409 Conflict` ou `422 Unprocessable Entity`.
2. **Concorrência Segura & Trilha Imutável no PostgreSQL:**
   - Atualizações de estado usam *optimistic locking* (`version = version + 1`) ou `SELECT ... FOR UPDATE`, evitando que dois aprovadores executem transições conflitantes simultaneamente.
   - Toda mudança grava um registro *append-only* em `workflow_transitions` (`tenant_id`, `instance_id`, `from_state`, `to_state`, `actor_id`, `reason`, `metadata_json`, `created_at`).
3. **Timers de SLA & Escalonamento via Redis:**
   - Prazos, lembretes e vencimentos de SLA são agendados em filas atrasadas do **Redis (BullMQ delayed jobs / ARQ defer)** com chave determinística de cancelamento caso a etapa seja concluída antes do vencimento.
4. **Regras de Negócio Separadas de Efeitos Colaterais:**
   - Efeitos colaterais pós-transição (notificações, geração de PDF, webhooks) são disparados via `outbox_events` (`CAP-06`), garantindo que falhas externas nunca corrompam o estado do workflow.

---

## Guardrails & Verificação (`@judith`)
- [ ] Testes unitários validam 100% das transições válidas e rejeição determinística de transições proibidas (`409`/`422`).
- [ ] Teste de concorrência comprova que 2 aprovações simultâneas na mesma etapa resultam em 1 sucesso e 1 conflito controlado.
- [ ] Toda transição gera registro imutável em `workflow_transitions` com `actor_id` e `tenant_id`.
- [ ] Conclusão antecipada da etapa cancela ou torna no-op o timer de SLA pendente no Redis.

