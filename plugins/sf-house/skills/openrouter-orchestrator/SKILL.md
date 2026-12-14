---
name: openrouter-orchestrator
description: Centraliza 100% das chamadas de IA via OpenRouter (https://openrouter.ai/) para os 4 modelos centrais de produção (GPT, Seedream, HeyGen e ElevenLabs) sob uma única chave e roteamento especializado.
---

# Skill: OpenRouter Orchestrator (Centralização Unificada de IAs)

Esta skill estabelece o protocolo de centralização de todos os modelos de Inteligência Artificial da esteira NexusContent AI na **[OpenRouter](https://openrouter.ai/)**, atuando como metaprovedor universal (como a união de HuggingFace e Ollama com modelos líderes globais sob uma única API).

---

## 1. Os 4 Modelos Centrais Unificados na OpenRouter

A esteira de produção utiliza **exclusivamente a OpenRouter** para orquestrar os 4 motores especializados solicitados:

| Motor / Especialidade | Modelo na OpenRouter | Papel na Esteira de Produção |
|:---|:---|:---|
| **1. GPT (OpenAI)** | `openai/gpt-4o`<br>`openai/gpt-4o-mini` | **Cérebro de Raciocínio, Roteirização e Compliance**: Gera a Bíblia Narrativa do produto, os 4 blocos de retenção 0-60s, a esteira das 12 matrizes de mídia, análise de Hook Score ($\ge 8.5$) e auditoria de compliance anti-evasão. |
| **2. Seedream (ByteDance)** | `bytedance-seed/seedream-5-0-pro`<br>`bytedance/seedream-5-0-lite` | **Motor de Imagens Fotorrealistas & Storyboard**: Gera os quadros de cena com iluminação cinematográfica e fidelidade extrema, amarrados obrigatoriamente na semente biométrica fixa (`canonical_seed`) da persona. |
| **3. HeyGen** | `heygen/heygen-video-1`<br>`heygen/heygen-voice-1-turbo` | **Motor de Vídeo Avatar & Lip-Sync**: Anima o avatar da persona canônica sincronizando expressões faciais, movimentos naturais de cabeça e dublagem labial com o áudio gerado. |
| **4. ElevenLabs** | `elevenlabs/eleven-multilingual-v2`<br>`elevenlabs/eleven-v4-turbo` | **Motor de Síntese de Voz Hiper-realista (TTS)**: Sintetiza a locução oficial da autoridade/persona, com pausas dramáticas, inflexão comercial e cadência precisa segundo-a-segundo. |

---

## 2. Injeção Obrigatória da Hierarquia de Domínio

Qualquer chamada executada por um agente local através desta skill injeta a tríade obrigatória:

```
┌────────────────────────────────────────────────────────────────────────┐
│ 1. IDENTIDADE DO NICHO:                                                │
│    • Tese de mercado, vocabulário proibido/permitido e RAG vetorial    │
├────────────────────────────────────────────────────────────────────────┤
│ 2. PERSONA CANÔNICA:                                                   │
│    • Semente biométrica travada (canonical_seed) + 5 ângulos de câmera │
├────────────────────────────────────────────────────────────────────────┤
│ 3. PRODUTO & OFERTA:                                                   │
│    • SKU, preço em R$, UVP, dor central e roteiro de 0-60s             │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Endpoints e Contratos de Chamada

Todos os endpoints operam sob o backend FastAPI em `http://localhost:8000/api/v1/openrouter`:

1. `POST /gpt/script`: Gera o roteiro 0-60s e matrizes de conteúdo via **GPT-4o**.
2. `POST /seedream/image`: Gera quadros do storyboard via **ByteDance Seedream 5.0 Pro** com a `canonical_seed`.
3. `POST /elevenlabs/voice`: Sintetiza a locução da persona via **ElevenLabs Multilingual v2**.
4. `POST /heygen/video`: Gera o vídeo avatar e animação lip-sync via **HeyGen Video 1.0**.
5. `GET /models`: Consulta em tempo real os 4 modelos mapeados.

