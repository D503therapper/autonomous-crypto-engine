"""12/3 daily studies - the board check: the "no units on <team>: missing ..." hold, run by run, off run.log - every
team that was held, went unheld for ONE board run and was held again (a one-run gap in the injury read), and whether a
pick posted in the gap.  python results/studies/daily_1203/hold_gaps.py"""
import re


def main():
    runs, cur = [], None
    for ln in open("data/sports/run.log", errors="replace"):
        if ln.startswith("public splits:"):
            cur = {"held": {}, "posted": [], "seen": False}
            runs.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"\s+no units on (.+?): missing (.+)", ln)
        if m:
            cur["held"][m.group(1)] = m.group(2).strip()
            cur["seen"] = True
        m = re.match(r"posted \w+ for (\S+): (.+?) (ML|[-+]?\d)", ln)
        if m:
            cur["posted"].append(m.group(2))
    board = [r for r in runs if r["seen"]]
    print("runs in the log:", len(runs), "- with a hold list:", len(board))
    gaps = 0
    for i in range(1, len(board) - 1):
        prev, here, nxt = board[i - 1]["held"], board[i]["held"], board[i + 1]["held"]
        for t in prev:
            if t not in here and t in nxt:
                gaps += 1
                print(f"  ONE-RUN GAP run {i}: {t} (held before: {prev[t]} | after: {nxt[t]})"
                      f"{' -> POSTED IN THE GAP: ' + ', '.join(board[i]['posted']) if any(t in p for p in board[i]['posted']) else ''}")
    print("one-run gaps:", gaps, "| team-runs held:", sum(len(r["held"]) for r in board))
    for i, r in enumerate(board):
        for p in r["posted"]:
            before = next((board[j]["held"].get(t) for j in range(i - 1, max(-1, i - 4), -1) for t in board[j]["held"] if t in p), None)
            after = next((board[j]["held"].get(t) for j in range(i + 1, min(len(board), i + 4)) for t in board[j]["held"] if t in p), None)
            print(f"  posted run {i}: {p} | held in the 3 runs before: {before} | after: {after}")


if __name__ == "__main__":
    main()
