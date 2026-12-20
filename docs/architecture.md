# How a notice becomes a study plan

```mermaid
flowchart TD
    A[Course notice] --> B[Parse and review]
    B --> C[(Local study data)]
    D[Dashboard and CLI] --> C
    E[Calendar snapshot] --> C
    C --> F[Free windows and deadline ranking]
    F --> G[Study blocks and shortfalls]
    G --> H[Dashboard and calendar export]
    C --> I[Effort estimates and topic forecasts]
    I --> J[Briefing worker]
    J --> K[(Two daily cache files)]
    C --> L[Outcome evaluation]
    L --> H
```

| Boundary | Source and responsibility |
| --- | --- |
| Input | [notices.py](../notices.py) and [notice_dates.py](../notice_dates.py) extract supported English patterns. [planner.py](../planner.py) requests approval. |
| Planning | [scheduling.py](../scheduling.py) subtracts busy periods, ranks work and allocates up to 30 minutes at a time. [calendar_io.py](../calendar_io.py) exchanges local calendar files. |
| Learning | [learning.py](../learning.py) compares estimates with logged effort. [behaviour.py](../behaviour.py) ranks question topics. [evaluation.py](../evaluation.py) reports observed outcomes. |
| Presentation | [dashboard.py](../dashboard.py) serves the [web interface](../web/index.html) on loopback and serializes dashboard writes. |
| State | [storage.py](../storage.py) replaces the JSON file after writing. [briefing.py](../briefing.py) writes separate cache files and checks whether their inputs have changed. |

Codex assisted development. The application runs local parsing, scheduling and statistical routines without calling a hosted model. A single JSON file simplifies inspection but has no cross-process transaction lock. Avoid concurrent CLI and dashboard edits.
