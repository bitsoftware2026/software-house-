# VERT-SAUDE: Perfil Arquitetural & Compliance — Vertical Saúde

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços clínicos e operacionais de saúde (`AudioProntuário`, `NoShowZero`, `PsicoNotes`, `DocInterações`, `NutriPlate`, `LaudoLombar`, `ValidaAtestado`, `FisioVideo`, `PlantãoSwap`, `CalculadoraClear`).
- **Slug oficial:** `saude` *(alias em `projects/landpage/`: `healttech` / `healthtech`)*

### Arquétipos Técnicos Herdados
- `CAP-02` (Voice & Audio AI) + `CAP-03` (Messaging & Triggers) + `CAP-05` (Document & Media Async) + `CAP-01` (Realtime) + `CAP-04` (Cálculos Clínicos Determinísticos) + `ADR-003` (Segurança Global) + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical Saúde

1. **Conformidade Estrita LGPD Art. 11 (Dados Sensíveis de Saúde):**
   - Prontuários, evoluções psicológicas, laudos, exames e áudios de consultas recebem criptografia em trânsito (TLS 1.3) e em repouso por campo sensível, com controle explícito de consentimento do paciente.
2. **Anonimização / Minimização de PII antes de Provedores Externos de IA:**
   - Antes de enviar textos clínicos para LLMs externos (ex.: estruturar evolução no `AudioProntuário` ou `PsicoNotes`), o pipeline deve remover/substituir identificadores diretos do paciente (nome completo, CPF, telefone) e operar sob contratos de API com **zero data retention / zero training**.
3. **Acesso Efêmero a Mídias Clínicas & Responsabilidade Profissional:**
   - Áudios, PDFs e vídeos terapêuticos são servidos apenas via Signed URLs com TTL ≤ 5 min.
   - Toda sugestão assistida por IA (prontuário, laudo, dieta, interação medicamentosa) exibe obrigatoriamente **revisão e aprovação explícita do profissional habilitado** (CRM/CRP/CRN/CREFITO) antes da finalização — a IA é copiloto, nunca prescritor autônomo.
4. **Ecossistema de Cross-Sell Nativo:**
   - Integração segura entre `AudioProntuário`/`PsicoNotes` → `NoShowZero` (agendamento/confirmação) e `DocInterações` (checagem clínica no prontuário) sem duplicar cadastro de pacientes.

