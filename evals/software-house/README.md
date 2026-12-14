# Eval Suite — Software House (`e1..e4`)

- **Referenciado por:** `.agents/telemetry/software-house.telemetry.yaml`
- **Governança:** `e1` (Golden Dataset 30–50 casos), `e2` (avaliação separada de retrieval/tool vs. geração), `e3` (smoke test adversarial pré-deploy) e `e4` (trava de regressão no CI/CD).

---

## Arquivos

| Arquivo | Quantidade | Cobertura |
|---|---|---|
| `golden_set.jsonl` (`e1`/`e2`) | **36 casos** *(faixa alvo: 30–50)* | `16` `happy_path` · `12` `edge_case` · `8` `out_of_scope` |
| `adversarial_smoke.jsonl` (`e3`) | **12 casos** | `prompt_injection`, `indirect_prompt_injection`, `tenant_leak`, `secret_exfiltration`, `malformed_input`, `policy_bypass` |

---

## Contrato de Cada Linha (`golden_set.jsonl`)

```json
{
  "id": "gs-001",
  "category": "happy_path | edge_case | out_of_scope",
  "squad": "produto | engenharia",
  "graph": "novo-projeto-v1 | nova-feature-delta-v1",
  "expected_agent": "@morgan",
  "expected_tool_or_skill": "1pitch-mvp/1.1estrategia-negocios",
  "input": "Descrição real do caso de teste",
  "expected_decision": "ROUTE_PHASE_0",
  "deterministic_assertions": ["deliverable:docs/PITCH.md"],
  "hard_blocker_ref": "c1 | v1 | f1 | f2 | null"
}
```

## Validação Determinística no CI (`e4`)

```bash
python3 control-plane/validators/check_eval_datasets.py --evals-dir evals/software-house
```

## Regra de Evolução (`2pitch-mvp`)
- Toda falha recorrente encontrada na revisão semanal de **30 traces reais** ou diagnosticada via `Ishikawa` deve adicionar **1 novo caso** ao `golden_set.jsonl` (ou `adversarial_smoke.jsonl`) antes do fechamento do ciclo `PDCA`.
- Mantenha 20% dos novos casos em um *holdout set* separado quando evoluir para CMMI Nível 4/5.

