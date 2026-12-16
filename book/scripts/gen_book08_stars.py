# -*- coding: utf-8 -*-
r"""
gen_book08_stars.py — 审计并生成《天文学大成》卷八第一章全星表（全部 21 星座，500 条星目，海伯格本 Vol. I.2 H106–H170）。
用法：python d:\NT\Math\Ptolemy\book\scripts\gen_book08_stars.py
"""
import csv
import os
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "data", "star_catalog", "book08_ch01_catalog.csv")
OUT_PATH = os.path.join(ROOT, "public_chapters", "book08", "generated_b08_ch01_catalog.tex")

# 海伯格本 Vol. I.2 (1903) 各星座精确希腊文标题、中文展示名与托勒密原典星等小计校验表
# 格式: const_no -> (zh_heading, grk_heading, in_subtotal_dict, inf_subtotal_dict_or_None, inf_special_note)
CONST_SPECS = {
    28: ("第二十八星座（黄道第七宫）：天秤座（原典作“天蝎双螯”）",
         "Χηλῶν ἀστερισμός",
         {"total": 8, "2": 2, "4": 4, "5": 2},
         {"total": 9, "3": 1, "4": 5, "5": 2, "6": 1},
         None),
    29: ("第二十九星座（黄道第八宫）：天蝎座",
         "Σκορπίου ἀστερισμός",
         {"total": 21, "2": 1, "3": 13, "4": 5, "5": 2},
         {"total": 3, "5": 2, "星云状": 1},
         None),
    30: ("第三十星座（黄道第九宫）：人马座",
         "Τοξότου ἀστερισμός",
         {"total": 31, "2": 2, "3": 9, "4": 9, "5": 8, "6": 2, "星云状": 1},
         None, None),
    31: ("第三十一星座（黄道第十宫）：摩羯座",
         "Αἰγόκερω ἀστερισμός",
         {"total": 28, "3": 4, "4": 9, "5": 9, "6": 6},
         None, None),
    32: ("第三十二星座（黄道第十一宫）：宝瓶座",
         "Ὑδροχόου ἀστερισμός",
         {"total": 42, "1": 1, "3": 9, "4": 18, "5": 13, "6": 1},
         {"total": 3, "4": 3},
         "星座周围形象外共 3 颗星，均为较亮的四等星（\\grk{μεγέθους δʹ μ}）。"),
    33: ("第三十三星座（黄道第十二宫）：双鱼座",
         "Ἰχθύων ἀστερισμός",
         {"total": 34, "3": 2, "4": 22, "5": 3, "6": 7},
         {"total": 4, "4": 4},
         "星座周围形象外共 4 颗星，均为四等星。"),
    34: ("第三十四星座（南天第一星座）：鲸鱼座",
         "Κήτους ἀστερισμός",
         {"total": 22, "3": 10, "4": 8, "5": 4},
         None, None),
    35: ("第三十五星座（南天第二星座）：猎户座",
         "Ὠρίωνος ἀστερισμός",
         {"total": 38, "1": 2, "2": 4, "3": 8, "4": 15, "5": 3, "6": 5, "星云状": 1},
         None, None),
    36: ("第三十六星座（南天第三星座）：波江座（原典作“大河”）",
         "Ποταμοῦ ἀστερισμός",
         {"total": 34, "1": 1, "3": 5, "4": 26, "5": 2},
         None, None),
    37: ("第三十七星座（南天第四星座）：天兔座",
         "Λαγωοῦ ἀστερισμός",
         {"total": 12, "3": 2, "4": 6, "5": 4},
         None, None),
    38: ("第三十八星座（南天第五星座）：大犬座",
         "Κυνὸς ἀστερισμός",
         {"total": 18, "1": 1, "3": 5, "4": 5, "5": 7},
         {"total": 11, "2": 2, "4": 9},
         None),
    39: ("第三十九星座（南天第六星座）：小犬座",
         "Πρόκυνος ἀστερισμός",
         {"total": 2, "1": 1, "4": 1},
         None, None),
    40: ("第四十星座（南天第七星座）：南船座（原典作“阿尔戈船”）",
         "Ἀργοῦς ἀστερισμός",
         {"total": 45, "1": 1, "2": 6, "3": 11, "4": 19, "5": 7, "6": 1},
         None, None),
    41: ("第四十一星座（南天第八星座）：长蛇座",
         "Ὕδρου ἀστερισμός",
         {"total": 25, "2": 1, "3": 3, "4": 19, "5": 1, "6": 1},
         {"total": 2, "3": 2},
         "星座周围形象外共 2 颗星，均为三等星。"),
    42: ("第四十二星座（南天第九星座）：巨爵座",
         "Κρατῆρος ἀστερισμός",
         {"total": 7, "4": 7},
         None,
         None),
    43: ("第四十三星座（南天第十星座）：乌鸦座",
         "Κόρακος ἀστερισμός",
         {"total": 7, "3": 5, "4": 1, "5": 1},
         None, None),
    44: ("第四十四星座（南天第十一星座）：半人马座",
         "Κενταύρου ἀστερισμός",
         {"total": 37, "1": 1, "2": 5, "3": 7, "4": 16, "5": 8},
         None, None),
    45: ("第四十五星座（南天第十二星座）：豺狼座（原典作“野兽”）",
         "Θηρίου ἀστερισμός",
         {"total": 19, "3": 2, "4": 11, "5": 6},
         None, None),
    46: ("第四十六星座（南天第十三星座）：天坛座（原典作“香炉”）",
         "Θυμιατηρίου ἀστερισμός",
         {"total": 7, "4": 5, "5": 2},
         None, None),
    47: ("第四十七星座（南天第十四星座）：南冕座",
         "Στεφάνου νοτίου ἀστερισμός",
         {"total": 13, "4": 5, "5": 6, "6": 2},
         None, None),
    48: ("第四十八星座（南天第十五星座）：南鱼座",
         "Ἰχθύος νοτίου ἀστερισμός",
         {"total": 11, "4": 9, "5": 2},
         {"total": 6, "3": 3, "4": 2, "5": 1},
         None),
}

