# CAP-02: Arquétipo de Arquitetura — Voice & Audio AI Pipeline

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços baseados em voz neural, gravação de reuniões, síntese de áudio ou transcrição clínica lidam com **mídia pesada**, **custos variáveis por minuto/token** e **exigência de baixa latência** (em chamadas ao vivo) ou **alta confiabilidade assíncrona** (em transcrições longas).

### Micro-Serviços Aplicáveis
- **ComTech:** `VoiceSDR Direto`, `GhostAudio Conversor`, `AudioInterativo AI`, `MeetRecap AI`, `DIDCloak Telefonia`
- **Saúde:** `AudioProntuário`, `PsicoNotes`

---

## Decisão Arquitetural

1. **Separação entre Fluxo Síncrono (Voz ao Vivo) e Assíncrono (Transcrição/Síntese):**
   - **Voz ao Vivo (`VoiceSDR`):** Streaming bidirecional de áudio via WebSocket/SIP com latência ponta a ponta < 500ms, suporte a *barge-in* (interrupção natural) e timeout máximo de chamada configurável.
   - **Áudio Assíncrono (`AudioProntuário`, `PsicoNotes`, `MeetRecap`, `GhostAudio`):** Upload direto do cliente para Object Storage privado via **Presigned URL**, disparando job em fila assíncrona (`PAT-006`) para STT (Speech-to-Text), processamento LLM e TTS.
2. **Storage Privado & Política de Retenção:**
   - Buckets 100% privados com criptografia em repouso (AES-256). Nenhum áudio é exposto por URL pública permanente; leitura sempre via Signed URL com TTL ≤ 5 minutos.
   - Política de expiração automática (Lifecycle Rule) configurável por vertical (ex.: descarte ou arquivamento criptografado após geração do resumo/prontuário).
3. **Proteção de Custo (FinOps):**
   - Validação de minutos/créditos disponíveis no ledger (`PAT-006`) antes de iniciar chamada ou enfileirar transcrição/síntese.
   - Deduplicação por hash SHA-256 do arquivo de áudio para evitar reprocessar o mesmo upload.

---

## Guardrails & Verificação (`@judith`)
- [ ] Nenhum arquivo de áudio transita pelo banco relacional (apenas metadados e `storage_key`).
- [ ] Upload valida MIME type real (magic bytes) e limite máximo de tamanho/duração.
- [ ] Falha no provedor de STT/TTS aciona retry exponencial e estorna quota reservada se falhar definitivamente.

