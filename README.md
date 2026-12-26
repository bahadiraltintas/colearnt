# CoLearnT — Computational Learner Testbed

**v1.0.8 | Reference population v1.0.0 | Population tools 0.6.0**

CoLearnT is an intervention-independent research infrastructure for reproducible educational simulations. It provides 10,000 fixed synthetic lower-secondary learner profiles, 400 classrooms, 200 teachers, reproducible sampling and assignment, and scientific experiment implementations. It is not a universal intervention simulator or a representative real population.

## Quick start

After v1.0.8 is published, clone the release:

```bash
git clone --branch v1.0.8 https://github.com/bahadiraltintas/colearnt.git
cd colearnt
sha256sum -c SHA256SUMS.txt
python3 src/Research_Population_v0.5/population.py validate
```

Core population tools use only the Python standard library. For scientific experiments, use Python 3.10 (CI environment):

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-py310.txt
python run_all.py --list
```

## Three ways to use the population

- Open [the offline catalogue](src/Research_Population_v0.5/Population_Catalog_v1.0.0.html) in a browser to filter and export learners. This is criterion-based selection, not randomized assignment.
- Import [the reference CSV](data/Reference_Student_Population_v1.0.0.csv) into Python, R, SPSS, MATLAB or Excel. Use UTF-8, comma separator, decimal point, and text for the first five fields. Never overwrite the reference CSV.
- Use the English CLI or Python API for seeded sampling and assignment. See [population tools](src/Research_Population_v0.5/README.md).

## Reference variables

| Field | Meaning |
|---|---|
| population_id | Fixed population identifier |
| student_id | Persistent learner ID |
| class_id | Classroom ID (25 learners) |
| teacher_id | Teacher ID (two classrooms) |
| band | Initial knowledge quantile band |
| k0 | Initial knowledge index |
| b | Composite learning propensity |
| m0 | Initial motivation |
| h_relative | Relative half-life multiplier |

These are synthetic modelling parameters, not measured psychometric scores. See the [data card](src/Research_Population_v0.5/DATA_CARD.md) for distributions and assumptions.

## Example: adaptive learning research

From the repository root, create a stratified cohort with two arms:

```bash
python3 src/Research_Population_v0.5/population.py create /tmp/adaptive_study \
  --study-id adaptive01 --seed 42 --size 1000 --stratified --arms control adaptive
```

Choose a new output directory for each study. The 1,000 learners and two arms are illustrative, not a power analysis. The tool writes `baseline.csv`, `assignment.csv`, `outcome_template.csv` and `study.json`. The researcher defines the learning dynamics, control and adaptive intervention, assessment, retention interval and analysis. No intervention outcomes are automatically generated. Report effect sizes, uncertainty, sensitivity to assumptions and clustering where appropriate.

### Reuse and independent cohorts

```bash
python3 src/Research_Population_v0.5/population.py create /tmp/reuse_study \
  --study-id reuse01 --seed 43 --include /tmp/adaptive_study/baseline.csv --stratified --arms A B
python3 src/Research_Population_v0.5/population.py create /tmp/disjoint_study \
  --study-id disjoint01 --seed 44 --exclude /tmp/adaptive_study/assignment.csv --size 500
python3 src/Research_Population_v0.5/population.py replicate /tmp/adaptive_study /tmp/replicated_study
```

Reuse starts from the original baseline, not learned states. Learner-level exclusion does not eliminate shared classrooms or teachers. For complete clusters use `--unit class_id` or `--unit teacher_id`; `--size` counts units, not learners. Use `create --help` for all options. Historical study metadata requires the original source release because source hashes are checked.

## Research workflow

1. Define the research question and assumptions.
2. Select learners and assign experimental arms.
3. Implement and justify the learning and intervention models.
4. Simulate outcomes in separate study files.
5. Analyze uncertainty, sensitivity and robustness.
6. Report software and population versions, hashes, seeds, sampling unit, assignment, models, outcomes and limitations.

Potential applications include adaptive learning, spaced repetition, retrieval practice, gamification, intelligent tutoring and knowledge tracing. Shared profiles alone do not guarantee comparable or independent results.

## Scientific experiments and validation

```bash
python run_all.py --mode quick --output /tmp/colearnt-quick
python -m pip install pytest
python -m pytest -q -p no:cacheprovider src/Research_Population_v0.5
```

The package includes population verification, recovery, identifiability, robustness, sensitivity, numerical reliability, Bayesian diagnostics and empirical analysis implementations. Full empirical reproduction and independent external validation remain unverified. The custom SPSS reader is not independently validated. Do not use this framework for high-stakes decisions about real learners.

## Empirical reproduction

Obtain external data independently under provider terms:

- TIMSS: https://doi.org/10.58150/iea_timss_2023_longitudinal_g9_data_edition_1
- ASSISTments: https://sites.google.com/site/assistmentsdata/home/2009-2010-assistment-data/skill-builder-data-2009-2010

See `docs/External_Data_SHA256.txt`. Use a fresh output directory:

```bash
python run_all.py --mode all --external-data /path/to/data --output /path/to/new-results
```

Factor, invariance and partial invariance require locally regenerated Polychoric_kor.csv, Polychoric_swe.csv and Polychoric_jor.csv from the latent experiment. Alternatively pass `--polychoric-dir /path/to/latent-output`. Missing inputs are reported as skips and cause nonzero exit. Do not redistribute local empirical outputs without rights review. Raw external datasets and archived empirical outputs are excluded.

## Citation and licensing

Cite the exact release and population version. See [CITATION.cff](CITATION.cff). No DOI assigned yet. Original software: MIT; original synthetic data and documentation: CC BY 4.0. Third-party rights are not granted. See [LICENSE.md](LICENSE.md).

Author: Bahadir Altintas, Bolu Abant Izzet Baysal University. ORCID: https://orcid.org/0000-0002-6633-8480.

## Compatibility

The historical directory name `Research_Population_v0.5` is retained to avoid breaking existing paths. Historical serialized IDs, arm labels and legacy CSV headers are preserved for deterministic reproduction. Use v1.0.7 to replicate studies created under that release. New user-facing commands and documentation are English. The reference CSV SHA-256 remains `c25b36d7a29fa546d1521466ebf62ad43921e7648072bcb283094d6f4c85cbdf`.
