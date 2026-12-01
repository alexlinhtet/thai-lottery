"""Refresh data.js with the latest Thai Government Lottery results.

Downloads the public archive github.com/vicha-w/thai-lotto-archive,
reads every draw since 1 Sep 2015 and writes data.js next to this file.
Run:  python update_data.py
"""
import io
import json
import os
import re
import urllib.request
import zipfile

ARCHIVE = "https://github.com/vicha-w/thai-lotto-archive/archive/refs/heads/master.zip"
HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    print("Downloading archive ...")
    raw = urllib.request.urlopen(ARCHIVE, timeout=60).read()
    draws = []
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in sorted(z.namelist()):
            m = re.search(r"lottonumbers/(\d{4}-\d{2}-\d{2})\.txt$", name)
            if not m or m.group(1) < "2015-09-01":
                continue
            rec = {}
            for line in z.read(name).decode("utf-8").splitlines()[1:]:
                p = line.split()
                if not p:
                    continue
                key, vals = p[0], p[1:]
                if key == "FIRST":
                    rec["p1"] = vals[0]
                elif key == "THREE_FIRST":
                    rec["f3"] = vals
                elif key == "THREE_LAST":
                    rec["l3"] = vals
                elif key == "TWO":
                    rec["l2"] = vals[0]
            try:
                row = [m.group(1), rec["p1"], *rec["f3"][:2], *rec["l3"][:2], rec["l2"]]
            except (KeyError, TypeError):
                print("Skipped incomplete draw", m.group(1))
                continue
            ok = (re.fullmatch(r"\d{6}", row[1]) and re.fullmatch(r"\d{2}", row[6])
                  and all(re.fullmatch(r"\d{3}", x) for x in row[2:6]))
            if ok:
                draws.append(row)
            else:
                print("Skipped malformed draw", m.group(1))

    if len(draws) < 200:
        raise SystemExit("Too few draws found; data.js left unchanged.")
    out = os.path.join(HERE, "data.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("window.LOTTO_DATA=" + json.dumps(draws, separators=(",", ":")) + ";\n")
    print(f"Wrote {len(draws)} draws, latest {draws[-1][0]}, to data.js")


if __name__ == "__main__":
    main()
