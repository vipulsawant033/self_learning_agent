# Quality checks and synthetic benchmarks

The [workflow](../.github/workflows/quality.yml) runs on pull requests, pushes to main and manual dispatch. It pairs Python 3.11 and 3.13 with Ubuntu and Windows. A separate Linux job checks both browser scripts, measures Python coverage and uploads available XML and JSON reports as `planner-quality` for 14 days.

## Reproduce the checks

Run in the repository root. The first four commands have no Python package dependencies. Node is required for JavaScript syntax checks.

```sh
python -m unittest -v
python evidence/replay.py
python benchmark.py
node --check web/app.js
node --check web/chat.js
```

In a development virtual environment, run the optional coverage checks.

```sh
python -m pip install coverage==7.18.0
python -m coverage run -m unittest -v
python -m coverage xml
python -m coverage report --fail-under=80
```

The Phase 11 local Windows run used Python 3.15.3 and passed 60 tests with 83.0% combined statement and branch coverage. The 80% floor applies to application Python as defined in [.coveragerc](../.coveragerc). It excludes tests, the benchmark driver and evidence scripts. Browser interactions, subprocess execution and optional model quality are outside this measurement. The [Phase 11 hosted workflow](https://github.com/vipulsawant033/self_learning_agent/actions/runs/50602122863) subsequently passed.

## What the benchmark measures

[The driver](../benchmark.py) creates synthetic inputs in memory. No personal files, model server or network access are needed. The first observation initializes each sequence. Every subsequent prediction is made before adding the corresponding outcome to history.

| Effort pattern | Scored tasks | Original error | Recommended error | Fallbacks |
| --- | ---: | ---: | ---: | ---: |
| Repeat 75, 80, 85, 80 minutes ten times | 39 | 20.13 min | 2.69 min | 0 |
| Twenty 90-minute tasks followed by twenty 60-minute tasks | 39 | 14.62 min | 3.51 min | 15 |

Errors are mean absolute deviations from actual minutes. Every original estimate is 60 minutes. The shift tests whether the recommendation returns to the original estimate when the earlier pattern stops helping.

| Query pattern | Scored days | Most frequent topic | Planner first choice | Any planner suggestion |
| --- | ---: | ---: | ---: | ---: |
| Eight identical weeks | 55 | 23 | 44 | 51 |
| Reverse the weekly order after four weeks | 55 | 23 | 28 | 47 |

The frequency baseline picks the most common previously observed topic, breaking ties by first appearance. Compare it with the first-choice column. The final column allows up to three suggestions. The drop from 44 to 28 first-choice hits shows sensitivity to routine changes. These constructed patterns cannot establish real student outcomes.

The scheduling comparison gives input order and the planner the same 90 minutes. Input order leaves 45 urgent minutes unfinished. The planner leaves zero. Both leave 195 total minutes unfinished.

## Reviewing changes

[The regression test](../test_benchmark.py) compares the complete result with the [versioned reference](../evidence/benchmark-v1.json). Investigate deviations before accepting them. For an intentional policy change, compare old and new outputs, explain the trade-off and commit the reviewed reference with the test. Version the dataset separately if its inputs change.

Storage uses a unique temporary file in the data directory and flushes it before replacement. [Failure tests](../test_storage.py) exercise failed flushes, failed replacements and legacy records. Concurrent processes can still overwrite each other's changes. Avoid editing from the CLI and dashboard simultaneously.
