# Drift report

The report compares 3,000 reference rows with 3,000 current rows, using 10 reference-quantile bins for numeric features and the union of categories for the categorical feature.

| column | PSI | missing (ref) | missing (current) | drifted |
|---|---:|---:|---:|---|
| weeks_of_cover | 1.2173 | 0.0000 | 0.0000 | yes |
| supplier_lead_time_days | 3.3172 | 0.0000 | 0.0000 | yes |
| orders_last_4w | 0.0037 | 0.0000 | 0.0000 | no |
| supplier_fill_rate | 3.7145 | 0.0310 | 0.1567 | yes |
| therapeutic_class | 0.0023 | 0.0000 | 0.0000 | no |

Weeks of cover has shifted sharply downward, meaning branches are holding less stock than during the reference period. Supplier lead times have risen substantially, which is consistent with slower replenishment during the supply shock. Supplier fill rates have also deteriorated, and missing fill-rate values increased from 3.1% to 15.7%, so both the supply signal and its data quality need attention. Recent order counts and therapeutic-class mix remain comparatively stable, suggesting the shift is concentrated in supply availability rather than a broad change in demand or product mix. The service should flag the drift for review, keep its range checks and rule-based fallback active, monitor missing fill rates, and have Dr. Mona review high-risk shortages while the model is reassessed before being trusted under the new conditions.
