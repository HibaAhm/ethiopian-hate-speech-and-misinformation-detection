# Evaluation artifacts

Code that computes scores lives in `src/ehsmd/evaluation/`. This directory stores future reports and figures.

`src/ehsmd/evaluation/metrics.py` can score arrays a caller passes in. Those numbers are not project results. Do not save a report here until a model has been evaluated on a real held-out split.

Git ignores `reports/` and `figures/` except the placeholder files.
