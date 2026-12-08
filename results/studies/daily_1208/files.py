"""12/8 daily studies - what the side files hold (shape and a sample), to find columns no study has read.
python results/studies/daily_1208/files.py <name.json> [...]"""
import gzip
import json
import sys


def shape(x, d=0):
    if isinstance(x, dict):
        ks = list(x.keys())
        return f"dict[{len(ks)}] keys {ks[:8]}" + (" -> " + shape(x[ks[0]], d + 1) if ks and d < 3 else "")
    if isinstance(x, list):
        return f"list[{len(x)}]" + (" of " + shape(x[0], d + 1) if x and d < 3 else "")
    return repr(x)[:80]


def main():
    for fn in sys.argv[1:]:
        p = "data/sports/" + fn
        try:
            if fn.endswith(".gz"):
                with gzip.open(p, "rt") as f:
                    rows = [json.loads(next(f)) for _ in range(2)]
                print(fn, "first rows:", json.dumps(rows)[:1500])
            else:
                print(fn, shape(json.load(open(p)))[:700])
        except Exception as e:  # noqa: BLE001
            print(fn, "ERR", e)


if __name__ == "__main__":
    main()
