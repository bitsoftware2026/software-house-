# VERT-MARTECH: Perfil Arquitetural & Compliance — Vertical MarTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de SEO programático, inteligência de sinais outbound, engenharia criativa, grafos de entidade para IA, hubs ABX e retenção (`PSEO Engine`, `SignalOutbound Intelligence`, `AngleForge`, `EntityGraph`, `NarrativeCascade 1-para-30`, `CounterRadar`, `ABXscale`, `EvidenceMine`, `DeepCurator`, `RetentionNudge`).
- **Slug oficial:** `martech`

### Arquétipos Técnicos Herdados
- `CAP-03` (Messaging & Triggers) + `CAP-07` (RAG/Entity Graph `pgvector`) + `CAP-10` (Analytics, Redis Streams & OLAP) + `CAP-05` (Media/Content Async) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical MarTech

1. **Compliance LGPD, Opt-In/Opt-Out & Anti-Spam:**
   - Todo fluxo de outbound, newsletter ou reengajamento (`SignalOutbound`, `DeepCurator`, `RetentionNudge`) obriga lista de supressão/opt-out imediato por `tenant_id`, registro de base legal e *pacing* por domínio/canal (`CAP-03`).
2. **Resiliência a Rate Limits de APIs Externas & Scraping Ético:**
   - Integrações com plataformas de anúncios, search consoles, CRMs e feeds operam exclusivamente em workers assíncronos Redis com **rate limiting por conta/provedor**, *exponential backoff + jitter* e **circuit breaker** (`ADR-004`) para impedir banimento de chaves.
3. **Separação OLTP vs. OLAP para Atribuição & PSEO em Escala:**
   - Eventos de clique, UTM, leitura e conversão entram via **Redis Streams** em tabelas particionadas do PostgreSQL (`CAP-10`), enquanto páginas programáticas (`PSEO Engine`, `ABXscale`) usam cache Edge/Redis com invalidação controlada e zero marca registrada indevida (*Brand-Neutral*).
4. **Ecossistema de Cross-Sell Nativo:**
   - Grafo compartilhado de ICP, sinais e provas sociais conectando `EvidenceMine` + `CounterRadar` → `AngleForge` / `NarrativeCascade`, `SignalOutbound` → `ABXscale` e `PSEO Engine` → `EntityGraph`.

---

## Guardrails & Verificação (`@judith`)
- [ ] Telemetria de funil/UTM usa ingestão assíncrona via Redis Streams e bloqueia PII em claro (`CAP-10`).
- [ ] Disparos respeitam opt-out imediato e limites de cadência por tenant; credenciais de Ads/CRM cifradas em AES-256-GCM.
- [ ] Chamadas a APIs externas possuem timeout, circuit breaker e quota de IA validados (`ADR-004` / `PAT-006`).

