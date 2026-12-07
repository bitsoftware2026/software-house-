# VERT-COMTECH: Perfil Arquitetural & Compliance — Vertical ComTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de comunicação comercial, Voice AI, atendimento omnichannel, mensageria direta e telefonia (`VoiceSDR`, `GhostAudio`, `AudioInterativo`, `ComunidadeSentinel`, `WaveClip`, `AutoDM`, `OmniDesk`, `MeetRecap`, `DIDCloak`, `FlashRCS`).
- **Slug oficial:** `comtech`

### Arquétipos Técnicos Herdados
- `CAP-01` (Realtime & Omnichannel) + `CAP-02` (Voice & Audio AI) + `CAP-03` (Messaging & Triggers) + `CAP-05` (Media Async) + `ADR-003` (Segurança Global) + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical ComTech

1. **Proteção de Reputação de Canais & Anti-Spam:**
   - Toda automação de disparo (WhatsApp, DM, SMS/RCS, Voz) deve aplicar aquecimento/pacing, respeito a janelas de horário comercial e lista de opt-out imediato por `tenant_id`.
2. **Controle Rígido de Custo Variável (Telecom + Voz Neural):**
   - Chamadas de voz neural e disparos de SMS/RCS operam estritamente sob **hard cap de franquia** (`PAT-006`), com corte limpo ou gatilho de pacote extra antes de gerar margem negativa.
3. **Transparência & Gravação de Chamadas/Reuniões:**
   - Micro-serviços que gravam ou transcrevem chamadas (`VoiceSDR`, `MeetRecap`) devem suportar aviso configurável de gravação e retenção controlada de áudios conforme LGPD.
4. **Ecossistema de Cross-Sell Nativo:**
   - Identidade unificada (`PAT-005`) e contratos de evento HMAC (`ADR-003`) priorizando integrações diretas entre os pares de maior LTV (`OmniDesk` ↔ `VoiceSDR`, `AutoDM` ↔ `GhostAudio`, `DIDCloak` ↔ `VoiceSDR`, `ComunidadeSentinel` ↔ `FlashRCS`).

