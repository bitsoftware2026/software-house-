# PAT-005: Multi-Tenancy, Identidade Unificada (SSO) & Entitlements

## Objetivo
Padronizar o isolamento de dados por cliente (`tenant_id`), a autenticação unificada entre micro-serviços da mesma vertical (viabilizando **cross-sell sem fricção**) e o controle dinâmico de acesso a módulos pagos (`Core`, `Order Bumps` e `Upsells`).

---

## 1. Modelo de Domínio Padrão

```text
User (1) ──< Membership (role: owner | admin | member | readonly) >── (1) Tenant (Organization)
                                                                            │
                                                                            ▼
                                                              Subscription / Orders
                                                                            │
                                                                            ▼
                                                              Entitlements (flags + quotas)
```

- **User:** Identidade única do indivíduo (permite SSO entre micro-serviços da mesma vertical).
- **Tenant:** Fronteira absoluta de isolamento de dados (empresa, clínica ou conta solo).
- **Entitlement:** Permissão granular derivada de compras aprovadas pelo `PaymentGatewayAdapter` (`PAT-003`), ex.: `omnidesk:core`, `omnidesk:seats:5`, `voicesdr:upsell`.

---

## 2. Regras de Isolamento de Dados
1. **Isolamento por Serviço:** Cada micro-serviço possui seu próprio banco ou schema.
2. **Filtro Mandatório de Tenant:** Toda tabela de negócio possui coluna `tenant_id NOT NULL` indexada. Consultas no ORM/repositório recebem `tenant_id` exclusivamente do JWT validado (ou Row-Level Security no PostgreSQL).
3. **Sem Vazamento em Chaves Primárias:** Preferir **UUIDv7 / ULID** em recursos expostos na API em vez de inteiros sequenciais (`1, 2, 3`), reduzindo risco de enumeração.

---

## 3. Ciclo de Vida de Entitlements (Integração com Pagamentos)
- **Evento `payment.approved`:** Provisiona ou soma `entitlements` (ex.: ativa flag do Upsell ou incrementa assento/quota do Order Bump) de forma idempotente.
- **Evento `payment.refunded` / `payment.chargeback` / `subscription.canceled`:** Revoga imediatamente os `entitlements` vinculados àquela oferta sem apagar dados históricos dentro do período legal de retenção.
- **Propagação:** Em arquiteturas distribuídas, o token JWT carrega os `entitlements` com TTL curto (≤ 15 min) + endpoint de introspecção/cache Redis invalidado em tempo real no webhook de revogação.

---

## 4. Checklist Pré-Produção (`@backend` & `@judith`)
- [ ] JWT `access_token` ≤ 15 min e `refresh_token` em cookie `HttpOnly; Secure; SameSite=Lax` com rotação.
- [ ] Testes automatizados provam que `tenant A` nunca lê, edita ou deleta registros do `tenant B` (`403`/`404`).
- [ ] Revogação por `payment.refunded` bloqueia o recurso na requisição seguinte (sem esperar expiração longa de sessão).
- [ ] RBAC testado para perfis restritos (ex.: `readonly` / contador / atendente isolado).

