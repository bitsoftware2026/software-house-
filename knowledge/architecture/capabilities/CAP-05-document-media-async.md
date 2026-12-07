# CAP-05: Arquétipo de Arquitetura — Document & Media Processing (Async)

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços que recebem PDFs, fotos de comprovantes/atestados, laudos ou vídeos para extração (OCR/Vision), validação ou geração de mídia processada lidam com **arquivos não confiáveis enviados por usuários**, **alto consumo de CPU/GPU** e **risco de malware ou payloads maliciosos**.

### Micro-Serviços Aplicáveis
- **ComTech:** `WaveClip AI` (`audiotoreel`)
- **FinTech:** `ComprovanteOCR Contábil`, `NotaFast Automática`
- **Saúde:** `LaudoLombar`, `ValidaAtestado`, `FisioVideo`

---

## Decisão Arquitetural

1. **Upload Direto Seguro (Direct-to-Storage):**
   - O backend gera uma **Presigned Upload URL** com restrição rígida de tamanho máximo e `Content-Type`. O arquivo sobe direto para bucket privado de quarentena (sem sobrecarregar a memória da API).
2. **Validação Estrita & Processamento Isolado em Workers:**
   - Workers assíncronos validam assinatura real do arquivo (*magic bytes*), sanitizam metadados (EXIF/scripts embutidos em PDF) e executam OCR, extração estruturada (schema Pydantic/Zod) ou renderização de vídeo/PDF em containers isolados com limite de CPU/RAM e timeout.
3. **Saída Estruturada com Score de Confiança:**
   - Toda extração via OCR/Vision retorna JSON validado + `confidence_score`. Campos abaixo do limiar configurado são sinalizados para revisão rápida do usuário na UI (evitando erros silenciosos em contabilidade ou saúde).
4. **Armazenamento & Entrega Efêmera:**
   - Artefatos gerados (PDF de laudo, vídeo cortado, XML/NFS-e) são entregues via Signed URL com expiração curta e política de retenção definida pelo perfil da vertical.

---

## Guardrails & Verificação (`@judith`)
- [ ] Upload rejeita extensões/MIME inválidos e arquivos acima do teto configurado.
- [ ] Nenhuma renderização pesada (FFmpeg/Puppeteer/OCR) roda dentro do processo web HTTP.
- [ ] Workers possuem limite de memória/timeout e enviam falhas definitivas para DLQ (`PAT-006`).

