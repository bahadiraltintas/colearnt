# CoLearnT v1.0.7 — public release candidate
Computational Learner Testbed. Distribution-only revision; reference population v1.0.0 unchanged. Synthetic lower-secondary cohort, not a representative or independently validated real population.

## Usage
Python 3.10: install requirements-py310.txt in a virtual environment. Run `python run_all.py --list` or `python run_all.py --mode quick --output /tmp/colearnt-quick`. The runner and dependency files originate from the earlier local v1.0.5 package, not the uploaded Git archive (which omitted them). No new experiments were run for this candidate.

## Empirical reproduction
Obtain TIMSS and ASSISTments data independently under provider terms. See docs/External_Data_SHA256.txt. Use a fresh output directory and `python run_all.py --mode all --external-data /path/to/data --output /path/to/new-results`. Factor, invariance and partial invariance require locally regenerated Polychoric_kor.csv, Polychoric_swe.csv and Polychoric_jor.csv from the latent experiment. Alternatively pass `--polychoric-dir /path/to/latent-output`. Missing inputs are reported as skips and cause nonzero exit. Do not publish local empirical outputs without rights review. The custom SPSS reader is not independently validated. Full numerical reproduction is not established.

TIMSS: https://doi.org/10.58150/iea_timss_2023_longitudinal_g9_data_edition_1
ASSISTments: https://sites.google.com/site/assistmentsdata/home/2009-2010-assistment-data/skill-builder-data-2009-2010
Feng, M., Heffernan, N. T., & Koedinger, K. R. (2009). Addressing the assessment challenge in an Intelligent Tutoring System that tutors as it assesses. User Modeling and User-Adapted Interaction, 19, 243–266.

## Release status
Candidate only. Manuscripts, private logs, empirical output files and Git history excluded. Supplementary audit, bibliography, ownership, ethics and release approval remain pending. See LICENSE.md. No DOI assigned.
