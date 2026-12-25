# Adaptive query prediction

## How rankings work

The local predictor ranks up to three study topics for tomorrow. Each active day contributes once per topic. The candidate gives recent observations a seven-day half-life, reduced to three days after a detected change. Weekday evidence is weighted by recency and sample size. Similar-day follow-ups, planner context and recent feedback also contribute.

Routine detection compares the topic distributions of the last seven days and the preceding fourteen days. It also checks for a changed weekday pattern when enough comparable weeks exist. Sparse observations cannot establish a change.

Confidence describes the candidate's evidence and separation from the next topic. It is a heuristic score, not a probability. A low score can trigger the previous ranking. A candidate that trails the previous ranking by two first-choice matches over the latest eight paired observed days also falls back after at least five paired days. Candidate and baseline predictions continue to be saved for comparison and possible recovery.

The first forecast for each target date stays fixed. Updating suggestions changes the latest ranking and preserves the first forecast and paired predictions. Older records without paired rankings still count toward normal forecast accuracy and are excluded from the paired fallback comparison.

## Reproduce the comparison

Run `python prediction_benchmark.py`. The [reference output](../evidence/prediction-benchmark-v2.json) is checked by [the prediction tests](../test_prediction.py). Each forecast is made before the next day's topic is observed. Both rankings use the same history and planner context. The benchmark scores only days with an observation and both rankings available.

| Synthetic pattern | Paired days | Previous first | Candidate first | Selected first | Selected any | Fallback days |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weekly | 55 | 47 | 49 | 47 | 51 | 14 |
| Changed routine | 55 | 25 | 42 | 38 | 46 | 17 |
| Noisy | 55 | 33 | 32 | 31 | 46 | 21 |
| Sparse | 18 | 13 | 13 | 13 | 13 | 13 |

The selected ranking improves the changed-routine example and trails the previous ranking on the noisy example. These constructed sequences informed development of the weights. They provide a regression check and cannot establish performance on unseen students. The sparse scenario has 19 observed days, with one used to initialize history. No planner files or external services are used.

For a prospective personal evaluation, save forecasts before the target day and record actual questions as they occur. Review `python planner.py query-accuracy` after the day ends. Days without recorded questions are excluded. Keep private query history local.
