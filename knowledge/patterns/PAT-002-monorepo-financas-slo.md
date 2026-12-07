# PAT-002: Arquitetura de Monorepo para Esteiras de Landing Pages & Micro SaaS (SLO / Finanças)

## Objetivo
Padronizar a organização em Monorepo e o reuso de componentes, utilitários e infraestrutura para projetos de Landing Pages e Micro SaaS com foco em **Self-Liquidating Offers (SLO)** e produtos digitais low-ticket no nicho de finanças/serviços.

---

## 1. Contexto de Negócio & Escopo Técnico

A Software House desenvolve múltiplos produtos na vertical de Finanças Pessoais / Infoprodutos / Micro SaaS:
- **Protocolo IRPF Seguro / Preço Médio** (Cálculo tributário de ações/FIIs + DARF);
- **Protocolo Avalanche** (Simulador de amortização anti-dívidas e gerador de notificações);
- **Protocolo Sem Brigas** (Divisão proporcional de finanças a dois + Notion);
- **Manual de Restauração de Score & Limpa Nome** (Dossiê jurídico + retificação SCR BACEN).

Embora cada produto ataque um público e dor específicos, todos compartilham **100% da mesma mecânica de funil**:
1. Anúncio em tráfego pago (Meta/Google);
2. Landing Page de alta conversão (React/Vite/Tailwind);
3. Checkout seguro (Cakto / Kiwify) com 1-Click Order Bump;
4. Thank You Page com onboarding imediato;
5. Micro SaaS ou Reader 100% client-side (IndexedDB / LocalStorage, zero backend sensível LGPD).

---

## 2. Topologia do Monorepo

```text
financas-monorepo/
├── package.json               ← Gerenciador de workspaces (pnpm / npm / bun)
├── turbo.json                 ← Turbo pipeline de build/test/lint com cache
├── packages/
│   ├── ui/                    ← Design System e componentes de conversão
│   ├── gateways/              ← Integração Cakto e Kiwify (links, UTMs, webhooks)
│   ├── tracking/              ← Meta Pixel, GA4, CAPI e zero PII compliance
│   ├── math-core/             ← Motores de cálculo client-side isolados
│   └── tsconfig/              ← Base configs do TypeScript
└── apps/
    ├── protocolo-irpf/        ← App + LP do IRPF Seguro
    ├── protocolo-avalanche/   ← App + LP do Protocolo Avalanche
    ├── protocolo-sem-brigas/  ← App + LP do Protocolo Sem Brigas
    └── restauracao-score/     ← App + LP do Restauração de Score
```

---

## 3. Matriz de Compartilhamento: O que levar vs O que isolar

| Camada | Compartilhado em `packages/` | Isolado em `apps/{projeto}/` | Justificativa |
|---|---|---|---|
| **Componentes de Conversão** | `HeroSection`, `PriceCard`, `OrderBumpCard`, `FaqAccordion`, `StickyCta`, `GuaranteeBadge` | Textos, imagens, badges e vídeos de VSL específicos | Estrutura HTML/Acessibilidade idêntica; copy e mídia variam por produto. |
| **Integração com Gateways** | `buildCheckoutUrl()`, parser de UTMs, schemas de webhook (Cakto/Kiwify) | URLs base de checkout e IDs dos produtos | A mecânica de passar UTMs e validar webhooks é idêntica; apenas os links mudam. |
| **Tracking & Analytics** | Helpers de Meta Pixel (`InitiateCheckout`, `Purchase`), GA4 events e anonimização LGPD | IDs de Pixel / Measurement IDs específicos | Conformidade com LGPD e rastreamento robusto sem código duplicado. |
| **Lógica Financeira** | Motores em `@financas/math-core` (Avalanche, Amortização, DARF 6015, Proporcionalidade) | Interfaces de usuário e formulários específicos | Cálculos puramente funcionais e testáveis com Jest/Vitest em 100% de cobertura. |
| **Identidade Visual** | Primitivas Tailwind / CSS resets | Paletas de cores semânticas (Dark Purple, Wine Alert, Sage Peace, Navy Trust) | Cada dor emocional exige uma psicologia de cores diferente no tráfego. |
| **Entregáveis & Assets** | ❌ Não compartilha | Templates Notion, PDFs, DOCXs de petições e planilhas | São os entregáveis finais comprados pelo cliente. |

---

## 4. Diretrizes de Governança para os Agentes

- **@rick (Tech Lead & PM):** Garante que novas LPs de finanças utilizem a estrutura base de packages antes de criar código novo do zero.
- **@frontend:** Constrói as Landing Pages consumindo `@financas/ui` e `@financas/tracking`, mantendo tempo de carregamento < 1.5s no mobile.
- **@backend / @devops:** Centraliza validações de webhooks Cakto/Kiwify em schemas Zod/Pydantic reutilizáveis e orquestra deploys independentes na Vercel ou Cloudflare Pages via Turborepo.
- **@judith (QA Guardian):** Exige cobertura ≥ 95% em `@financas/math-core` e `@financas/gateways`, garantindo que cálculos financeiros e redirecionamentos de checkout nunca falhem.

