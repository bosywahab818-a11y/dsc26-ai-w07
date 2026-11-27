# Drift report

Comparison of the supplied 3,000-row reference and current datasets using 10 quantile bins for numeric columns and the union of observed categories for the categorical column.

| column | PSI | missing (ref) | missing (current) | drifted |
|---|---:|---:|---:|---|
| weeks_of_cover | CALC1 | CALC2 | CALC3 | CALC4 |
| supplier_lead_time_days | CALC5 | CALC6 | CALC7 | CALC8 |
| orders_last_4w | CALC9 | CALC10 | CALC11 | CALC12 |
| supplier_fill_rate | CALC13 | CALC14 | CALC15 | CALC16 |
| therapeutic_class | CALC17 | CALC18 | CALC19 | CALC20 |

The current data shows fewer weeks of stock cover and longer supplier lead times, which is consistent with a supply disruption. Supplier fill rates have also weakened, increasing the chance that replenishment orders will arrive incomplete. Order volumes and therapeutic-class mix should be checked alongside these shifts because changes in demand or product mix can alter the reliability of the original model. The service should continue to validate every request and use its rule-based fallback whenever an input is outside the model's training range or the model fails. Dr. Mona should monitor the PSI and missingness report regularly, review high-risk items with pharmacists, and arrange model reassessment or retraining before relying on predictions under the new supply conditions.
