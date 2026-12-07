# PAT-004: Esteira Smoke Test → MVP Extraível (*Product Factory*)

## Objetivo
Padronizar o ciclo de validação em massa de ideias de Micro SaaS (10+ protótipos por vertical) garantindo que **nenhum backend seja codado antes de provar intenção de compra**, e que qualquer oferta aprovada seja extraída em 1 comando para um repositório MVP independente.

---

## 1. Fluxo da Fábrica de Produtos (4 Estágios)

```text
[1. Catálogo Smoke Test] ──► [2. Tráfego & Medição] ──► [3. Gate Go/No-Go] ──► [4. Extract MVP]
 (LP + Order Bump + Upsell)   (ARPL, Take Rate, CTA)     (@morgan + @rosita)    (npm run extract)
```

---

## 2. Contrato de Telemetria Obrigatório (Smoke Test)
Toda LP em modo `smoke_test` deve emitir eventos padronizados (em `localStorage` + `console` + `window.dataLayer` quando presente) correlacionados por `sessionOrderId`:
- `smoke_checkout_opened` (`productSlug`, `utm_source`, `utm_campaign`)
- `smoke_order_bump_toggled` (`productSlug`, `bumpId`, `selected`, `billingType`)
- `smoke_checkout_submitted` (`sessionOrderId`, `corePrice`, `selectedOrderBumpIds[]`, `paymentPreference`, `totalToday`, `monthlyRecurring`)
- `smoke_upsell_decided` (`sessionOrderId`, `upsellOfferId`, `accepted: boolean`, `arplTotal`)

---

## 3. Critérios Binários de Promoção (`Smoke Test` → `MVP`)

| Métrica | Meta Mínima (GO) | Decisão se Abaixo |
|---|---|---|
| **Taxa LP → Abertura de Checkout** | ≥ 8% | Iterar headline/dor (não extrair) |
| **Taxa de Conclusão do Core** | ≥ 25% dos abertos | Simplificar oferta/garantia |
| **Take Rate de Order Bump** | ≥ 15% | Trocar oferta do bump para acelerador de setup |
| **Aceite de Upsell 1-Clique** | ≥ 12% | Ajustar âncora de desconto ou cross-sell |

---

## 4. Anatomia Padrão da Extração (`npm run extract <slug>`)
Ao promover um protótipo validado, o extrator gera automaticamente:
- `docs/PITCH.md`, `docs/GROWTH.md`, `docs/EPICO.md`, `docs/BACKLOG.md`, `docs/ACCEPTANCE-CRITERIA.md`;
- `frontend/` (LP + componentes do Design System já validados);
- `backend/` (scaffold limpo com `/health`, Pydantic/Zod estrito e `.env.example`);
- `tests/` (estrutura base configurada para cobertura ≥ 95%).

---

## 5. Checklist Pré-Produção (`@morgan` & `@judith`)
- [ ] `npm run test:consistency` passa em 100% dos slugs da vertical.
- [ ] Zero credenciais de gateway ou coleta de dados de cartão no modo `smoke_test`.
- [ ] Pelo menos 1 oferta validada atingiu os critérios mínimos de GO antes de alocar sprint de backend.

