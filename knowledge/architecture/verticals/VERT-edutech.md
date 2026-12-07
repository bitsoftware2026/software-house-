# VERT-EDUTECH: Perfil Arquitetural & Compliance — Vertical EduTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de educação, tutoria IA, avaliação pedagógica, certificação criptográfica, capacitação corporativa e anti-evasão (`GradingTerminal AI`, `FlashcardMatrix AI`, `TutorTerminal 24/7`, `SyllabusEngine AI`, `CertificaHash Terminal`, `SimulaPrep Adaptativo`, `QuestãoForge Terminal`, `AudioStudy Terminal`, `DropoutSentinel AI`, `MicroSkill CLI`).
- **Slug oficial:** `edutech`

### Arquétipos Técnicos Herdados
- `CAP-05` (Document & Media Async) + `CAP-07` (RAG Multi-Tenant `pgvector`) + `CAP-02` (Audio AI) + `CAP-09` (Catálogo/Progresso) + `CAP-10` (Telemetria/Anti-Evasão) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical EduTech

1. **Proteção de Dados de Alunos & Menores (LGPD Art. 14):**
   - Minimização de dados pessoais de estudantes, consentimento configurável por instituição/responsável e anonimização de identificadores de alunos antes de enviar redações ou dúvidas a provedores externos de IA.
2. **Integridade Pedagógica & Certificados Verificáveis:**
   - Certificados (`CertificaHash`) são emitidos com hash criptográfico verificável em endpoint público somente-leitura (`GET /verify/{hash}`), expondo apenas metadados mínimos autorizados.
   - Tutores (`TutorTerminal`) e corretores (`GradingTerminal`) aplicam rubricas estruturadas e proteção contra *prompt injection* em textos enviados por alunos (`CAP-07`).
3. **Proteção de Conteúdo & Quotas em Lote (`PAT-006`):**
   - Apostilas, provas e áudios didáticos são entregues via Presigned URLs efêmeras (`CAP-05`). Correção em lote e geração de flashcards/áudios rodam em workers Redis com **hard cap de créditos por turma/tenant** para evitar estouro de custos de LLM em períodos de prova.
4. **Ecossistema de Cross-Sell Nativo:**
   - Perfil unificado de competências e engajamento conectando `SyllabusEngine` → `QuestãoForge` / `FlashcardMatrix`, `GradingTerminal` + `SimulaPrep` → `DropoutSentinel` e `MicroSkill` → `CertificaHash`.

---

## Guardrails & Verificação (`@judith`)
- [ ] Testes validam defesa contra *prompt injection* em correções/tutoria e isolamento `pgvector` por `tenant_id`.
- [ ] Endpoint público de verificação de certificado não vaza PII indevida nem permite enumeração sequencial (rate limit no Redis).
- [ ] Processamento em lote de provas/áudios roda 100% assíncrono no Redis com hard cap de quota verificado.

