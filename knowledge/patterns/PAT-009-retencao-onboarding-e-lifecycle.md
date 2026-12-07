# PAT-009: Motor de Retenção, Onboarding *Time-to-Value* & Lifecycle

## Objetivo
Reduzir o churn inicial (primeiros 30 dias) e elevar o **NRR (> 105%)** em todos os micro-serviços da Software House, transformando aquisição paga em receita composta através de onboarding guiado, gatilhos de expansão por uso e retenção ativa.

---

## 1. Funil de Ativação (*Time-to-Value* < 10 Minutos)
Todo micro-serviço deve instrumentar 4 marcos universais de ciclo de vida por `tenant_id`:
1. `lifecycle.account_created` — Conta criada após `payment.approved` (ou trial);
2. `lifecycle.first_setup_completed` — Primeira integração/configuração concluída (ex.: conectar canal no `OmniDesk`, importar extrato no `ConciliaPro`, carregar modelo no `AudioProntuário`);
3. `lifecycle.aha_moment_reached` — Primeiro valor tangível entregue ao usuário (ex.: 1ª resposta IA enviada, 1ª taxa indevida detectada, 1º prontuário transcrito);
4. `lifecycle.habit_formed` — Uso recorrente em ≥ 3 dias distintos nos primeiros 14 dias.

> **Regra de Ouro:** Se o tenant não atingir `aha_moment_reached` em **48 horas**, disparar fluxo automático de resgate (e-mail/WhatsApp com vídeo de 2 minutos ou ativação do Order Bump de Setup Express).

---

## 2. Gatilhos Nativos de Expansão (PLG Upsell In-App)
Em vez de depender apenas do checkout inicial, cada micro-serviço implementa gatilhos contextuais de expansão:
- **Gatilho de Quota (80% de Uso):** Banner/modal não intrusivo oferecendo pacote extra de créditos/minutos ou upgrade de tier em 1 clique.
- **Gatilho de Equipe:** Ao tentar convidar usuário além do limite de assentos, oferecer add-on modular (`+2 assentos`) sem forçar salto brusco de plano.
- **Gatilho de Cross-Sell da Vertical:** Após atingir `aha_moment_reached` no Micro-Serviço A, exibir card contextual do Micro-Serviço B integrado (ex.: dados já prontos em 1 clique).

---

## 3. Fluxo de *Cancelation Deflection* & Garantia Transparente
- **Cancelamento em 1 Clique (Sem Dark Patterns):** Respeita a promessa comercial ("Cancele em 1 clique") e a garantia de 14 dias, mantendo alta confiança e baixo chargeback.
- **Pesquisa Curta + Alternativa Inteligente (1 Passo):** Antes da confirmação final, perguntar o motivo (1 clique) e oferecer alternativa contextual:
  - *"Sem tempo agora"* → **Pausar assinatura por 30 dias** mantendo dados salvos;
  - *"Preço alto para meu volume"* → **Downgrade para plano leve**;
  - *"Dificuldade técnica"* → **Link direto de suporte prioritário**.

---

## 4. Checklist Pré-Produção (`@morgan`, `@frontend` & `@backend`)
- [ ] Os 4 eventos `lifecycle.*` estão definidos e emitidos no produto antes do lançamento pago.
- [ ] Existe checklist visual de onboarding dentro do app guiando o usuário até o `aha_moment_reached` em < 10 min.
- [ ] Gatilho de 80% de quota está conectado ao fluxo de upgrade do `PaymentGatewayAdapter` (`PAT-003`).
- [ ] Fluxo de cancelamento em 1 clique registra motivo de churn para retroalimentar o `docs/GROWTH.md`.

