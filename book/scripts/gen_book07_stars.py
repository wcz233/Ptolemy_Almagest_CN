#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_book07_stars.py
Reads book/data/star_catalog/book07_ch05_catalog.csv, runs comprehensive
astronomical & philological audits against Heiberg (1903) Vol. I Pars II (H38-H105),
and generates book/public_chapters/book07/generated_b07_ch05_catalog.tex.
"""

import csv
import os
import re
from collections import Counter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BOOK_DIR = os.path.dirname(SCRIPT_DIR)
CSV_PATH = os.path.join(BOOK_DIR, "data", "star_catalog", "book07_ch05_catalog.csv")
OUT_TEX = os.path.join(BOOK_DIR, "public_chapters", "book07", "generated_b07_ch05_catalog.tex")

VALID_SIGNS = {
    "白羊座", "金牛座", "双子座", "巨蟹座", "狮子座", "室女座",
    "天秤座", "天蝎座", "人马座", "摩羯座", "宝瓶座", "双鱼座",
}
VALID_MINS = {0, 10, 15, 20, 30, 40, 45, 50}
VALID_MAGS = {"", "1", "2", "3", "4", "5", "6"}
VALID_QUALS = {"", "较亮", "较暗", "暗星", "星云状"}

# Constellation metadata: extra ancient title note, Heiberg page range, informata header,
# and Ptolemy's exact declared in-figure & informata subtotals from Heiberg (1903) H38-H105.
CONST_INFO = {
    1:  ("北天第一星座", "H38–H39", "",
         "星座周围形象外星（\\grk{ὁ περὶ αὐτὴν ἀμόρφωτος}）",
         "星座内共 7 颗星，其中二等星 2 颗、三等星 1 颗、四等星 4 颗。",
         "星座外共 1 颗星，四等星。"),
    2:  ("北天第二星座", "H38–H43", "",
         "大熊座下方形象外星（\\grk{Τῶν ὑπʼ αὐτὴν ἀμορφώτων}）",
         "星座内共 27 颗星，其中二等星 6 颗、三等星 8 颗、四等星 8 颗、五等星 5 颗。",
         "星座外共 8 颗星，其中三等星 1 颗、四等星 2 颗、五等星 1 颗、暗星 4 颗。"),
    3:  ("北天第三星座", "H42–H47", "", "",
         "星座内共 31 颗星，其中三等星 8 颗、四等星 16 颗、五等星 5 颗、六等星 2 颗，合计 31 颗。",
         ""),
    4:  ("北天第四星座", "H46–H49", "",
         "仙王座周围形象外星（\\grk{Τῶν περὶ Κηφέα ἀμορφώτων}）",
         "星座内共 11 颗星，其中三等星 1 颗、四等星 7 颗、五等星 3 颗。",
         "星座外共 2 颗星，其中四等星 1 颗、五等星 1 颗。"),
    5:  ("北天第五星座", "H48–H51", "",
         "牧夫座下方形象外星（\\grk{Ὁ ὑπʼ αὐτὸν ἀμόρφωτος}）",
         "星座内共 22 颗星，其中三等星 4 颗、四等星 9 颗、五等星 9 颗。",
         "星座外共 1 颗星，一等星（大角）。"),
    6:  ("北天第六星座", "H52–H53", "", "",
         "星座内共 8 颗星，其中二等星 1 颗、四等星 5 颗、五等星 1 颗、六等星 1 颗。",
         ""),
    7:  ("北天第七星座", "H52–H57", "原名“跪者”",
         "武仙座外部形象外星（\\grk{ὁ ἐκτὸς αὐτοῦ ἀμόρφωτος}）",
         "除与牧夫座共用的第 29 星外，星座内共 28 颗星，其中三等星 6 颗、四等星 17 颗、五等星 2 颗、六等星 3 颗。",
         "星座外共 1 颗星，五等星。"),
    8:  ("北天第八星座", "H56–H59", "", "",
         "星座内共 10 颗星，其中一等星 1 颗、三等星 2 颗、四等星 7 颗。",
         ""),
    9:  ("北天第九星座", "H58–H61", "原名“飞鸟”",
         "天鹅座周围形象外星（\\grk{Οἱ περὶ αὐτὸν ἀμόρφωτοι}）",
         "星座内共 17 颗星，其中二等星 1 颗、三等星 5 颗、四等星 9 颗、五等星 2 颗。",
         "星座外共 2 颗星，均为四等星。"),
    10: ("北天第十星座", "H60–H63", "", "",
         "星座内共 13 颗星，其中三等星 4 颗、四等星 6 颗、五等星 1 颗、六等星 2 颗。",
         ""),
    11: ("北天第十一星座", "H62–H67", "",
         "英仙座周围形象外星（\\grk{Οἱ περὶ τὸν Περσέα ἀμόρφωτοι}）",
         "星座内共 26 颗星，其中二等星 2 颗、三等星 5 颗、四等星 16 颗、五等星 2 颗、星云状星团 1 个。",
         "星座外共 3 颗星，其中五等星 2 颗、暗星 1 颗。"),
    12: ("北天第十二星座", "H66–H67", "", "",
         "星座内共 14 颗星，其中一等星 1 颗、二等星 1 颗、三等星 2 颗、四等星 7 颗、五等星 2 颗、六等星 1 颗。",
         ""),
    13: ("北天第十三星座", "H66–H71", "",
         "蛇夫座周围形象外星（\\grk{Οἱ περὶ τὸν Ὀφιοῦχον ἀμόρφωτοι}）",
         "星座内共 24 颗星，其中三等星 5 颗、四等星 13 颗、五等星 6 颗。",
         "星座外共 5 颗星，均为四等星。"),
    14: ("北天第十四星座", "H70–H73", "原名“蛇夫所持的蛇”", "",
         "星座内共 18 颗星，其中三等星 5 颗、四等星 12 颗、五等星 1 颗。",
         ""),
    15: ("北天第十五星座", "H72–H73", "", "",
         "星座内共 5 颗星，其中四等星 1 颗、五等星 3 颗、六等星 1 颗。",
         ""),
    16: ("北天第十六星座", "H72–H75", "",
         "天鹰座周围形象外星，安提诺乌斯星群即位于其上（\\grk{Οἱ περὶ τὸν Ἀετόν, ἐφʼ ὧν ὁ Ἀντίνοος}）",
         "星座内共 9 颗星，其中二等星 1 颗、三等星 4 颗、四等星 1 颗、五等星 3 颗。",
         "星座外共 6 颗星，其中三等星 4 颗、四等星 1 颗、五等星 1 颗。"),
    17: ("北天第十七星座", "H74–H77", "", "",
         "星座内共 10 颗星，其中三等星 5 颗、四等星 2 颗、六等星 3 颗。",
         ""),
    18: ("北天第十八星座", "H76–H77", "原名“马首”", "",
         "星座内共 4 颗星，均为暗星。",
         ""),
    19: ("北天第十九星座", "H76–H81", "原名“天马”", "",
         "星座内共 20 颗星，其中二等星 4 颗、三等星 4 颗、四等星 9 颗、五等星 3 颗。",
         ""),
    20: ("北天第二十星座", "H80–H83", "", "",
         "星座内共 23 颗星，其中三等星 4 颗、四等星 15 颗、五等星 4 颗。",
         ""),
    21: ("北天第二十一星座", "H82–H83", "", "",
         "星座内共 4 颗星，其中三等星 3 颗、四等星 1 颗。",
         ""),
    22: ("黄道第一星座", "H84–H87", "",
         "白羊座周围形象外星（\\grk{Οἱ περὶ τὸν Κριὸν ἀμόρφωτοι}）",
         "星座内共 13 颗星，其中三等星 2 颗、四等星 4 颗、五等星 6 颗、六等星 1 颗。",
         "星座外共 5 颗星，其中三等星 1 颗、四等星 1 颗、五等星 3 颗。"),
    23: ("黄道第二星座", "H86–H91", "",
         "金牛座周围形象外星（\\grk{Οἱ περὶ τὸν Ταῦρον ἀμόρφωτοι}）",
         "除与御夫座共用的第 21 星外，星座内共 32 颗星，其中一等星 1 颗、三等星 6 颗、四等星 11 颗、五等星 13 颗、六等星 1 颗。",
         "星座外共 11 颗星，其中四等星 1 颗、五等星 10 颗。"),
    24: ("黄道第三星座", "H92–H95", "",
         "双子座周围形象外星（\\grk{Οἱ περὶ τοὺς Διδύμους ἀμόρφωτοι}）",
         "星座内共 18 颗星，其中二等星 2 颗、三等星 5 颗、四等星 9 颗、五等星 2 颗。",
         "星座外共 7 颗星，其中四等星 3 颗、五等星 4 颗。"),
    25: ("黄道第四星座", "H94–H97", "",
         "巨蟹座周围形象外星（\\grk{Οἱ περὶ τὸν Καρκίνον ἀμόρφωτοι}）",
         "星座内共 9 颗星，其中四等星 7 颗、五等星 1 颗、星云状星团 1 个。",
         "星座外共 4 颗星，其中四等星 2 颗、五等星 2 颗。"),
    26: ("黄道第五星座", "H96–H101", "",
         "狮子座周围形象外星（\\grk{Οἱ περὶ τὸν Λέοντα ἀμόρφωτοι}）",
         "星座内共 27 颗星，其中一等星 2 颗、二等星 2 颗、三等星 6 颗、四等星 8 颗、五等星 5 颗、六等星 4 颗。",
         "星座外共 5 颗星，其中四等星 1 颗、五等星 4 颗，另加后发星团（\\grk{Πλόκαμος}，表列外\\,6–外\\,8 三处暗星）。"),
    27: ("黄道第六星座", "H102–H105", "",
         "室女座周围形象外星（\\grk{Οἱ περὶ τὴν Παρθένον ἀμόρφωτοι}）",
         "星座内共 26 颗星，其中一等星 1 颗、三等星 6 颗、四等星 7 颗、五等星 10 颗、六等星 2 颗。",
         "星座外共 6 颗星，其中五等星 4 颗、六等星 2 颗。"),
}

# Ptolemy's exact declared magnitude distributions per (const_no, informata) for strict checksum
# Keys: "1".."6", "暗星", "星云状"
EXPECTED_SUBTOTALS = {
    (1, 0): {"2": 2, "3": 1, "4": 4},
    (1, 1): {"4": 1},
    (2, 0): {"2": 6, "3": 8, "4": 8, "5": 5},
    (2, 1): {"3": 1, "4": 2, "5": 1, "暗星": 4},
    (3, 0): {"3": 8, "4": 16, "5": 5, "6": 2},
    (4, 0): {"3": 1, "4": 7, "5": 3},
    (4, 1): {"4": 1, "5": 1},
    (5, 0): {"3": 4, "4": 9, "5": 9},
    (5, 1): {"1": 1},
    (6, 0): {"2": 1, "4": 5, "5": 1, "6": 1},
    (7, 0): {"3": 6, "4": 17, "5": 2, "6": 3},
    (7, 1): {"5": 1},
    (8, 0): {"1": 1, "3": 2, "4": 7},
    (9, 0): {"2": 1, "3": 5, "4": 9, "5": 2},
    (9, 1): {"4": 2},
    (10, 0): {"3": 4, "4": 6, "5": 1, "6": 2},
    (11, 0): {"2": 2, "3": 5, "4": 16, "5": 2, "星云状": 1},
    (11, 1): {"5": 2, "暗星": 1},
    (12, 0): {"1": 1, "2": 1, "3": 2, "4": 7, "5": 2, "6": 1},
    (13, 0): {"3": 5, "4": 13, "5": 6},
    (13, 1): {"4": 5},
    (14, 0): {"3": 5, "4": 12, "5": 1},
    (15, 0): {"4": 1, "5": 3, "6": 1},
    (16, 0): {"2": 1, "3": 4, "4": 1, "5": 3},
    (16, 1): {"3": 4, "4": 1, "5": 1},
    (17, 0): {"3": 5, "4": 2, "6": 3},
    (18, 0): {"暗星": 4},
    (19, 0): {"2": 4, "3": 4, "4": 9, "5": 3},
    (20, 0): {"3": 4, "4": 15, "5": 4},
    (21, 0): {"3": 3, "4": 1},
    (22, 0): {"3": 2, "4": 4, "5": 6, "6": 1},
    (22, 1): {"3": 1, "4": 1, "5": 3},
    (23, 0): {"1": 1, "3": 6, "4": 11, "5": 13, "6": 1},
    (23, 1): {"4": 1, "5": 10},
    (24, 0): {"2": 2, "3": 5, "4": 9, "5": 2},
    (24, 1): {"4": 3, "5": 4},
    (25, 0): {"4": 7, "5": 1, "星云状": 1},
    (25, 1): {"4": 2, "5": 2},
    (26, 0): {"1": 2, "2": 2, "3": 6, "4": 8, "5": 5, "6": 4},
    (26, 1): {"4": 1, "5": 4, "暗星": 3},
    (27, 0): {"1": 1, "3": 6, "4": 7, "5": 10, "6": 2},
    (27, 1): {"5": 4, "6": 2},
}

# Shared duplicate catalog entries excluded from Ptolemy's subtotal sums:
# P=147 (Her 29 = Boo 9) and P=400 (Tau 21 = Aur 11)
SHARED_DUPLICATES = {147, 400}


def mag_bucket(row):
    if row["mag"]:
        return row["mag"]
    return row["mag_qual"]


def check_latex_safe(text, field, cat_no):
    """Ensure no bare unescaped LaTeX special characters break compilation."""
    # Allow already-escaped \%, \&, \#, \_, and math-mode ^/_ inside $...$
    stripped = re.sub(r"\$[^$]*\$", "", text)
    stripped = re.sub(r"\\[a-zA-Z]+\{[^}]*\}", "", stripped)
    for ch in ("&", "%", "#", "_"):
        if re.search(r"(?<!\\)" + re.escape(ch), stripped):
            raise AssertionError(
                f"Unescaped LaTeX char '{ch}' in {field} of cat_no={cat_no}: {text!r}"
            )


def load_and_audit():
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # 1. Total row & hemisphere audits
    assert len(rows) == 528, f"Expected 528 catalog rows in Book VII.5 (H38-H105), got {len(rows)}"
    north = [r for r in rows if int(r["const_no"]) <= 21]
    zod6 = [r for r in rows if 22 <= int(r["const_no"]) <= 27]
    assert len(north) == 361, f"Expected 361 northern rows (360 unique + Her 29), got {len(north)}"
    assert len(zod6) == 167, f"Expected 167 first-6-zodiacal rows (166 unique + Tau 21), got {len(zod6)}"

    north_unique = [r for r in north if int(r["cat_no"]) not in SHARED_DUPLICATES]
    zod6_unique = [r for r in zod6 if int(r["cat_no"]) not in SHARED_DUPLICATES]
    assert len(north_unique) == 360, f"Expected 360 unique northern stars, got {len(north_unique)}"
    assert len(zod6_unique) == 166, f"Expected 166 unique northern-zodiacal stars, got {len(zod6_unique)}"

    north_in = sum(1 for r in north_unique if r["informata"] == "0")
    north_inf = sum(1 for r in north_unique if r["informata"] == "1")
    zod_in = sum(1 for r in zod6_unique if r["informata"] == "0")
    zod_inf = sum(1 for r in zod6_unique if r["informata"] == "1")
    assert (north_in, north_inf) == (331, 29), f"Unexpected northern split: {(north_in, north_inf)}"
    assert (zod_in, zod_inf) == (125, 41), f"Unexpected zodiacal split: {(zod_in, zod_inf)}"

    # 2. Row-by-row coordinate, description, and LaTeX-safety audits
    by_ci = {}
    for idx, r in enumerate(rows, 1):
        p = int(r["cat_no"])
        assert p == idx, f"Non-sequential cat_no at row {idx}: {p}"
        cno = int(r["const_no"])
        assert 1 <= cno <= 27, f"Invalid const_no {cno}"
        inf = int(r["informata"])
        assert inf in (0, 1)

        assert r["greek_desc"].strip(), f"Empty greek_desc at cat_no={p}"
        assert r["zh_desc"].strip(), f"Empty zh_desc at cat_no={p}"
        assert r["sign_zh"] in VALID_SIGNS, f"Invalid sign {r['sign_zh']} at cat_no={p}"

        ld = int(r["lon_deg"])
        lm = int(r["lon_min"])
        assert 0 <= ld <= 29, f"Invalid lon_deg={ld} at cat_no={p}"
        assert lm in VALID_MINS, f"Invalid lon_min={lm} at cat_no={p}"

        bd = int(r["lat_deg"])
        bm = int(r["lat_min"])
        assert 0 <= bd <= 89, f"Invalid lat_deg={bd} at cat_no={p}"
        if p == 487:
            # Explicit Heiberg H101 textual crux: νο γ ε' (-3°12'; ms D has -3°10')
            assert bm == 12, f"Expected Heiberg H101 crux lat_min=12 at P=487, got {bm}"
        else:
            assert bm in VALID_MINS, f"Invalid lat_min={bm} at cat_no={p}"

        ns = r["lat_ns"]
        if bd == 0 and bm == 0:
            assert ns == "—", f"Expected '—' for 0°00' lat at cat_no={p}, got {ns!r}"
        else:
            assert ns in ("北", "南"), f"Invalid lat_ns={ns!r} at cat_no={p}"

        assert r["mag"] in VALID_MAGS, f"Invalid mag={r['mag']!r} at cat_no={p}"
        assert r["mag_qual"] in VALID_QUALS, f"Invalid mag_qual={r['mag_qual']!r} at cat_no={p}"
        if r["mag"] == "":
            assert r["mag_qual"] in ("暗星", "星云状"), f"Empty mag without faint/neb at P={p}"

        check_latex_safe(r["zh_desc"], "zh_desc", p)
        check_latex_safe(r["bayer"], "bayer", p)
        check_latex_safe(r["variant_note"], "variant_note", p)

        by_ci.setdefault((cno, inf), []).append(r)

    # 3. Constellation magnitude subtotal checksums (all 43 blocks!)
    for (cno, inf), expected in EXPECTED_SUBTOTALS.items():
        grp = [r for r in by_ci[(cno, inf)] if int(r["cat_no"]) not in SHARED_DUPLICATES]
        actual = dict(Counter(mag_bucket(r) for r in grp))
        assert actual == expected, (
            f"Subtotal mismatch at C={cno} inf={inf}: actual={actual} vs expected={expected}"
        )

    # 4. Northern Hemisphere Grand Total checksum (Heiberg H82: 360 stars)
    north_mags = dict(Counter(mag_bucket(r) for r in north_unique))
    expected_north = {"1": 3, "2": 18, "3": 81, "4": 177, "5": 58, "6": 13, "暗星": 9, "星云状": 1}
    assert north_mags == expected_north, f"Northern total mismatch: {north_mags} vs {expected_north}"

    print(
        f"[AUDIT PASS] 528 listed rows (526 unique stars) across 27 constellations:\n"
        f"  - Northern (C=1..21): 361 rows = 360 unique (331 in-figure + 29 informata) + 1 shared (Her 29 = Boo 9)\n"
        f"  - Zodiacal (C=22..27): 167 rows = 166 unique (125 in-figure + 41 informata) + 1 shared (Tau 21 = Aur 11)\n"
        f"  - All 43 Ptolemy subtotals + H82 Northern Hemisphere total (360) checksummed 100%!"
    )
    return rows


def fmt_mag(row):
    m = row["mag"]
    q = row["mag_qual"]
    if not m:
        return q
    if q:
        return f"{m}\\,{q}"
    return m


def fmt_id(row):
    b = row["bayer"].strip()
    h = row["hip"].strip()
    if b and h:
        return f"{b} (HIP\\,{h})"
    if b:
        return b
    if h:
        return f"HIP\\,{h}"
    return "—"


def fmt_lat(row):
    ns = row["lat_ns"]
    d = int(row["lat_deg"])
    m = int(row["lat_min"])
    if ns == "—":
        return f"${d}^\\circ {m:02d}'$"
    return f"{ns}\\,${d}^\\circ {m:02d}'$"


def generate_latex(rows):
    by_const = {}
    for r in rows:
        by_const.setdefault(int(r["const_no"]), []).append(r)

    out = []
    out.append("% AUTO-GENERATED by book/scripts/gen_book07_stars.py from book/data/star_catalog/book07_ch05_catalog.csv")
    out.append("% DO NOT EDIT MANUALLY — edit the CSV and re-run gen_book07_stars.py")
    out.append("")
    out.append("\\subsection{北天星座（第 1–21 星座）}")
    out.append("\\almagestmark{VII.5.Northern}{H38–H83}")
    out.append("")

    for cno in range(1, 28):
        if cno == 22:
            # Insert Ptolemy's Northern Hemisphere Grand Total (Heiberg H82–H83)
            out.append("\\begin{ptolobs}{北天星座恒星总数汇总（\\grk{Ἐπὶ τὸ αὐτὸ βορείου μέρους}）}")
            out.append("\\hpage{H82–H83}")
            out.append(
                "北天部分（第 1–21 星座）共计 \\textbf{360 颗星}（不计武仙座第 29 星与牧夫座第 9 星之重复列载；其中星座形象内 331 颗，形象外 29 颗），"
                "按星等分列如下：一等星 \\textbf{3} 颗、二等星 \\textbf{18} 颗、三等星 \\textbf{81} 颗、四等星 \\textbf{177} 颗、"
                "五等星 \\textbf{58} 颗、六等星 \\textbf{13} 颗、暗星 \\textbf{9} 颗、星云状星团 \\textbf{1} 个。"
            )
            out.append("\\end{ptolobs}")
            out.append("")
            out.append("\\subsection{黄道带前半星座（第 22–27 星座）}")
            out.append("\\almagestmark{VII.5.ZodiacI}{H82–H105}")
            out.append("")

        crows = by_const[cno]
        first = crows[0]
        iau = first["const_iau"]
        czh = first["const_zh"]
        cgrk = first["const_grk"]
        ord_label, hrange, nickname, inf_header, in_sub, inf_sub = CONST_INFO[cno]
        nick_str = f"（{nickname}）" if nickname else ""

        in_rows = [r for r in crows if r["informata"] == "0"]
        inf_rows = [r for r in crows if r["informata"] == "1"]

        # Collect per-constellation table-end notes
        notes = []
        note_labels = "abcdefghijklmnopqrstuvwxyz"

        out.append("{\\footnotesize")
        out.append("\\renewcommand{\\arraystretch}{1.14}")
        out.append("\\setlength{\\tabcolsep}{3.5pt}")
        out.append("\\begin{longtable}{@{}c>{\\raggedright\\arraybackslash}p{5.4cm}crrcc@{}}")
        hpage_in_cap = "" if cno in (1, 22) else f"\\hpage{{{hrange}}}"
        out.append(
            f"\\caption{{{ord_label}：{czh}{nick_str}（\\grk{{{cgrk}}}，海伯格本 \\textsf{{{hrange}}}）}}"
            f"\\label{{tab:b07_c{cno:02d}_{iau.lower()}}} \\\\"
        )
        out.append("\\toprule")
        out.append(f"\\textbf{{星号}}{hpage_in_cap} & \\textbf{{星座形象位置描述}} & \\textbf{{黄道宫}} & \\textbf{{黄经}} & \\textbf{{黄纬}} & \\textbf{{星等}} & \\textbf{{现代证认}} \\\\")
        out.append("\\midrule")
        out.append("\\endfirsthead")
        out.append("\\toprule")
        out.append("\\textbf{星号} & \\textbf{星座形象位置描述} & \\textbf{黄道宫} & \\textbf{黄经} & \\textbf{黄纬} & \\textbf{星等} & \\textbf{现代证认} \\\\")
        out.append("\\midrule")
        out.append("\\endhead")
        out.append("\\bottomrule")
        out.append("\\endlastfoot")

        def emit_row(r, seq_str):
            p = int(r["cat_no"])
            desc = r["zh_desc"]
            vnote = r["variant_note"].strip()
            if vnote:
                idx = len(notes)
                lbl = note_labels[idx] if idx < len(note_labels) else str(idx + 1)
                notes.append((lbl, seq_str, vnote))
                desc = f"{desc}\\textsuperscript{{{lbl}}}"

            ld = int(r["lon_deg"])
            lm = int(r["lon_min"])
            sign = r["sign_zh"]
            lon_s = f"${ld}^\\circ {lm:02d}'$"
            lat_s = fmt_lat(r)
            mag_s = fmt_mag(r)
            id_s = fmt_id(r)

            if p == 147:
                # Heiberg H57 leaves Her 29 coordinate columns blank (shared with Boo 9)
                sign = f"（{sign}）"
                lon_s = f"（{lon_s}）"
                lat_s = f"（{lat_s}）"
                mag_s = f"（{mag_s}）"

            out.append(f"{seq_str} & {desc} & {sign} & {lon_s} & {lat_s} & {mag_s} & {id_s} \\\\")

        for i, r in enumerate(in_rows, 1):
            emit_row(r, str(i))

        out.append("\\midrule")
        out.append(f"\\multicolumn{{7}}{{@{{}}p{{15.2cm}}@{{}}}}{{\\kaishu {in_sub}}} \\\\")

        if inf_rows:
            out.append("\\midrule")
            out.append(f"\\multicolumn{{7}}{{@{{}}p{{15.2cm}}@{{}}}}{{\\textbf{{{inf_header}}}}} \\\\")
            for j, r in enumerate(inf_rows, 1):
                emit_row(r, f"外\\,{j}")
            out.append("\\midrule")
            out.append(f"\\multicolumn{{7}}{{@{{}}p{{15.2cm}}@{{}}}}{{\\kaishu {inf_sub}}} \\\\")

        out.append("\\end{longtable}")
        if notes:
            out.append("\\vspace{-0.6\\baselineskip}")
            out.append("{\\scriptsize\\kaishu\\noindent\\textbf{【校勘注记】}")
            parts = [f"\\textsuperscript{{{lbl}}}（第\\,{seq}\\,星）{txt}" for lbl, seq, txt in notes]
            out.append(" \\quad ".join(parts) + "\\par}")
            out.append("\\vspace{0.4\\baselineskip}")
        out.append("}")
        out.append("")

    with open(OUT_TEX, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print(f"[GEN OK] Wrote {len(out)} lines to {OUT_TEX}")


if __name__ == "__main__":
    rows = load_and_audit()
    generate_latex(rows)
