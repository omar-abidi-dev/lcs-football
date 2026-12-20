# Comparing football seasons with LCS

Project for CAK2BAB2 Analysis of Algorithm Complexity, odd semester 2026/2027.
Omar Abidi, NIM 1012560002, class IF-49-INT.

Each team's season is written as a string of events: `G` (goal), `Y` (yellow card),
`S` (second yellow card) and `R` (red card). The Longest Common Subsequence (LCS)
measures how similar two seasons are. The project compares the running time of
iterative and recursive solutions.

![The application](app_screenshot.png)

## Algorithms (`lcs.py`)

| Version | Time complexity |
| --- | --- |
| Iterative | O(n·m) |
| Plain recursive | Exponential, O(2^(n+m)) in the worst case |
| Recursive + memo | O(n·m) |

## Run the app

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Files

- `lcs.py`: the three LCS versions, with small tests
- `app.py`: the Streamlit application
- `benchmark.py`: measures running times and draws the graphs
- `prepare_data.py`: turns the raw dataset into `data/clean_events.csv`

## Results

![Small inputs](graph_small.png)
![Large inputs](graph_large.png)

## Data

`data/clean_events.csv` is derived from the
[Football Events dataset on Kaggle](https://www.kaggle.com/secareanualin/football-events).
It is enough to run the app and the benchmark. To rebuild it, download `events.csv` and
`ginf.csv` from Kaggle into `data/` and run `python prepare_data.py`.
