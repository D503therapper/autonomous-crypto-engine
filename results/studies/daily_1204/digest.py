"""12/4 daily studies - the short read of the *_out.txt files: every moneyline cell at |z| 1.9+ on 60+ (with its
placebo line), every ATS / total cell 2.5+ points off its base on 150+ in both halves, and the cell count.
python results/studies/daily_1204/digest.py [file prefix ...]"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    pre = sys.argv[1:] or ["s"]
    cells = 0
    for f in sorted(glob.glob(os.path.join(HERE, "*_out.txt"))):
        b = os.path.basename(f)
        if not any(b.startswith(p) for p in pre) or b.startswith("lead") or b.startswith("lt_"):
            continue
        lines = open(f).read().split("\n")
        print("#####", b)
        base = {}
        for i, ln in enumerate(lines):
            if ln.startswith("== "):
                print(ln)
                continue
            m = re.search(r" n +(\d+) won +(\d+) vs +([\d.]+) expected \(z ([+-][\d.]+)\) flat +([+-][\d.]+)%", ln)
            if m:
                cells += 1
                if ln.startswith("POOL"):
                    print("   " + ln[:200])
                elif abs(float(m.group(4))) >= 1.9 and int(m.group(1)) >= 60:
                    print("   " + ln[:215])
                    for j in (i + 1, i + 2):
                        if j < len(lines) and "placebo" in lines[j]:
                            print("        " + lines[j].strip()[:60])
                continue
            m = re.search(r"^(.*?)\s+ALL +(\d+) +([+-][\d.]+)% z([+-][\d.]+) \| TRAIN +(\d+) +([+-][\d.]+)%.*HELD +(\d+) +([+-][\d.]+)%", ln)
            if m:
                cells += 1
                name, n, roi = m.group(1), int(m.group(2)), float(m.group(3))
                kind = "ATS" if name.endswith("ATS") else name.rsplit(": ", 1)[-1]
                if name.startswith("POOL") or "BASE" in name:
                    base[kind] = roi
                    print("   " + ln[:130])
                elif n >= 150 and kind in base and abs(roi - base[kind]) >= 2.5 and \
                        (float(m.group(6)) - base[kind]) * (roi - base[kind]) > 0 and \
                        (float(m.group(8)) - base[kind]) * (roi - base[kind]) > 0:
                    print("   " + ln[:130] + " ... HELD" + ln.split("HELD")[-1][:40])
    print("cells read:", cells)


if __name__ == "__main__":
    main()
