import os
import statistics
import time

import pandas as pd
import streamlit as st

from lcs import lcs_iterative, lcs_memo, lcs_recursive

# Plain recursion is exponential, so it only gets the first few letters
PLAIN_LIMIT = 12
LETTERS = "G = goal, Y = yellow card, S = second yellow card, R = red card"


@st.cache_data
def load_events():
    return pd.read_csv("data/clean_events.csv")


def get_sequence(events, team, season):
    """Join all event letters of one team in one season, in time order."""
    rows = events[(events["event_team"] == team) & (events["season"] == season)]
    return "".join(rows["symbol"])


def measure(lcs, a, b):
    """Run an LCS function 5 times. Return its result and median time in ms."""
    times = []
    for _ in range(5):
        start = time.perf_counter()
        result = lcs(a, b)
        times.append((time.perf_counter() - start) * 1000)
    return result, statistics.median(times)


def timing_table(a, b, versions):
    rows = []
    for name, complexity, lcs in versions:
        result, ms = measure(lcs, a, b)
        rows.append({"Version": name, "Time complexity": complexity,
                     "LCS length": result, "Time (ms)": f"{ms:.4f}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True)


def show_comparison(a, b):
    """Show the LCS, the similarity and the running times for two sequences."""
    length = lcs_iterative(a, b)
    similarity = 100 * length / max(len(a), len(b))

    col1, col2, col3 = st.columns(3)
    col1.metric("LCS length", length)
    col2.metric("Similarity", f"{similarity:.1f}%")
    col3.metric("Sequence lengths", f"{len(a)} and {len(b)}")

    fast = [("Iterative", "O(n·m)", lcs_iterative),
            ("Recursive + memo", "O(n·m)", lcs_memo)]
    plain = [("Plain recursive", "Exponential", lcs_recursive)]

    st.subheader("Running time, full sequences")
    timing_table(a, b, fast)

    st.subheader(f"Running time, first {PLAIN_LIMIT} letters at most")
    timing_table(a[:PLAIN_LIMIT], b[:PLAIN_LIMIT], fast + plain)
    st.caption("Plain recursion is only timed on short sequences because "
               "its running time grows exponentially.")


st.set_page_config(page_title="Football LCS", page_icon="⚽")
st.title("Comparing football seasons with LCS")
st.write("Each season is written as a sequence of goals and cards. The Longest "
         "Common Subsequence (LCS) shows how similar two teams' sequences are.")

teams_tab, custom_tab, graphs_tab = st.tabs(
    ["Compare teams", "Try your own", "Benchmark graphs"])

with teams_tab:
    events = load_events()
    seasons = sorted(events["season"].unique().tolist(), reverse=True)
    season = st.selectbox("Season", seasons,
                          format_func=lambda year: f"{year - 1}/{year}")

    teams = sorted(events.loc[events["season"] == season, "event_team"].dropna().unique())
    col_a, col_b = st.columns(2)
    team_a = col_a.selectbox("Team A", teams,
                             index=teams.index("Arsenal") if "Arsenal" in teams else 0)
    team_b = col_b.selectbox("Team B", teams,
                             index=teams.index("Chelsea") if "Chelsea" in teams else 0)

    seq_a = get_sequence(events, team_a, season)
    seq_b = get_sequence(events, team_b, season)
    show_comparison(seq_a, seq_b)

    with st.expander("Show the two sequences"):
        st.caption(LETTERS)
        st.write(team_a)
        st.code(seq_a, language=None, wrap_lines=True)
        st.write(team_b)
        st.code(seq_b, language=None, wrap_lines=True)

with custom_tab:
    st.caption(LETTERS)
    text_a = st.text_input("Sequence A", "YGYGR", max_chars=300).strip().upper()
    text_b = st.text_input("Sequence B", "GYYGG", max_chars=300).strip().upper()
    if not text_a or not text_b:
        st.warning("Enter at least one letter in both boxes.")
    elif set(text_a + text_b) - set("GYSR"):
        st.warning("Use only the letters G, Y, S and R.")
    else:
        show_comparison(text_a, text_b)

with graphs_tab:
    files = ["graph_small.png", "graph_large.png", "data/benchmark.csv"]
    if all(os.path.exists(file) for file in files):
        st.image("graph_small.png")
        st.image("graph_large.png")
        results = pd.read_csv("data/benchmark.csv")
        st.subheader("Median running time (ms)")
        st.dataframe(results.pivot(index="n", columns="version", values="time_ms"))
    else:
        st.info("No results yet. Run `python benchmark.py` first, then reload this page.")