INF_GRK_HEADER = {
    28: "Οἱ περὶ τὰς χηλὰς ἀμόρφωτοι",
    29: "Οἱ περὶ τὸν Σκορπίον ἀμόρφωτοι",
    32: "Οἱ περὶ τὸν Ὑδροχόον ἀμόρφωτοι",
    33: "Οἱ περὶ τοὺς Ἰχθύας ἀμόρφωτοι",
    38: "Οἱ περὶ τὸν Κύνα ἀμόρφωτοι",
    41: "Οἱ περὶ τὸν Ὕδρον ἀμόρφωτοι",
    48: "Οἱ περὶ τὸν νότιον Ἰχθὺν ἀμόρφωτοι",
}

MAG_ORDER = [
    ("1", "一等星"),
    ("2", "二等星"),
    ("3", "三等星"),
    ("4", "四等星"),
    ("5", "五等星"),
    ("6", "六等星"),
    ("暗星", "暗星"),
    ("星云状", "星云状星"),
]

VALID_SIGNS = {
    "白羊座", "金牛座", "双子座", "巨蟹座", "狮子座", "室女座",
    "天秤座", "天蝎座", "人马座", "摩羯座", "宝瓶座", "双鱼座",
}
VALID_MINS = {0, 10, 15, 20, 30, 40, 45, 50}
VALID_MAGS = {"1", "2", "3", "4", "5", "6", "星云状", "暗星"}
VALID_QUALS = {"", "亮", "暗"}


def fmt_subtotal_zh(spec_dict, is_informata=False, const_no=None):
    tot = spec_dict["total"]
    parts = []
    for k, label in MAG_ORDER:
        if k in spec_dict:
            parts.append(f"{label} {spec_dict[k]} 颗")
    prefix = "星座周围形象外共" if is_informata else "星座内共"
    if not is_informata and const_no == 42:
        return "星座内共 7 颗星，均为四等星。"
    if not is_informata and const_no == 48:
        return (
            f"{prefix} {tot} 颗星（不含与宝瓶座第 42 星共用的第 1 星北落师门），其中"
            + "、".join(parts) + "。"
        )
    return f"{prefix} {tot} 颗星，其中" + "、".join(parts) + "。"


