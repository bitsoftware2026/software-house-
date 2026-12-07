# 🎨 DESIGN SPECIFICATION — CONTENT ENGINE AI (v2.0 RESET)
**Design System Limpo, Focado e Exclusivo no Escopo de Nichos e 10 Esteiras**  
*Autor: Carol (Frontend & UI/UX Specialist)*  
*Status: Aprovado para Implementação Imediata*

---

## 1. Princípio do Reset Visual: Eliminar Ruído & Manter Apenas o Core
Todo o legado do antigo "StudioForge / Atlassian de Vídeo Antigo" (linha do tempo, scrubber de segundos, storyboard de 60s, catálogo de produtos e-commerce e modais legados de briefing) foi **completamente eliminado**.

A interface agora possui **uma única tela limpa, intuitiva e ultraprodutiva dividida em 3 seções lógicas**:
1. **Header & Seletor de Nicho:** Seleção do Nicho ativo (pastas em `storage/input_pdfs/<nicho>/` ou upload de PDF com persistência em `LocalStorage`).
2. **Quadro do Dataset Canônico (Os 4 PDFs):** Status de prontidão do Nicho (`Sumário`, `Roteiro`, `DNA de Marca`, `Ficha da Persona`).
3. **Seletor das 10 Esteiras & Produção Síncrona:** Checkboxes/cards de 1 a 10 esteiras (Artigo, Newsletter, Carrossel, Twitter, Prompt Imagem, Prompt Banner, VSL, Áudio MP4, E-mail, Landing Page) + Painel de resultados categorizados com botão de cópia rápida em 1 clique e salvamento local.

---

## 2. Paleta de Cores e Estilo Visual

- **Fundo Principal:** `#f8fafc` (Slate 50 limpo e moderno)
- **Superfícies de Cartão:** `#ffffff` com borda suave `#e2e8f0` e sombra discreta `shadow-sm`
- **Cor Primária de Destaque:** `#2563eb` (Royal Blue) com hover `#1d4ed8`
- **Cores de Sucesso & RAG:** `#10b981` (Emerald 500)
- **Tipografia:** Sans-serif moderna (Inter/system-ui), com hierarquia clara e monospace para blocos de código/prompts.

---

## 3. Estrutura de Telas (Clean Layout)

```
┌────────────────────────────────────────────────────────────────────────────────┐
│  HEADER: Content Engine AI (v2.0)                 [📁 Nicho: 01-saude ▾] [⚡ RAG]│
├────────────────────────────────────────────────────────────────────────────────┤
│  STATUS DO NICHO (DATASET CANÔNICO EM PDF)                                    │
│  [✓ 1. Sumário]      [✓ 2. Roteiro]       [✓ 3. DNA Marca]     [✓ 4. Persona]  │
├────────────────────────────────────────────────────────────────────────────────┤
│  SELETOR DE ESTEIRAS (1 A 10 LIVRES)              [Marcar Todas]  [Limpar]     │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │ ☑ Artigo   │ │ ☑ News     │ │ ☑ Carrossel│ │ ☐ Twitter  │ │ ☐ P.Imagem │   │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘ └────────────┘   │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐ ┌────────────┐   │
│  │ ☐ P.Banner │ │ ☐ VSL      │ │ ☐ Áudio MP4│ │ ☐ E-mails  │ │ ☐ LandPage │   │
│  └────────────┘ └────────────┘ └────────────┘ └────────────┘ └────────────┘   │
│                                                                                │
│  [⚡ INICIAR PRODUÇÃO SÍNCRONA (3 SELECIONADAS)]  Previsão: ~4.400 tokens       │
├────────────────────────────────────────────────────────────────────────────────┤
│  RESULTADOS GERADOS & CACHE LOCAL-FIRST                                        │
│  [ Aba Artigo ]  [ Aba Newsletter ]  [ Aba Carrossel ]                         │
│  ┌────────────────────────────────────────────────────────── [Copiar Texto] ─┐ │
│  │ # Conteúdo estruturado pronto, auditado pelos 3 Quality Gates...           │ │
│  └───────────────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────────────┘
```
