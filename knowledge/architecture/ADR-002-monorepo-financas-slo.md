# ADR-002: Adoção de Monorepo para Esteiras de Finanças e Micro SaaS SLO

## Status
Aceito (v1.0) — Squad Finanças & Growth

## Contexto
A Software House possui 4 iniciativas no nicho de Finanças Pessoais operando sob a estratégia **Self-Liquidating Offer (SLO)**:
1. `protocolo-tigrinho` (Protocolo IRPF Seguro)
2. `protocolo-avalanche` (Protocolo Avalanche Anti-Dívidas)
3. `Protocolo-gordo` (Protocolo Sem Brigas - Finanças a Dois)
4. `restauracao-score` (Manual de Restauração de Score & Limpa Nome)

Anteriormente, cada projeto estava configurado como repositório isolado, gerando:
- Duplicação de componentes de Landing Page (Price Cards, FAQs, Sticky CTAs);
- Múltiplas implementações divergentes de rastreamento de conversão (Meta Pixel / GA4 / UTM passthrough);
- Duplicação de regras de integração com os mesmos gateways de pagamento (**Cakto** e **Kiwify**);
- Manutenção redundante de regras de compliance (LGPD e cálculo 100% client-side sem exposição de PII).

## Decisão Arquitetural

1. **Unificação em Monorepo Modular:**
   - Adotar arquitetura de monorepo com workspaces (Turborepo + pnpm/npm) para todas as soluções da esteira de Finanças SLO.
   - Centralizar pacotes compartilhados em `packages/`:
     - `@financas/ui`: Componentes estruturais de LP e micro-interfaces.
     - `@financas/gateways`: Utilitários de link com UTMs, webhooks e order bump.
     - `@financas/tracking`: Pixel, GA4 e conformidade LGPD.
     - `@financas/math-core`: Lógicas de amortização, proporção e tributação de renda variável.

2. **Isolamento de Domínio e Identidade por Aplicação (`apps/`):**
   - Cada LP/Micro SaaS mantém seu próprio bundle de deploy, temas de cor/psicologia e entregáveis (templates Notion, PDFs, planilhas).
   - O deploy de cada produto permanece independente (Vercel / Cloudflare Pages), disparado apenas quando seu respectivo app ou pacote dependente sofrer alterações.

3. **Governança de Qualidade:**
   - Motores de cálculo financeiro (`math-core`) e gateways devem manter cobertura mínima de testes unitários de 95% auditados pela `@judith`.
   - Nenhum dado bancário ou financeiro de usuários é armazenado em banco de dados externo; a execução permanece rigorosamente client-side.\