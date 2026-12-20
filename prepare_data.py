import pandas as pd

# 1. Load only the columns we need
events = pd.read_csv("data/events.csv", usecols=[
    "id_odsp", "sort_order", "event_type", "event_team", "is_goal"])
games = pd.read_csv("data/ginf.csv", usecols=[
    "id_odsp", "date", "league", "season"])
games["date"] = pd.to_datetime(games["date"])

# 2. Turn each event into a letter (other events stay empty)
events["symbol"] = events["event_type"].map({4: "Y", 5: "S", 6: "R"})
events.loc[events["is_goal"] == 1, "symbol"] = "G"
events = events.dropna(subset=["symbol"])

# 3. Add date and season, then put everything in time order
df = events.merge(games, on="id_odsp")
df = df.sort_values(["date", "id_odsp", "sort_order"])


def get_sequence(team, season):
    rows = df[(df["event_team"] == team) & (df["season"] == season)]
    return "".join(rows["symbol"])


if __name__ == "__main__":
    print("Seasons:", sorted(df["season"].unique().tolist()))
    print("Teams:", sorted(df["event_team"].dropna().unique()))

    for team in ["Arsenal", "Chelsea"]:
        seq = get_sequence(team, 2014)
        print(team, len(seq), seq)

    df.to_csv("data/clean_events.csv", index=False)
