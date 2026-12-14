---
name: content-production-flow
description: Orquestração manual passo a passo da esteira de produção de conteúdo por agentes locais especializados (Nicho, Persona Canônica com seed travada, Roteirizador de Produto 0-60s, Geração Local de Imagens e 12 Matrizes de Mídia).
---

# 🏭 Skill: Content Production Flow (Esteira de Agentes Locais & Produção Manual)

Esta skill orienta a produção de criativos e campanhas industriais operada por **Agentes Locais** com papéis especializados, garantindo controle humano manual em cada etapa de montagem.

---

## 1. Topologia dos Agentes Locais & Suas Responsabilidades

```
[ETAPA 1: NICHO & RAG]       ➔ [ETAPA 2: PERSONA CANÔNICA]  ➔ [ETAPA 3: ROTEIRO COM GPT]
Agente: @morgan / @rosita      Agente: @carol (Visual Lead)   Agente: @copywriter (GPT-4o via OpenRouter)
Skill: Tese & Corpus RAG       Skill: Semente Biométrica Fixa Skill: Roteiro 0-60s & 12 Matrizes
          │                                                               │
          ▼                                                               ▼
[ETAPA 4: IMAGENS SEEDREAM]  ➔ [ETAPA 5: VOZ ELEVENLABS]    ➔ [ETAPA 6: VÍDEO HEYGEN]
Agente: @visual_forge          Agente: @audio_engineer        Agente: @video_producer
Skill: Seedream via OpenRouter Skill: ElevenLabs via OR       Skill: HeyGen Avatar via OpenRouter
(Salva localmente com Seed)    (Salva áudio localmente)       (Gera vídeo lip-sync local)
                                                                          │
                                                                          ▼
                                                              [ETAPA 7: COMPLIANCE & ZIP]
                                                              Agente: @judith (Quality Guardian)
                                                              Skill: Evaluation Harness & ZIP Local
```

---

## 2. Passo a Passo Operacional (Invocação Manual pelo Operador)

### Etapa 1: Definição da Identidade do Nicho & Dataset RAG
* **Agente Responsável:** `@morgan` (ou operador de produto).
* **Entrada:** Segmento de mercado (ex: *Saúde Integrativa*, *Finanças Pessoais*, *IA Corporativa*).
* **Ação Manual:**
  1. Definir tese de mercado e lista negra de termos proibidos (Anvisa/Meta/CVM).
  2. Inserir referências de ganchos campeões e quebras de objeções na base vetorial `pgvector` do nicho.
* **Saída:** Objeto `NicheData` gravado localmente.

### Etapa 2: Fixação da Persona Canônica do Nicho
* **Agente Responsável:** `@carol` (UI/UX & Design Lead).
* **Entrada:** Arquétipo do porta-voz de autoridade.
* **Ação Manual:**
  1. Definir nome, idade aparente, figurino oficial e traços fisionômicos.
  2. Travar a **Semente Biométrica Imutável (`canonical_seed: BIGINT`)** (ex: `849204812`).
  3. Registrar a matriz dos 5 ângulos fixos de estúdio (Close-up, 45°, Full Body, Gesticulando Didático, Diagnóstico/Alerta).
* **Saída:** Ficha canônica `PersonaData` vinculada ao nicho.

### Etapa 3: Roteirizador de Produto & 12 Matrizes com GPT (OpenRouter)
* **Agente Responsável:** `@copywriter` (GPT-4o via OpenRouter).
* **Entrada:** Produto ativo sob o nicho (SKU, preço em R$, UVP, dor central e oferta).
* **Ação Manual:**
  1. Disparar chamada via **OpenRouter** (`openai/gpt-4o`) para compilar a Bíblia Narrativa e o roteiro 0-60s nos 4 blocos temporais auditados:
     * *0-3s • Gancho de Impacto (Hook Impact)*
     * *4-15s • Loop de Curiosidade (Curiosity Loop)*
     * *16-45s • Valor & Mecanismo Único (Core Value)*
     * *46-60s • Chamada para Ação Dinâmica (Dynamic CTA)*
  2. Gerar a esteira com as 12 matrizes de mídia adaptadas.
* **Saída:** Roteiro estruturado e timeline blocks gravados localmente.

### Etapa 4: Geração de Imagens com Seedream (OpenRouter) & Salvamento Local
* **Agente Responsável:** Operador Local / `@visual_forge`.
* **Entrada:** Prompts de cena do Storyboard Canvas contendo a `canonical_seed`.
* **Ação Manual:**
  1. Acionar o endpoint `/api/v1/openrouter/seedream/image` (`bytedance-seed/seedream-5-0-pro`).
  2. O motor aplica a semente biométrica fixa (`--seed {canonical_seed}`) e estilo visual do nicho.
  3. Baixar e salvar a imagem gerada na pasta local de ativos da campanha (`assets/images/`).
* **Saída:** Frames e storyboards consistentes armazenados em disco local.

### Etapa 5: Síntese de Voz com ElevenLabs (OpenRouter) & Salvamento Local
* **Agente Responsável:** Operador Local / `@audio_engineer`.
* **Entrada:** Texto dos 4 blocos de retenção do roteiro 0-60s.
* **Ação Manual:**
  1. Acionar o endpoint `/api/v1/openrouter/elevenlabs/voice` (`elevenlabs/eleven-multilingual-v2`).
  2. O motor sintetiza a locução hiper-realista da persona canônica.
  3. Salvar o arquivo de áudio `locucao_0_60s.mp3` na pasta local da campanha (`assets/audio/`).
* **Saída:** Áudio masterizado local com timing segundo-a-segundo.

### Etapa 6: Animação de Vídeo Avatar com HeyGen (OpenRouter)
* **Agente Responsável:** Operador Local / `@video_producer`.
* **Entrada:** Imagem Seedream gerada (Etapa 4) + Áudio ElevenLabs gerado (Etapa 5).
* **Ação Manual:**
  1. Acionar o endpoint `/api/v1/openrouter/heygen/video` (`heygen/heygen-video-1`).
  2. O HeyGen anima o avatar com lip-sync sincronizado e movimentos faciais naturais.
  3. Salvar o arquivo de vídeo `avatar_0_60s.mp4` na pasta local da campanha (`assets/video/`).
* **Saída:** Vídeo avatar renderizado e pronto para edição/corte.

### Etapa 7: Auditoria de Compliance (Evaluation Harness) & Download Local
* **Agente Responsável:** `@judith` (QA Guardian).
* **Entrada:** Textos, roteiros, imagens Seedream, áudio ElevenLabs e vídeo HeyGen.
* **Ação Manual:**
  1. Rodar o scanner de compliance contra o dataset de regras do nicho.
  2. Verificar se o **Hook Score $\ge 8.5$** e o **RAG Grounding $\ge 90\%$**.
  3. Se aprovado, destravar a exportação e compilar o pacote ZIP completo da campanha em disco.
* **Saída:** Arquivo `pacote_campanha_[SKU].zip` auditado e pronto para veiculação de tráfego pago.

