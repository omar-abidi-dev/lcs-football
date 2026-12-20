import sys

# Python stops at 1,000 nested calls by default. The memo version needs more.
sys.setrecursionlimit(100_000)


# Version 1: ITERATIVE. Fills a table with two loops. Time: O(n*m)
def lcs_iterative(a, b):
    n, m = len(a), len(b)
    table = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])

    return table[n][m]


# Version 2: PLAIN RECURSIVE. Calls itself on shorter strings. Time: exponential
def lcs_recursive(a, b):
    # solve(i, j) = LCS length of the first i letters of a and first j letters of b
    def solve(i, j):
        if i == 0 or j == 0:          # base case: one string is empty
            return 0
        if a[i - 1] == b[j - 1]:      # last letters match
            return solve(i - 1, j - 1) + 1
        return max(solve(i - 1, j), solve(i, j - 1))

    return solve(len(a), len(b))


# Version 3: RECURSIVE + MEMO. Same rules, but saves every answer. Time: O(n*m)
def lcs_memo(a, b):
    # -1 means "not solved yet"
    memo = [[-1] * (len(b) + 1) for _ in range(len(a) + 1)]

    def solve(i, j):
        if i == 0 or j == 0:
            return 0
        if memo[i][j] != -1:          # already solved: reuse the answer
            return memo[i][j]
        if a[i - 1] == b[j - 1]:
            memo[i][j] = solve(i - 1, j - 1) + 1
        else:
            memo[i][j] = max(solve(i - 1, j), solve(i, j - 1))
        return memo[i][j]

    return solve(len(a), len(b))


if __name__ == "__main__":
    tests = [("YGYGR", "GYYGG", 3), ("GGG", "GGG", 3),
             ("GGG", "YYY", 0), ("", "GYR", 0)]
    for a, b, expected in tests:
        results = [lcs_iterative(a, b), lcs_recursive(a, b), lcs_memo(a, b)]
        ok = results == [expected] * 3
        print("OK   " if ok else "WRONG", repr(a), repr(b),
              "got", results, "expected", expected)

    import pandas as pd
    events = pd.read_csv("data/clean_events.csv")
    season = events[events["season"] == 2014]
    x = "".join(season.loc[season["event_team"] == "Arsenal", "symbol"])
    y = "".join(season.loc[season["event_team"] == "Chelsea", "symbol"])
    # lcs_recursive is left out here: 99 and 116 letters would never finish
    print("Arsenal vs Chelsea, iterative:", lcs_iterative(x, y))
    print("Arsenal vs Chelsea, memo:     ", lcs_memo(x, y))
