#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_appendices.py
Audits:
  1. book/data/observations.csv (all 99 dated historical observations across Books III-XI)
     and verifies the Nabonassar-to-Julian-Day conversion formula.
  2. book/data/star_catalog/book07_ch05_catalog.csv (528 rows, 27 constellations) +
     book/data/star_catalog/book08_ch01_catalog.csv (500 rows, 21 constellations)
     = 1,028 rows across all 48 Ptolemaic constellations.

Auto-generates:
  - book/public_chapters/appendices/generated_app_a_observations.tex
  - book/public_chapters/appendices/generated_app_b_constellations.tex
"""

import csv
import os
import re
from collections import Counter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BOOK_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BOOK_DIR, "data")
APP_DIR = os.path.join(BOOK_DIR, "public_chapters", "appendices")

OBS_CSV = os.path.join(DATA_DIR, "observations.csv")
CAT7_CSV = os.path.join(DATA_DIR, "star_catalog", "book07_ch05_catalog.csv")
CAT8_CSV = os.path.join(DATA_DIR, "star_catalog", "book08_ch01_catalog.csv")

OUT_APP_A = os.path.join(APP_DIR, "generated_app_a_observations.tex")
OUT_APP_B = os.path.join(APP_DIR, "generated_app_b_constellations.tex")

EXPECTED_OBS_HEADER = [
    "obs_id", "book_ch", "heiberg_ref", "observer", "location",
    "ancient_date", "julian_date", "phenomenon", "measured_value", "notes",
]

# 48 Ptolemaic constellations: const_no -> (Greek nominative, Latin name, IAU code(s), Chinese traditional Xingguan)
CONST_META = {
    1:  ("Ἄρκτος μικρά", "Ursa Minor", "UMi", "勾陈、北极（帝星、太子、庶子、后宫、天枢）"),
    2:  ("Ἄρκτος μεγάλη", "Ursa Major", "UMa", "北斗七星、文昌、三台、内阶、太尊、太阳守、常陈"),
    3:  ("Δράκων", "Draco", "Dra", "紫微右垣、紫微左垣、天厨、天棓、天柱、尚书、御女"),
    4:  ("Κηφεύς", "Cepheus", "Cep", "钩陈（部分）、造父、天钩、少卫、上卫、腾蛇（部分）"),
    5:  ("Βοώτης", "Boötes", "Boo", "大角、左摄提、右摄提、梗河、招摇、玄戈、七公、亢池"),
    6:  ("Στέφανος βόρειος", "Corona Borealis", "CrB", "贯索（九星主体）"),
    7:  ("Ὁ ἐν γόνασιν", "Hercules", "Her", "天市右垣、天市左垣、帝座、宗人、宗正、帛度、天纪、女床、七公"),
    8:  ("Λύρα", "Lyra", "Lyr", "织女、渐台、辇道（部分）"),
    9:  ("Ὄρνις", "Cygnus", "Cyg", "天津、辇道、奚仲、车府、腾蛇（部分）"),
    10: ("Κασσιέπεια", "Cassiopeia", "Cas", "王良、策、阁道、附路、华盖、传舍"),
    11: ("Περσεύς", "Perseus", "Per", "天船、大陵、积尸、卷舌、天谗、积水"),
    12: ("Ἡνίοχος", "Auriga", "Aur", "五车、柱、咸池、天潢、座旗"),
    13: ("Ὀφιοῦχος", "Ophiuchus", "Oph", "候、宗正、宗人、天市左垣、天市右垣、市楼、东咸、天江"),
    14: ("Ὄφις Ὀφιούχου", "Serpens", "Ser (Cap/Cau)", "天市右垣（蜀、巴、梁、楚等）、天市左垣、天乳、列肆"),
    15: ("Ὀιστός", "Sagitta", "Sge", "左旗（主体）"),
    16: ("Ἀετός", "Aquila", "Aql", "河鼓、右旗、天桴、离珠、天弁（部分）"),
    17: ("Δελφίς", "Delphinus", "Del", "瓠瓜、败瓜"),
    18: ("Ἵππου προτομή", "Equuleus", "Equ", "虚宿（司非、司危）、人（部分）"),
    19: ("Ἵππος", "Pegasus", "Peg", "室宿、壁宿、离宫、雷电、土公吏、杵、臼、人"),
    20: ("Ἀνδρομέδα", "Andromeda", "And", "奎宿、壁宿（壁宿二）、天大将军、军南门、腾蛇"),
    21: ("Τρίγωνον", "Triangulum", "Tri", "天大将军（部分）、娄宿北侧"),
    22: ("Κριός", "Aries", "Ari", "娄宿、胃宿、左更、天阴、天阿"),
    23: ("Ταῦρος", "Taurus", "Tau", "昴宿、毕宿、天关、天高、诸王、厉石、天街、五车（五车五）"),
    24: ("Δίδυμοι", "Gemini", "Gem", "井宿、北河、五诸侯、积薪、爟、天樽、四渎"),
    25: ("Καρκίνος", "Cancer", "Cnc", "鬼宿、积尸气、爟、柳宿北侧"),
    26: ("Λέων", "Leo", "Leo (+Com)", "轩辕、太微右垣、五帝座、灵台、虎贲、长垣、少微；外 6–8 为郎位/周鼎（今 Com）"),
    27: ("Παρθένος", "Virgo", "Vir", "角宿、亢宿、太微左垣、东次相、东上相、进贤、平道、天田、天门"),
    28: ("Χηλαί", "Libra", "Lib", "氐宿、天辐、折威、日、阵车"),
    29: ("Σκορπίος", "Scorpius", "Sco", "房宿、心宿、尾宿、键闭、罚、西咸、天辐、神宫、傅说、鱼"),
    30: ("Τοξότης", "Sagittarius", "Sgr", "箕宿、斗宿、建、天弁、天龠、天鸡、狗国、狗、农丈人"),
    31: ("Αἰγόκερως", "Capricornus", "Cap", "牛宿、女宿、罗堰、天田、九坎、垒壁阵、羽林军、哭"),
    32: ("Ὑδροχόος", "Aquarius", "Aqr", "女宿、虚宿、危宿、坟墓、泣、哭、天垒城、垒壁阵、羽林军、天纲"),
    33: ("Ἰχθύες", "Pisces", "Psc", "壁宿、奎宿、外屏、云雨、霹雳、土公、右更"),
    34: ("Κῆτος", "Cetus", "Cet", "天仓、天囷、天苑、天溷、刍藁、土司空、鈇锧"),
    35: ("Ὠρίων", "Orion", "Ori", "参宿、觜宿、伐、玉井、屏、军井、水府、司怪"),
    36: ("Ποταμός", "Eridanus", "Eri", "天苑、天园、九州殊口、九斿、玉井（部分）、天潢南侧"),
    37: ("Λαγωός", "Lepus", "Lep", "厕、屏、军井"),
    38: ("Κύων", "Canis Major", "CMa", "天狼、弧矢、军市、野鸡、丈人、子、孙"),
    39: ("Προκύων", "Canis Minor", "CMi", "南河（南河三、南河二）"),
    40: ("Ἀργώ", "Argo Navis", "Car/Pup/Vel", "老人星（Car）、弧矢、天社、天记、天狗（今分船底座/船尾座/船帆座）"),
    41: ("Ὕδρος", "Hydra", "Hya", "柳宿、星宿、张宿、平、天纪南侧、青丘、外厨"),
    42: ("Κρατήρ", "Crater", "Crt", "翼宿（主体）"),
    43: ("Κόραξ", "Corvus", "Crv", "轸宿、左辖、右辖、长沙"),
    44: ("Κένταυρος", "Centaurus", "Cen (+Cru)", "库楼、柱、衡、南门、马尾、骑官；后足 4 星今归南十字座（Cru）"),
    45: ("Θηρίον", "Lupus", "Lup", "骑官、车骑、从官、积卒、顿顽、阵车"),
    46: ("Θυμιατήριον", "Ara", "Ara", "杵（尾宿南）、龟"),
    47: ("Στέφανος νότιος", "Corona Australis", "CrA", "鳖（十一星）"),
    48: ("Ἰχθὺς νότιος", "Piscis Austrinus", "PsA", "北落师门、败臼、天钱、天纲"),
}

SHARED_NOTES = {
    7: "含与牧夫座共星 1 颗（实计 28+1）",
    23: "含与御夫座共星 1 颗（实计 32+11）",
    26: "外含后发星群 3 星（不计入总数）",
    48: "含与宝瓶座共星 1 颗（实计 11+6）",
}


def jdn_from_julian(year, month, day):
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083


def verify_calendar_formula():
    nab_epoch = jdn_from_julian(-746, 2, 26)
    assert nab_epoch == 1448638, f"Expected Nabonassar epoch JD 1448638, got {nab_epoch}"
    checks = [
        ("Philip 1 (Nab 425)", 425, (-323, 11, 12)),
        ("Augustus 1 (Nab 719)", 719, (-29, 8, 31)),
        ("Hadrian 1 (Nab 864)", 864, (116, 7, 25)),
        ("Antoninus 1 (Nab 885)", 885, (137, 7, 20)),
    ]
    for name, nab_y, (jy, jm, jd) in checks:
        calc = nab_epoch + (nab_y - 1) * 365
        expect = jdn_from_julian(jy, jm, jd)
        assert calc == expect, f"Calendar check failed for {name}: {calc} != {expect}"
    print("[CALENDAR AUDIT PASS] Nabonassar epoch JD 1448638 & Philip/Augustus/Hadrian/Antoninus epochs verified 100%!")


def escape_tex(s):
    """Safely convert plain UTF-8 text from CSV into XeLaTeX-clean prose with zero missing glyphs."""
    s = s.strip()
    # Escape LaTeX specials
    s = s.replace("\\", r"\textbackslash{}")
    s = s.replace("&", r"\&")
    s = s.replace("%", r"\%")
    s = s.replace("#", r"\#")
    # Escape underscores first, then restore math subscript a_V/a_E cleanly
    s = s.replace("_", r"\_")
    s = s.replace(r"a\_V/a\_E", r"$a_V/a_E$")
    # Replace Unicode fractions, symbols, Greek letters, superscripts with crisp math/TeX
    repl = [
        ("R⊕", r"$R_\oplus$"),
        ("×", r"$\times$"),
        ("±", r"$\pm$"),
        ("≈", r"$\approx$"),
        ("²", r"\textsuperscript{2}"),
        ("D2", r"D\textsuperscript{2}"),
        ("¼", r"$\tfrac{1}{4}$"),
        ("½", r"$\tfrac{1}{2}$"),
        ("¾", r"$\tfrac{3}{4}$"),
        ("⅓", r"$\tfrac{1}{3}$"),
        ("⅔", r"$\tfrac{2}{3}$"),
        ("⅙", r"$\tfrac{1}{6}$"),
        ("⅚", r"$\tfrac{5}{6}$"),
        ("⅕", r"$\tfrac{1}{5}$"),
        ("⅖", r"$\tfrac{2}{5}$"),
        ("⅗", r"$\tfrac{3}{5}$"),
        ("Δλ̄", r"$\Delta\bar{\lambda}$"),
        ("Δᾱ", r"$\Delta\bar{\alpha}$"),
        ("α", r"$\alpha$"),
        ("β", r"$\beta$"),
        ("γ", r"$\gamma$"),
        ("δ", r"$\delta$"),
        ("ε", r"$\varepsilon$"),
        ("ζ", r"$\zeta$"),
        ("η", r"$\eta$"),
        ("θ", r"$\theta$"),
        ("π", r"$\pi$"),
        ("ν", r"$\nu$"),
        ("φ", r"$\varphi$"),
        ("ʹ", r"'"),
        ("κδ", r"\grk{κδ}"),
        ("κα", r"\grk{κα}"),
        ("ιε", r"\grk{ιε}"),
        ("καὶ", r"\grk{καὶ}"),
    ]
    for old, new in repl:
        s = s.replace(old, new)
    # Clean degree/arcminute/arcsecond combinations: e.g., 180°00' or 23°51'20'' or 23°51'20"
    s = s.replace("''", r"\textquoteright\textquoteright{}")
    s = re.sub(r'(\d+)\s*°', lambda m: f"${m.group(1)}^\\circ$", s)
    s = s.replace("°", r"$^\circ$")
    # Replace remaining straight double quotes used as arcseconds after digits: e.g. 15"
    s = re.sub(r'(\d+)"', lambda m: m.group(1) + r"\textquoteright\textquoteright{}", s)
    # Allow clean linebreaks in long sexagesimal strings or math equations inside narrow table cells
    s = s.replace(",", ",\\allowbreak ")
    s = s.replace("=", "=\\allowbreak ")
    s = s.replace("+", "+\\allowbreak ")
    return s


def audit_and_gen_observations():
    with open(OBS_CSV, encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        hdr = next(r)
        assert hdr == EXPECTED_OBS_HEADER, f"Bad header: {hdr}"
        rows = [row for row in r if any(c.strip() for c in row)]

    assert len(rows) == 99, f"Expected 99 unified observations, got {len(rows)}"
    ids = [row[0] for row in rows]
    assert len(ids) == len(set(ids)), "Duplicate obs_id in observations.csv!"

    book_counts = Counter()
    for i, row in enumerate(rows, 1):
        assert len(row) == 10, f"Row {i} has {len(row)} columns"
        for col_idx in (0, 1, 2, 3, 5, 6, 7, 8):
            assert row[col_idx].strip(), f"Empty required col {col_idx} in {row[0]}"
        b = row[0].split(".")[0]
        book_counts[b] += 1

    print(f"[OBS AUDIT PASS] {len(rows)} unified observations verified across Books III-XI:")
    for b in ["III", "IV", "V", "VI", "VII", "IX", "X", "XI"]:
        print(f"  Book {b:3s}: {book_counts[b]:2d} records")

    # Emit LaTeX longtable (total width <= 15.4 cm for zero overfull hboxes!)
    # Cols: 编号(1.65) | 卷页(1.55) | 观测者/地点(1.90) | 原始历日与公历换算(3.55) | 天象与实测值(3.60) | 理论用途与校核(2.55)
    # Sum = 14.80 cm + 10 * 2.2pt (~0.77 cm) = 15.57 cm <= 15.7 cm!
    lines = [
        "% AUTO-GENERATED by book/scripts/gen_appendices.py from book/data/observations.csv",
        "% DO NOT EDIT MANUALLY — edit observations.csv and re-run gen_appendices.py",
        "",
        r"\begingroup",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{2.2pt}",
        r"\renewcommand{\arraystretch}{1.15}",
        r"\begin{longtable}{@{}>{\raggedright\arraybackslash}p{1.62cm}>{\raggedright\arraybackslash}p{1.45cm}>{\raggedright\arraybackslash}p{1.85cm}>{\raggedright\arraybackslash}p{3.45cm}>{\raggedright\arraybackslash}p{3.55cm}>{\raggedright\arraybackslash}p{2.95cm}@{}}",
        r"\caption{《天文学大成》全书古代天象观测记录总表（卷 III–XI，共 99 条）}\label{tab:app_a_observations} \\",
        r"\toprule",
        r"\textbf{观测编号} & \textbf{出处与海氏页} & \textbf{观测者与地点} & \textbf{古代历日与儒略历换算} & \textbf{观测天象与原始测值} & \textbf{模型用途与独立核验摘要} \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"\textbf{观测编号} & \textbf{出处与海氏页} & \textbf{观测者与地点} & \textbf{古代历日与儒略历换算} & \textbf{观测天象与原始测值} & \textbf{模型用途与独立核验摘要} \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endlastfoot",
    ]

    BOOK_TITLES = {
        "III": "卷三：回归年长度、太阳偏心率与太阳历元观测（共 19 条）",
        "IV":  "卷四：巴比伦与亚历山大里亚月食观测（共 15 条）",
        "V":   "卷五：月球出差、本轮定向、三尺视差仪与远地点月食观测（共 7 条）",
        "VI":  "卷六：近地点月食与交食食限观测（共 2 条）",
        "VII": "卷七：恒星赤纬测定与月掩恒星岁差观测（共 14 条）",
        "IX":  "卷九：水星最大距角与古代水星位置观测（共 16 条）",
        "X":   "卷十：金星最大距角、合星与火星三冲日/掩星观测（共 16 条）",
        "XI":  "卷十一：木星与土星三冲日、非冲与古代掩/近星观测（共 10 条）",
    }

    last_book = None
    for idx, row in enumerate(rows, 1):
        obs_id, book_ch, href, obs, loc, adate, jdate, phen, mval, notes = row
        bk = obs_id.split(".")[0]
        if bk != last_book:
            if last_book is not None:
                lines.append(r"\midrule")
            lines.append(
                f"\\multicolumn{{6}}{{@{{}}p{{15.4cm}}@{{}}}}{{\\heiti\\color{{ptolnavy}} {BOOK_TITLES[bk]}}} \\\\"
            )
            lines.append(r"\midrule")
            last_book = bk

        c1 = f"{{\\tiny\\ttfamily\\seqsplit{{{escape_tex(obs_id)}}}}}"
        c2 = f"{escape_tex(book_ch)}\\newline {escape_tex(href)}"
        c3 = f"{escape_tex(obs)}（{escape_tex(loc)}）"
        c4 = f"{escape_tex(adate)}\\newline \\textbf{{{escape_tex(jdate)}}}"
        c5 = f"\\textbf{{{escape_tex(phen)}}}：{escape_tex(mval)}"
        c6 = escape_tex(notes)
        lines.append(f"{c1} & {c2} & {c3} & {c4} & {c5} & {c6} \\\\")

    lines += [
        r"\end{longtable}",
        r"\endgroup",
        "",
    ]

    os.makedirs(APP_DIR, exist_ok=True)
    with open(OUT_APP_A, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"[GEN OK] Wrote {len(lines)} lines to {OUT_APP_A}")
    return rows


def extract_page_span(pages):
    nums = []
    for p in pages:
        for tok in p.replace("–", "-").split("-"):
            tok = tok.strip()
            if tok.startswith("H"):
                nums.append(int(tok[1:]))
    return f"H{min(nums)}–H{max(nums)}" if min(nums) != max(nums) else f"H{min(nums)}"


def audit_and_gen_constellations():
    with open(CAT7_CSV, encoding="utf-8-sig", newline="") as f:
        rows7 = list(csv.DictReader(f))
    with open(CAT8_CSV, encoding="utf-8-sig", newline="") as f:
        rows8 = list(csv.DictReader(f))

    assert len(rows7) == 528, f"Expected 528 rows in Book VII.5, got {len(rows7)}"
    assert len(rows8) == 500, f"Expected 500 rows in Book VIII.1, got {len(rows8)}"
    all_stars = rows7 + rows8
    assert len(all_stars) == 1028, f"Expected 1,028 total star rows, got {len(all_stars)}"

    by_c = {}
    for r in all_stars:
        cno = int(r["const_no"])
        by_c.setdefault(cno, []).append(r)

    assert len(by_c) == 48 and sorted(by_c.keys()) == list(range(1, 49)), "Must have exactly constellations 1..48"

    # Compute exact zone totals
    n_in = n_inf = z_in = z_inf = s_in = s_inf = 0
    for cno in range(1, 49):
        crows = by_c[cno]
        ci = sum(1 for r in crows if r["informata"] == "0")
        cf = sum(1 for r in crows if r["informata"] == "1")
        if cno <= 21:
            n_in += ci; n_inf += cf
        elif cno <= 33:
            z_in += ci; z_inf += cf
        else:
            s_in += ci; s_inf += cf

    assert (n_in, n_inf, n_in + n_inf) == (332, 29, 361)
    assert (z_in, z_inf, z_in + z_inf) == (290, 60, 350)
    assert (s_in, s_inf, s_in + s_inf) == (298, 19, 317)
    assert (n_in + z_in + s_in, n_inf + z_inf + s_inf) == (920, 108)
    print(
        f"[CATALOG AUDIT PASS] 528 (VII.5) + 500 (VIII.1) = 1,028 catalog rows across 48 constellations:\n"
        f"  - Northern (1-21):  332 in + 29 inf = 361 rows (360 Ptolemy-counted + 1 shared Her 29)\n"
        f"  - Zodiacal (22-33): 290 in + 60 inf = 350 rows (346 Ptolemy-counted + 1 shared Tau 21 + 3 Plokamos)\n"
        f"  - Southern (34-48): 298 in + 19 inf = 317 rows (316 Ptolemy-counted + 1 shared PsA 1)\n"
        f"  - Grand Total:      920 in + 108 inf = 1,028 rows (= 1,022 counted + 3 Plokamos + 3 shared)"
    )

    # Emit LaTeX longtable (width <= 15.5 cm)
    # Cols: 序(0.55) | 中文名(1.45) | 古希腊原名(2.25) | 拉丁名与IAU(2.60) | 星数内/外/合(1.55) | 海氏页(1.30) | 中国传统星官对照(4.70)
    # Sum = 14.40 cm + 12*2.4pt (~1.01 cm) = 15.41 cm <= 15.7 cm!
    lines = [
        "% AUTO-GENERATED by book/scripts/gen_appendices.py from book07_ch05_catalog.csv & book08_ch01_catalog.csv",
        "% DO NOT EDIT MANUALLY — edit the star catalog CSVs and re-run gen_appendices.py",
        "",
        r"\begingroup",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{2.4pt}",
        r"\renewcommand{\arraystretch}{1.16}",
        r"\begin{longtable}{@{}r>{\raggedright\arraybackslash}p{1.42cm}>{\raggedright\arraybackslash}p{2.25cm}>{\raggedright\arraybackslash}p{2.55cm}c>{\centering\arraybackslash}p{1.28cm}>{\raggedright\arraybackslash}p{4.80cm}@{}}",
        r"\caption{托勒密《天文学大成》全天四十八星座古希腊、拉丁、IAU 与中国传统星官对照总表（共 1,028 条星目）}\label{tab:app_b_constellations} \\",
        r"\toprule",
        r"\textbf{序} & \textbf{译名} & \textbf{古希腊原名} & \textbf{拉丁名 / IAU} & \textbf{内+外=合} & \textbf{海氏页} & \textbf{中国传统三垣二十八宿对应星官} \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"\textbf{序} & \textbf{译名} & \textbf{古希腊原名} & \textbf{拉丁名 / IAU} & \textbf{内+外=合} & \textbf{海氏页} & \textbf{中国传统三垣二十八宿对应星官} \\",
        r"\midrule",
        r"\endhead",
        r"\bottomrule",
        r"\endlastfoot",
    ]

    ZONES = [
        (1,  "甲、北天二十一星座（卷七第五章，海伯格本 I.2 H38–H83）"),
        (22, "乙、黄道十二星座（卷七第五章 H84–H105；卷八第一章 H106–H129）"),
        (34, "丙、南天十五星座（卷八第一章，海伯格本 I.2 H130–H169）"),
    ]
    zone_map = dict(ZONES)

    for cno in range(1, 49):
        if cno in zone_map:
            if cno == 22:
                lines.append(r"\midrule")
                lines.append(
                    r"\multicolumn{7}{@{}p{15.4cm}@{}}{\kaishu 北天区小计：21 星座，表列 $332+29=361$ 条（扣武仙座第 29 星与牧夫座第 9 星共星，托勒密实计 \textbf{360} 颗）。} \\"
                )
                lines.append(r"\midrule")
            elif cno == 34:
                lines.append(r"\midrule")
                lines.append(
                    r"\multicolumn{7}{@{}p{15.4cm}@{}}{\kaishu 黄道带小计：12 星座，表列 $290+60=350$ 条（扣金牛座第 21 星共星及后发星群 3 星，托勒密实计 \textbf{346} 颗，另加后发星群 3 星）。} \\"
                )
                lines.append(r"\midrule")
            lines.append(
                f"\\multicolumn{{7}}{{@{{}}p{{15.4cm}}@{{}}}}{{\\heiti\\color{{ptolnavy}} {zone_map[cno]}}} \\\\"
            )
            lines.append(r"\midrule")

        crows = by_c[cno]
        zh = crows[0]["const_zh"]
        ci = sum(1 for r in crows if r["informata"] == "0")
        cf = sum(1 for r in crows if r["informata"] == "1")
        tot = ci + cf
        span = extract_page_span([r["heiberg_page"] for r in crows])
        grk_nom, lat, iau, cn_xingguan = CONST_META[cno]
        note = SHARED_NOTES.get(cno, "")
        cn_cell = f"{cn_xingguan}（{note}）" if note else cn_xingguan
        cnt_str = f"${ci}+{cf}={tot}$" if cf > 0 else f"${ci}+0={tot}$"

        lines.append(
            f"{cno} & {zh} & \\grk{{{grk_nom}}} & \\textit{{{lat}}} (\\textsf{{{iau}}}) & {cnt_str} & \\textsf{{{span}}} & {cn_cell} \\\\"
        )

    lines += [
        r"\midrule",
        r"\multicolumn{7}{@{}p{15.4cm}@{}}{\kaishu 南天区小计：15 星座，表列 $298+19=317$ 条（扣南鱼座第 1 星与宝瓶座第 42 星北落师门共星，托勒密实计 \textbf{316} 颗）。} \\",
        r"\midrule",
        r"\multicolumn{7}{@{}p{15.4cm}@{}}{\textbf{全天四十八星座总计}：卷七第五章 528 条 + 卷八第一章 500 条 = \textbf{1,028 条星目}（形象内 920 条 + 形象外 108 条），扣除三处共星重复登录（Her\,29 = Boo\,9、Tau\,21 = Aur\,11、PsA\,1 = Aqr\,42）得 \textbf{1,025 颗独立恒星}；再扣不计入总数的后发星群（\grk{Πλόκαμος}）3 颗，恰合托勒密总计 \textbf{1,022 颗}（$360 + 346 + 316 = 1,022$）。} \\",
        r"\end{longtable}",
        r"\endgroup",
        "",
    ]

    with open(OUT_APP_B, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    print(f"[GEN OK] Wrote {len(lines)} lines to {OUT_APP_B}")


if __name__ == "__main__":
    verify_calendar_formula()
    audit_and_gen_observations()
    audit_and_gen_constellations()