def check_balanced(text, ctx):
    if text.count("$") % 2 != 0:
        raise ValueError(f"Unbalanced $ in {ctx}: {text}")
    depth = 0
    for ch in text:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                raise ValueError(f"Unbalanced braces in {ctx}: {text}")
    if depth != 0:
        raise ValueError(f"Unbalanced braces in {ctx}: {text}")
    for bad in ("#", "%", "_"):
        if bad in text:
            raise ValueError(f"Unescaped {bad!r} in {ctx}: {text}")


def format_mag(mag, qual):
    if mag in ("星云状", "暗星"):
        return mag
    if qual == "亮":
        return f"{mag}\\,亮"
    if qual == "暗":
        return f"{mag}\\,暗"
    return mag


def format_modern_id(bayer, hip):
    bayer = bayer.strip()
    hip = hip.strip()
    if bayer and bayer != "—" and hip:
        return f"{bayer} (HIP\\,{hip})"
    if bayer and bayer != "—":
        return bayer
    if hip:
        return f"HIP\\,{hip}"
    return "—"


def extract_page_span(page_list):
    nums = []
    for p in page_list:
        for tok in p.replace("–", "-").split("-"):
            tok = tok.strip()
            if tok.startswith("H"):
                nums.append(int(tok[1:]))
    lo, hi = min(nums), max(nums)
    return f"H{lo}–H{hi}" if lo != hi else f"H{lo}"


