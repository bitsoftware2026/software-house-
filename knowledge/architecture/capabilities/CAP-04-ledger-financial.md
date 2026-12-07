# CAP-04: Arquétipo de Arquitetura — Ledger & Financial Engine

## Status
Aceito (v1.0) — Arquétipo Técnico Reutilizável (`knowledge/architecture/capabilities/`)

## Contexto
Micro-serviços que conciliam extratos, auditam taxas, calculam splits/comissões, projetam fluxo de caixa ou controlam faturas exigem **precisão aritmética absoluta**, **auditabilidade imutável** e **tolerância zero a duplicidade de lançamentos**.

### Micro-Serviços Aplicáveis
- **FinTech:** `ConciliaPro AI`, `RunwayPredict AI`, `TaxasGuard Auditor`, `SplitAuto Pagamentos`, `ChargebackShield AI`, `RecurrenceMatrix`, `AntecipaFlex Inteligente`
- **Saúde:** `CalculadoraClear`, `DocInterações` *(regras determinísticas críticas sem tolerância a erro numérico)*

---

## Decisão Arquitetural

1. **Zero Ponto Flutuante (`float`/`double`) em Valores Monetários:**
   - Todo valor monetário é persistido em **centavos inteiros (`BIGINT`)** ou **`DECIMAL(18,4)`** no banco e manipulado exclusivamente com tipos decimais exatos (`Decimal` em Python / `BigInt` ou biblioteca decimal em TypeScript).
2. **Ledger Imutável (*Append-Only*):**
   - Movimentações financeiras confirmadas nunca sofrem `UPDATE` ou `DELETE` silencioso. Correções são registradas como lançamentos de estorno/ajuste vinculados ao registro original, preservando trilha completa de auditoria.
3. **Idempotência Obrigatória em Mutações:**
   - Todo endpoint de criação de lançamento, split, conciliação ou importação exige `Idempotency-Key` (ou hash determinístico do lançamento bancário), garantindo que reenvios retornem o resultado original sem duplicar saldo.
4. **Separação entre Motor Determinístico e Camada de IA:**
   - Cálculos matemáticos, regras fiscais, splits e doses clínicas são 100% **determinísticos em código testado** (cobertura ≥ 95%). LLMs podem ser usados apenas para classificação/explicação textual — nunca para somar saldos ou calcular taxas finais.

---

## Guardrails & Verificação (`@judith`)
- [ ] Zero uso de `float` para dinheiro ou taxas (validado em revisão e testes de arredondamento).
- [ ] Testes de propriedade/borda cobrem centavos, parcelas ímpares (ex.: R$ 100,00 em 3x = 33,34 + 33,33 + 33,33) e fusos horários de fechamento de fatura.
- [ ] Reenvio de payload com mesma `Idempotency-Key` não altera saldo nem cria registro duplicado.

