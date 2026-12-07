# VERT-CRIATECH: Perfil Arquitetural & Compliance — Vertical CriaTech

## Status
Aceito (v1.0) — Perfil de Vertical (`knowledge/architecture/verticals/`)

## Escopo da Vertical
Micro-serviços de produção criativa com IA generativa, consistência biométrica, repurposing multiformato, dublagem neural, motion procedural e compliance de mídia (`BiometricSeed Studio`, `MatrixClip 1-para-12`, `VoiceLine Neural`, `StoryScript 0-60s`, `AvatarForge Express`, `VisualBroll Generativo`, `ThumbCrafter CTR Engine`, `AudioClean Master`, `MotionPack Procedural`, `ComplianceZip Guardian`).
- **Slug oficial:** `criatech`

### Arquétipos Técnicos Herdados
- `CAP-05` (Document & Media Async) + `CAP-02` (Voice & Audio AI) + `CAP-06` (Outbox & Pipeline Multi-Etapa) + `CAP-10` (Telemetria de Retenção/CTR) + `ADR-003` + `ADR-004` (PostgreSQL + Redis).

---

## Decisões Exclusivas da Vertical CriaTech

1. **Hard Caps Rígidos de GPU, Renderização & Mídia Generativa (`PAT-006`):**
   - Geração de vídeo, avatar, voz neural e imagem tem custo marginal alto. Todo job debita créditos **atomicamente no PostgreSQL** antes de entrar na fila Redis, com *hard cap* estrito por tenant, cancelamento seguro e cache de assets idênticos por hash de prompt/seed.
2. **Consentimento Biométrico, Direitos Autorais & Watermark:**
   - Clonagem de voz (`VoiceLine`), rostos/seeds biométricas (`BiometricSeed`, `AvatarForge`) exigem registro auditável de consentimento do titular (LGPD Art. 11 — dado biométrico sensível), armazenamento privado por tenant e suporte a metadados de procedência/watermark.
3. **Pipeline 100% Assíncrono para Mídia Pesada:**
   - Uploads/downloads de vídeo e áudio trafegam direto entre cliente e Object Storage via **Presigned URLs** (`CAP-05`), nunca passando pela memória da API. Renderizações (`MatrixClip`, `MotionPack`, `AudioClean`) rodam em workers isolados com progresso via SSE/WebSocket ou polling e política de expiração de arquivos temporários (TTL).
4. **Ecossistema de Cross-Sell Nativo:**
   - Biblioteca unificada de persona canônica e assets conectando `StoryScript` → `BiometricSeed` / `AvatarForge` → `VisualBroll` / `MotionPack` → `MatrixClip 1-para-12` → `VoiceLine` / `ThumbCrafter` → `ComplianceZip`.

---

## Guardrails & Verificação (`@judith`)
- [ ] Nenhum upload/render de vídeo ou áudio bloqueia a thread HTTP da API; mídia validada por *magic bytes* e limite de tamanho.
- [ ] Teste automatizado comprova débito atômico de créditos antes do enfileiramento e bloqueio `402`/`429` quando sem saldo.
- [ ] Assets biométricos e vozes clonadas são estritamente isolados por `tenant_id` com Presigned URLs ≤ 5 min.

