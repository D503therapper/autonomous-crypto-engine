"""12/3 daily studies - one screen of every *_out.txt: the pool line of each band, every cell at |z| 1.8+, its placebo,
and how many side cells were cut in all.  python results/studies/daily_1203/digest2.py [min z]"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    zmin = float(sys.argv[1]) if len(sys.argv) > 1 else 1.8
    cells = 0
    for fn in sorted(glob.glob(os.path.join(HERE, "s*_out.txt"))):
        print("####", os.path.basename(fn))
        lines = open(fn).read().split("\n")
        for i, ln in enumerate(lines):
            if ln.startswith("== "):
                print(ln[:110])
                continue
            m = re.search(r"\(z ([-+][\d.]+)\)", ln)
            if not m:
                if " ATS " in ln or ln.startswith("TOTAL"):
                    cells += 1
                    z = re.search(r"ALL\s+(\d+)\s+([-+][\d.]+)% z([-+][\d.]+)", ln)
                    if z and int(z.group(1)) >= 100 and abs(float(z.group(3))) >= 2.6 and "BASE" not in ln and "POOL" not in ln:
                        print("   ", re.sub(r"\s+", " ", ln)[:230])
                continue
            cells += 1
            if abs(float(m.group(1))) >= zmin or ln.startswith(("POOL", "EVERY")):
                print("  ", re.sub(r"\s+", " ", ln)[:230])
                for j in (1, 2):
                    if i + j < len(lines) and ("placebo" in lines[i + j] or "seasons" in lines[i + j]):
                        print("       ", lines[i + j].strip()[:200])
    print("cells cut:", cells)


if __name__ == "__main__":
    main()