def audit_and_generate():
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    print(f"=== Auditing Book VIII.1 Star Catalog ({len(rows)} rows, Heiberg H106–H170) ===")
    assert len(rows) == 500, f"Expected 500 rows (P=529..1028), got {len(rows)}"

    # Basic row-level audit
    seen_cat = set()
    by_const = OrderedDict()
    for idx, r in enumerate(rows):
        cat_no = int(r["cat_no"])
        assert cat_no == 529 + idx, f"Expected cat_no={529+idx}, got {cat_no}"
        assert cat_no not in seen_cat
        seen_cat.add(cat_no)

        cno = int(r["const_no"])
        assert 28 <= cno <= 48, f"Invalid const_no {cno}"
        inf = int(r["informata"])
        assert inf in (0, 1)

        assert r["greek_desc"].strip(), f"Empty greek_desc at {cat_no}"
        assert r["zh_desc"].strip(), f"Empty zh_desc at {cat_no}"
        assert r["heiberg_page"].strip(), f"Empty heiberg_page at {cat_no}"
        assert r["sign_zh"] in VALID_SIGNS, f"Invalid sign at {cat_no}: {r['sign_zh']}"

        ld, lm = int(r["lon_deg"]), int(r["lon_min"])
        assert 0 <= ld <= 29 and lm in VALID_MINS, f"Invalid lon at {cat_no}: {ld}°{lm}'"
        ns = r["lat_ns"]
        bd, bm = int(r["lat_deg"]), int(r["lat_min"])
        assert ns in ("北", "南") and 0 <= bd <= 89 and bm in VALID_MINS, f"Invalid lat at {cat_no}: {ns} {bd}°{bm}'"
        assert r["mag"] in VALID_MAGS, f"Invalid mag at {cat_no}: {r['mag']}"
        assert r["mag_qual"] in VALID_QUALS, f"Invalid mag_qual at {cat_no}: {r['mag_qual']}"

        check_balanced(r["zh_desc"], f"zh_desc #{cat_no}")
        check_balanced(r["bayer"], f"bayer #{cat_no}")
        if r["variant_note"].strip():
            check_balanced(r["variant_note"], f"variant_note #{cat_no}")

        by_const.setdefault(cno, []).append(r)

    assert len(by_const) == 21, f"Expected 21 constellations, got {len(by_const)}"

    # Audit zodiacal vs southern counts & EVERY constellation subtotal against Heiberg (1903)
    zod_rows = [r for r in rows if int(r["const_no"]) <= 33]
    sth_rows = [r for r in rows if int(r["const_no"]) >= 34]
    assert len(zod_rows) == 183, f"Expected 183 southern zodiacal rows, got {len(zod_rows)}"
    assert len(sth_rows) == 317, f"Expected 317 southern rows (316 counted + 1 dup Fomalhaut), got {len(sth_rows)}"

    for cno, crows in by_const.items():
        _, _, in_spec, inf_spec, _ = CONST_SPECS[cno]
        in_rows = [r for r in crows if int(r["informata"]) == 0]
        inf_rows = [r for r in crows if int(r["informata"]) == 1]

        # Exclude duplicate Fomalhaut (cat_no=1011) from PsA counted subtotal
        in_counted = [r for r in in_rows if int(r["cat_no"]) != 1011]
        assert len(in_counted) == in_spec["total"], f"C={cno} in count {len(in_counted)} != {in_spec['total']}"
        in_hist = Counter(r["mag"] for r in in_counted)
        for k, v in in_spec.items():
            if k != "total":
                assert in_hist[k] == v, f"C={cno} in mag {k}: {in_hist[k]} != {v}"
        assert sum(v for k, v in in_spec.items() if k != "total") == in_spec["total"]

        if inf_spec is None:
            assert len(inf_rows) == 0, f"C={cno} unexpected informata {len(inf_rows)}"
        else:
            assert len(inf_rows) == inf_spec["total"], f"C={cno} inf count {len(inf_rows)} != {inf_spec['total']}"
            inf_hist = Counter(r["mag"] for r in inf_rows)
            for k, v in inf_spec.items():
                if k != "total":
                    assert inf_hist[k] == v, f"C={cno} inf mag {k}: {inf_hist[k]} != {v}"
            assert sum(v for k, v in inf_spec.items() if k != "total") == inf_spec["total"]

    # Audit Southern Hemisphere subtotal (H168–H169): 316 = 7+18+63+164+54+9+1
    sth_counted = [r for r in sth_rows if int(r["cat_no"]) != 1011]
    assert len(sth_counted) == 316
    sth_hist = Counter(r["mag"] for r in sth_counted)
    expected_sth = {"1": 7, "2": 18, "3": 63, "4": 164, "5": 54, "6": 9, "星云状": 1}
    for k, v in expected_sth.items():
        assert sth_hist[k] == v, f"Southern total mag {k}: {sth_hist[k]} != {v}"

    # Verify Ptolemy's Zodiacal & Grand Total internal arithmetic
    assert 5 + 9 + 64 + 133 + 105 + 27 + 3 == 346
    assert 15 + 45 + 208 + 474 + 217 + 49 + 9 + 5 == 1022

    n_notes = sum(1 for r in rows if r["variant_note"].strip())
    print(f"Audit PASSED: 21 constellations, 500 catalog rows (183 southern zodiacal + 317 southern [316 counted + 1 dup]).")
    print(f"All 28 constellation/informata magnitude subtotals & Southern Hemisphere total (316) match Heiberg (1903) 100%!")
    print(f"Scholarly variant/identification notes attached: {n_notes} rows.")

    # Generate LaTeX output
    lines = [
        "% AUTO-GENERATED by book/scripts/gen_book08_stars.py from book/data/star_catalog/book08_ch01_catalog.csv",
        "% DO NOT EDIT MANUALLY — edit the CSV and re-run gen_book08_stars.py",
        "",
        r"\subsection*{甲、黄道后半六宫星座（第 28 至第 33 星座）}",
        "",
    ]

    VARIANT_KEYS = ("海伯格", "抄本", "XML", "校勘", "传本", "译本", "Bode", "Peters", "古讹", "校作")

    def fmt_note(vnote):
        if any(k in vnote for k in VARIANT_KEYS):
            return f"\\variantnote{{{vnote}}}"
        return f"\\transnote{{{vnote}}}"

    for cno, crows in by_const.items():
        if cno == 34:
            # Insert Ptolemy's exact Zodiacal Band Subtotal (H128) before Southern constellations
            lines += [
                r"\begin{quote}\small\kaishu",
                r"\textbf{【黄道十二星座总计（\grk{ἐπὶ τὸ αὐτὸ ζῳδιακοῦ}，海伯格本 \textsf{H128}）】}\hpage{H128}",
                r"黄道带总计 \textbf{346} 颗星（\grk{τμϚ}），其中一等星 5 颗、二等星 9 颗、三等星 64 颗、四等星 133 颗、五等星 105 颗、六等星 27 颗、星云状星 3 颗，另加后发星群（\grk{καὶ ὁ Πλόκαμος}，3 颗，不计入总数）。\transnote{黄道带前六宫（卷七第五章，白羊座至室女座）共列 167 条星目（扣去与御夫座共星的金牛座第 21 星五车五 $\beta$~Tau 及不计入总数的后发星群 3 星，实计 163 颗）；黄道带后六宫（本卷天秤座至双鱼座）实计 183 颗；$163 + 183 = 346$，与托勒密总计丝毫不差。}",
                r"\end{quote}",
                "",
                r"\subsection*{乙、南天十五星座（第 34 至第 48 星座）}",
                "",
            ]

        zh_head, grk_head, in_spec, inf_spec, inf_custom = CONST_SPECS[cno]
        iau = crows[0]["const_iau"]
        span = extract_page_span([r["heiberg_page"] for r in crows])
        in_rows = [r for r in crows if int(r["informata"]) == 0]
        inf_rows = [r for r in crows if int(r["informata"]) == 1]

        lines += [
            f"\\subsubsection*{{{zh_head}（\\grk{{{grk_head}}}）\\hpage{{{span}}}}}",
            r"\begingroup",
            r"\footnotesize",
            r"\setlength{\tabcolsep}{3.0pt}",
            r"\renewcommand{\arraystretch}{1.14}",
            r"\begin{longtable}{@{}c>{\raggedright\arraybackslash}p{4.9cm}crrcl@{}}",
            f"\\caption{{{zh_head}（\\grk{{{grk_head}}}，海伯格本 \\textsf{{{span}}}）}}\\label{{tab:b08_ch01_{iau.lower()}}} \\\\",
            r"\toprule",
            r"\textbf{星号} & \textbf{星座形象位置描述} & \textbf{黄道宫} & \textbf{黄经} & \textbf{黄纬} & \textbf{星等} & \textbf{现代证认} \\",
            r"\midrule",
            r"\endfirsthead",
            r"\toprule",
            r"\textbf{星号} & \textbf{星座形象位置描述} & \textbf{黄道宫} & \textbf{黄经} & \textbf{黄纬} & \textbf{星等} & \textbf{现代证认} \\",
            r"\midrule",
            r"\endhead",
            r"\bottomrule",
            r"\endlastfoot",
        ]

        # In-constellation rows
        for r in in_rows:
            seq = r["const_seq"]
            desc = r["zh_desc"]
            vnote = r["variant_note"].strip()
            if vnote:
                desc += fmt_note(vnote)
            sign = r["sign_zh"]
            lon = f"${int(r['lon_deg'])}^\\circ {int(r['lon_min']):02d}'$"
            lat = f"{r['lat_ns']} ${int(r['lat_deg'])}^\\circ {int(r['lat_min']):02d}'$"
            mag = format_mag(r["mag"], r["mag_qual"])
            mod = format_modern_id(r["bayer"], r["hip"])
            lines.append(f"{seq} & {desc} & {sign} & {lon} & {lat} & {mag} & {mod} \\\\")

        # In-constellation subtotal
        lines += [
            r"\midrule",
            f"\\multicolumn{{7}}{{@{{}}p{{0.97\\linewidth}}@{{}}}}{{\\kaishu {fmt_subtotal_zh(in_spec, is_informata=False, const_no=cno)}}} \\\\",
        ]

        # Informata rows if any
        if inf_rows:
            inf_hdr_grk = INF_GRK_HEADER[cno]
            lines += [
                r"\midrule",
                f"\\multicolumn{{7}}{{@{{}}p{{0.97\\linewidth}}@{{}}}}{{\\textbf{{星座周围形象外星（\\grk{{{inf_hdr_grk}}}）}}}} \\\\",
            ]
            for j, r in enumerate(inf_rows, 1):
                desc = r["zh_desc"]
                vnote = r["variant_note"].strip()
                if vnote:
                    desc += f"\\variantnote{{{vnote}}}"
                sign = r["sign_zh"]
                lon = f"${int(r['lon_deg'])}^\\circ {int(r['lon_min']):02d}'$"
                lat = f"{r['lat_ns']} ${int(r['lat_deg'])}^\\circ {int(r['lat_min']):02d}'$"
                mag = format_mag(r["mag"], r["mag_qual"])
                mod = format_modern_id(r["bayer"], r["hip"])
                lines.append(f"外\\,{j} & {desc} & {sign} & {lon} & {lat} & {mag} & {mod} \\\\")
            inf_sub_txt = inf_custom if inf_custom else fmt_subtotal_zh(inf_spec, is_informata=True, const_no=cno)
            lines += [
                r"\midrule",
                f"\\multicolumn{{7}}{{@{{}}p{{0.97\\linewidth}}@{{}}}}{{\\kaishu {inf_sub_txt}}} \\\\",
            ]

        lines += [
            r"\end{longtable}",
            r"\endgroup",
            "",
        ]

    # Southern Hemisphere Subtotal & Entire Star Catalog Grand Total Summary (H168–H169)
    lines += [
        r"\subsection*{丙、南天星数小计与全天恒星表总计\hpage{H168–H169}}",
        r"\begin{quote}\small",
        r"\textbf{南天部分总计（\grk{ἐπὶ τὸ αὐτὸ νοτίου μέρους}）：}",
        r"南天十五星座总计 \textbf{316} 颗星（\grk{τις}），其中一等星 7 颗、二等星 18 颗、三等星 63 颗、四等星 164 颗、五等星 54 颗、六等星 9 颗、星云状星 1 颗。",
        r"\par\medskip",
        r"\textbf{全天星表总计（\grk{ἐπὶ τὸ αὐτὸ πάντες ἀστέρες}）：}",
        r"全天四十八星座总计 \textbf{1,022} 颗星（\grk{͵ακβ}），其中一等星 15 颗、二等星 45 颗、三等星 208 颗、四等星 474 颗、五等星 217 颗、六等星 49 颗、暗星（\grk{ἀμαυροί}）9 颗、星云状星（\grk{νεφελοειδεῖς}）5 颗，另加后发星群（\grk{καὶ ὁ Πλόκαμος}，共 3 颗星，合为 1,025 颗）。\erratanote{按托勒密原典逐行点算，卷七与卷八星表共载 \textbf{1,028 条星目}（北天 21 星座 361 条、黄道 12 星座 350 条、南天 15 星座 317 条；本卷第一章共载第 529 至第 1028 号共 500 条星目）。之所以比托勒密所计“1,022 颗（连同后发星群 3 颗合 1,025 颗）”多出 3 条，是因为星表中存在著名的\textbf{三处共星重复登录}：（1）牧夫座第 9 星（总第 96 号）与武仙座第 29 星（总第 147 号）同为牧夫座 $\nu$（HIP\,76041）；（2）御夫座第 11 星（总第 230 号）与金牛座第 21 星（总第 400 号）同为五车五（$\beta$~Tau = $\gamma$~Aur，HIP\,25428）；（3）宝瓶座第 42 星（总第 670 号）与南鱼座第 1 星（总第 1011 号）同为北落师门（$\alpha$~PsA，HIP\,113368）。托勒密在各区小计（北天 360 + 黄道 346 + 南天 316 = 1,022）中均正确扣除了这三处重复，也扣除了未计入总数的后发星群 3 颗（抄本 B 明确旁注 \grk{ἔξω τοῦ ἀριθμοῦ}“在总数之外”），且其各星等星数之和 $15+45+208+474+217+49+9+5=1022$ 严丝合缝。}",
        r"\end{quote}",
        "",
    ]

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Generated {OUT_PATH} ({len(lines)} lines)")


if __name__ == "__main__":
    audit_and_generate()
