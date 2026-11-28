"""11/28 daily studies - the automated runner's flag: "spread vs moneyline" first marked the NBA as proven on
11/28 07:28Z (1 of 60 runs). What is that cell? (sports_ats.study: fit b on the older half of the games, grade the
side it points to on the newer half where the moneyline's margin and the spread sit 1+ point apart; 52.4%+ = proven.)
python results/studies/daily_1128/runner_flag.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import sports_ats as ats  # noqa: E402
import sports_data as sd  # noqa: E402


def hit(b, rs):
    t = [(x, y) for _, x, y in rs if abs(x) >= 1]
    h = [y if ats._sig(b * x) > 0.5 else 1 - y for x, y in t]
    return (sum(h) / len(h) if h else 0.0), len(h)


def main():
    out = []
    for lg in ats.LEAGUES:
        rs = ats.rows(sd.load_games(lg), lg)
        half = len(rs) // 2
        out.append(f"{lg}: {len(rs)} games; the split falls on {rs[half][0][:10]}")
        for cut in (half - 200, half - 50, half - 11, half, half + 50, half + 200):
            b = ats.fit(rs[:cut])
            ht, nt = hit(b, rs[cut:])
            hi, ni = hit(b, rs[:cut])
            out.append(f"   older {cut:5d} games: b {b:+.5f} | its OWN half {hi:.4f} on {ni} | the newer half {ht:.4f} on {nt}"
                       f" | the dog side (b<0) on the newer half {hit(-1.0, rs[cut:])[0]:.4f}")
        by = {}
        for st, x, y in rs:
            if abs(x) >= 1:
                s = int(st[:4]) + (1 if st[5:7] >= "08" else 0)
                h = y if x < 0 else 1 - y              # the side a NEGATIVE b points to
                by.setdefault(s, []).append(h)
        out.append("   by season, the side a negative b points to: " + "  ".join(f"{s} {sum(v)/len(v):.3f}/{len(v)}" for s, v in sorted(by.items())))
    txt = "\n".join(out)
    print(txt)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "runner_flag_out.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
