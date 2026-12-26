# Population tools 0.6.0

See the [root researcher guide](../../README.md) and [data card](DATA_CARD.md). The fixed population is ORTA-001-v1.0.0. Core commands require only the Python standard library.

Run from this directory:

```bash
python3 population.py validate
python3 population.py create study_a --study-id study_a --seed 71 --size 500 --stratified --arms control treatment
python3 population.py create study_b --study-id study_b --seed 72 --include study_a/baseline.csv --stratified --arms A B
python3 population.py create study_c --study-id study_c --seed 73 --exclude study_a/assignment.csv --size 500
python3 population.py replicate study_a study_a_replication
python3 validate.py
```

For complete clusters use `--unit class_id` or `--unit teacher_id`; `--size` counts units. Stratification is learner-level only. Inclusion requires complete clusters for cluster designs. Exclusion removes entire selected units. Open `Population_Catalog_v1.0.0.html` offline to filter and export CSV; filtering is not random assignment.

Python API (run from this directory):

```python
from population import load, select, attach, create_study, rerun
from sampling import plan
learners = load()
assignments = plan(learners, seed=310, n_units=600, arms=('A','B','C'), stratify='band')
subset = select('examples/B_reading/baseline.csv')
joined = attach(subset, 'examples/B_reading/assignment.csv', prefix='reading')
```

`load` returns immutable records; `select` validates baseline fields; `attach` requires exactly one row per learner and prefixes extra fields. Store repeated measurements separately in long format. `create_study` writes baseline, assignment, empty outcome template and metadata. `rerun` verifies source and input hashes; use the original release for studies made under older source hashes.

`examples.py` reconstructs three historical examples in `new_examples`. A and B share 500 baseline profiles; C has no shared learner, classroom or teacher. Historical identifiers and arm labels are preserved for deterministic compatibility. These examples do not generate intervention outcomes. `validate.py --full` additionally checks legacy generation and 25 mathematics cells with NumPy. The original generation environment was Python 3.12.16 / NumPy 2.3.5; cross-platform floating-point differences are possible. Never regenerate with a different population size to sample learners.
