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


LOWER = [("SECOND", 5), ("THIRD", 10), ("FOURTH", 50), ("FIFTH", 100)]


def parse_draw(date, text):
    """Row: date, 1st, front3 x2, last3 x2, last2, then 2nd..5th prizes as
    joined 6-digit strings ('' for all four if that draw's page was garbled)."""
    rec = {}
    for line in text.splitlines()[1:]:
        p = line.split()
        if p:
            rec[p[0]] = p[1:]
    try:
        row = [date, rec["FIRST"][0], *rec["THREE_FIRST"][:2],
               *rec["THREE_LAST"][:2], rec["TWO"][0]]
    except (KeyError, IndexError):
        return None
    if not (re.fullmatch(r"\d{6}", row[1]) and re.fullmatch(r"\d{2}", row[6])
            and all(re.fullmatch(r"\d{3}", x) for x in row[2:6])):
        return None
    low, ok = [], True
    for key, n in LOWER:
        vals = rec.get(key, [])
        good = [x for x in vals if re.fullmatch(r"\d{6}", x)]
        uniq = list(dict.fromkeys(good))
        if len(good) != len(vals) or not (n - 1 <= len(uniq) <= n):
            ok = False
        low.append("".join(uniq))
    return row + (low if ok else ["", "", "", ""])


def main():
    print("Downloading archive ...")
    raw = urllib.request.urlopen(ARCHIVE, timeout=60).read()
    draws = []
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in sorted(z.namelist()):
            m = re.search(r"lottonumbers/(\d{4}-\d{2}-\d{2})\.txt$", name)
            if not m or m.group(1) < "2015-09-01":
                continue
            row = parse_draw(m.group(1), z.read(name).decode("utf-8"))
            if row:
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
