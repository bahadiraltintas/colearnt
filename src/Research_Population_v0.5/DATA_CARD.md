# ORTA-001-v1.0.0 — Data card

## Purpose and scope
A fixed synthetic lower-secondary cohort for comparing research designs with identical baseline profiles. No real individual records, adults, other school stages, school identifiers, age, gender, socioeconomic status, teacher quality or peer relationships are included. The 10,000 profiles and cluster links originate in v0.4. They are not representative of any country or independently validated psychometric measurements.

## Numerical definition
- k0: Beta(2,6), initial knowledge index, not a test score. Five theoretical quantile bands use F(k)=1-(1-k)^6(1+6k), cut at 0.2, 0.4, 0.6, 0.8. Do not reband subsets.
- b: product of independent Beta(3,9) and Beta(8,2) draws; the two components were not separately identifiable in the earlier dynamics.
- m0: Beta(7,3), initial motivation, not a questionnaire score.
- h_relative: dimensionless exp(0.55 Z) multiplier, Z standard normal, rank reordered for positive dependence with b. Observed correlation of b with log(h_relative) is about 0.338. This dependence is assumed. H in days equals the study-specific scale times h_relative; the historical 14.58-day scale is not part of the baseline.

| Band | Count | Share |
|---|---:|---:|
| A1 | 1928 | 19.28% |
| A2 | 1968 | 19.68% |
| A3 | 2020 | 20.20% |
| A4 | 1960 | 19.60% |
| A5 | 2124 | 21.24% |

## Research design
Reuse identical profiles as paired observations, not new independent people. Report reuse across publications. Learner exclusion does not imply classroom or teacher exclusion; teacher-level exclusion separates all three. Disjoint cohorts still share generation assumptions and do not provide external validation. Each study starts from baseline unless an explicit longitudinal state transfer is defined. Specify subject-specific knowledge, item difficulty, learning updates, intervention and measurement separately. Historical mathematics parameters are not automatically applicable to reading or other domains.

Sampling and assignment use separate SHA-256 rankings of seed, stage and ID. Stratified sampling uses largest remainder and cyclic assignment; counts differ by at most one within each band and overall. Cluster balance is by unit; account for clustering in analysis and uncertainty.

## Versioning and reporting
Keep the reference CSV and identifiers unchanged. Changes to profiles or cluster links require a new population version; independent populations require a different ID. Report population hash, inclusion/exclusion, software version, sampling unit, seeds, model, intervention, outcome and parameterization. See root LICENSE.md for licensing. No DOI has been assigned.

Reference CSV SHA-256: `c25b36d7a29fa546d1521466ebf62ad43921e7648072bcb283094d6f4c85cbdf`.

## Suggested methods wording
Baseline profiles were drawn from ORTA-001-v1.0.0, a synthetic lower-secondary cohort of 10,000 learners. Learner IDs, classroom and teacher links, initial knowledge and band, composite learning propensity, initial motivation and relative half-life were fixed. Subject-specific features, assignments and outcomes were stored separately. Findings are limited to the stated simulation assumptions. Add the study sample size, assignment unit, model and overlap with earlier studies.
