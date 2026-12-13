# jev-label

**Choose the human labels that teach the most, preserve every review action, and measure the gain on a clean holdout.**

[![Tests](https://github.com/gbesse/jev-label/actions/workflows/test.yml/badge.svg)](https://github.com/gbesse/jev-label/actions/workflows/test.yml) ![MIT](https://img.shields.io/badge/license-MIT-blue) ![Python](https://img.shields.io/badge/python-3.11%2B-blue) ![Public alpha](https://img.shields.io/badge/status-public_alpha-orange)

## 30-second offline quick start
`git clone https://github.com/gbesse/jev-label.git && cd jev-label && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt && python -m examples.offline_demo`

## Example: reserve the holdout before selecting labels

Run `python -m examples.holdout_selection` to split synthetic rows, select uncertain rows for human review, and check that no holdout id enters the review queue. This illustrates the isolation contract; the tiny fixture cannot establish a quality gain.

## Call real Jev
Set `TYPESAFE_API_KEY` before a reviewed prelabel adapter sends paid requests to `api.typesafe.ai`. The alpha transport is unwired; `python scripts/live_smoke.py` makes zero calls. Demo probabilities are synthetic.

## Library and integration
Use `split_holdout`, `prelabel`, `select`, `write_label`, `resume_ids`, `fit_threshold`, `evaluate`, and `simulate`. CLI supports `prelabel`, `review`, `evaluate`, and `simulate`; browser UI and CSV export remain future work.

## How it decides
Uncertainty, margin, entropy, committee variance and seeded random selection are pure stored-probability functions. Committee phrasings share one request. The random holdout is identified before selection and its ids are rejected by every selector. Labels append immediately with identity, time and original model answer.

## Boundaries
This alpha provides the durable terminal/library primitives, not the loopback browser UI. Simulation curves currently expose selected-set positive rate rather than retrained-model accuracy because Jev is not retrained. Thresholds are illustrative and require representative human labels. No label-saving benchmark is claimed.

## Validation
Run `python -m compileall -q src tests && python -m unittest discover -s tests && python -m examples.offline_demo`; CI uses Python 3.11 and 3.13.

## Related projects
[Question Forge](https://github.com/gbesse/question-forge), [DecisionPacks](https://github.com/gbesse/decisionpacks), and [jev-codebook](https://github.com/gbesse/jev-codebook).

Independent project; not affiliated with TypeSafe AI. [API docs](https://docs.typesafe.ai/api) · [model notes](https://docs.typesafe.ai/model-jaggedness/jev-1.13/)

## October 2026 improvement · Amélioration d’octobre 2026 · Mejora de octubre de 2026

Selection now rejects negative and noninteger labeling budgets; a negative slice can no longer select unintended records. Run the offline tests.

La sélection refuse désormais les budgets d’annotation négatifs ou non entiers ; une tranche négative ne peut plus retenir des dossiers imprévus. Lancez les tests hors ligne.

La selección ahora rechaza presupuestos de etiquetado negativos o no enteros; un corte negativo ya no puede elegir registros imprevistos. Ejecute las pruebas sin conexión.


## 2026-11-12 — FR / EN / ES

FR : Refuser les labels textuels manquants et scores non finis avant ajustement ou évaluation binaire.

EN: Reject textual or missing labels and nonfinite scores before binary tuning and evaluation.

ES: Rechazar etiquetas textuales o ausentes y puntuaciones no finitas antes de ajuste y evaluación binaria.


## Mise à jour / Update / Actualización

Le réglage du seuil évalue les candidats par balayage ordonné. La sélection matérialise une fois les identifiants réservés, y compris les itérateurs.

Fit thresholds with a sorted sweep. Materialize holdout IDs once, including single-use iterators.

Ajustar umbrales con un barrido ordenado. Materializar una sola vez los identificadores reservados, incluidos los iteradores.
