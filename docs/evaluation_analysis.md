
# Evaluation Analysis — LeadPilot AI

## 1. Dataset and methodology

The evaluation uses 36 labelled synthetic lead examples across three classes:
Hot (12), Warm (10), and Cold (14).

Both policies use the same heuristic extraction component. The comparison
therefore isolates the effect of the scoring-policy change rather than
comparing different language models.

## 2. Overall results

| Metric | Baseline | Improved |
|---|---:|---:|
| Accuracy | 83.33% | 86.11% |
| Correct predictions | 30/36 | 31/36 |
| Macro F1 | 0.798 | 0.838 |
| Weighted F1 | 0.812 | 0.848 |

The improved policy increases accuracy by 2.78 percentage points and
improves both macro and weighted F1.

## 3. Confusion matrices

Class order: Hot, Warm, Cold. Rows are actual labels; columns are predictions.

### Baseline

| Actual / Predicted | Hot | Warm | Cold |
|---|---:|---:|---:|
| Hot | 12 | 0 | 0 |
| Warm | 0 | 4 | 6 |
| Cold | 0 | 0 | 14 |

### Improved

| Actual / Predicted | Hot | Warm | Cold |
|---|---:|---:|---:|
| Hot | 12 | 0 | 0 |
| Warm | 0 | 5 | 5 |
| Cold | 0 | 0 | 14 |

## 4. Failure analysis

The main error pattern is Warm leads being classified as Cold.

- Baseline correctly identifies 4 of 10 Warm leads.
- Improved scoring correctly identifies 5 of 10 Warm leads.
- The improved policy still misses 5 Warm leads, including research,
  exploration, general-interest and quote-related examples.
- Hot and Cold examples are correctly classified in this dataset.

This suggests that the current rules are conservative when a lead has
interest but limited explicit buying signals, budget information or timeline
details.

## 5. Limitations and next steps

The dataset is small, synthetic and hand-labelled. Its class distribution
and message patterns may not represent real inbound traffic. The results
must not be interpreted as production performance.

Next steps:
- Expand the dataset with more varied Warm-lead messages.
- Review borderline examples with human-labelled ground truth.
- Measure precision, recall and F1 on a separate holdout dataset.
- Test robustness to ambiguous language, missing fields and adversarial input.
- Monitor real-world routing outcomes before tuning thresholds.

## 6. Conclusion

The improved policy produces a modest but measurable improvement over the
baseline. The largest remaining opportunity is improving Warm-lead recall
without weakening consent, opt-out or human-review guardrails.
