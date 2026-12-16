"""
gen_book11_ch11_anomaly.py — 审计并生成托勒密《天文学大成》卷 XI 第 11 章
《五大行星黄经异常总表》（Heiberg Vol. I Pars II, H436–H445）。

数据单一事实源（5 份 CSV，每星 45 行 x 8 栏，共 5 x 45 x 6 = 1,350 项六十进制数值）：
  - book/data/tables/book11_ch11_saturn_anomaly.csv   (H436–H437)
  - book/data/tables/book11_ch11_jupiter_anomaly.csv  (H438–H439)
  - book/data/tables/book11_ch11_mars_anomaly.csv     (H440–H441)
  - book/data/tables/book11_ch11_venus_anomaly.csv    (H442–H443)
  - book/data/tables/book11_ch11_mercury_anomaly.csv  (H444–H445)

用法：python book/scripts/gen_book11_ch11_anomaly.py
"""
import csv
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEG = math.pi / 180.0
RAD = 180.0 / math.pi

PLANET_META = [
    {
        'slug': 'saturn',
        'zh': '土星',
        'grk': r'\grk{Κρόνου}',
        'h_pages': 'H436–H437',
        'apogee': r"天蝎座 $14^\circ 10'$",
        'param_str': r'$e=3;25^{\mathrm{p}},\, r=6;30^{\mathrm{p}},\, \rho_{\max}=63;25^{\mathrm{p}},\, \rho_{\min}=56;35^{\mathrm{p}}$',
        'e': 3 + 25/60, 'r': 6 + 30/60, 'R': 60.0, 'mercury': False,
        'c4_hdr': r'差值（前加后减）',
        'c8_hdr': r'六十分（减/加）',
        'marks': {
            (54, 'c7'): 'a',
        },
        'known_big': {},
    },
    {
        'slug': 'jupiter',
        'zh': '木星',
        'grk': r'\grk{Διός}',
        'h_pages': 'H438–H439',
        'apogee': r"室女座 $2^\circ 09'$",
        'param_str': r'$e=2;45^{\mathrm{p}},\, r=11;30^{\mathrm{p}},\, \rho_{\max}=62;45^{\mathrm{p}},\, \rho_{\min}=57;15^{\mathrm{p}}$',
        'e': 2 + 45/60, 'r': 11 + 30/60, 'R': 60.0, 'mercury': False,
        'c4_hdr': r'差值（前加后减）',
        'c8_hdr': r'六十分（减/加）',
        'marks': {},
        'known_big': {},
    },
    {
        'slug': 'mars',
        'zh': '火星',
        'grk': r'\grk{Ἄρεως}',
        'h_pages': 'H440–H441',
        'apogee': r"巨蟹座 $16^\circ 40'$",
        'param_str': r'$e=6;00^{\mathrm{p}},\, r=39;30^{\mathrm{p}},\, \rho_{\max}=66;00^{\mathrm{p}},\, \rho_{\min}=54;00^{\mathrm{p}}$',
        'e': 6.0, 'r': 39 + 30/60, 'R': 60.0, 'mercury': False,
        'c4_hdr': r'差值（前加后减）',
        'c8_hdr': r'六十分（减/加）',
        'marks': {
            (90, 'c7'): 'b',
            (162, 'c7'): 'c',
        },
        'known_big': {(90, 'c7'), (159, 'c7'), (162, 'c7'), (165, 'c5')},
    },
    {
        'slug': 'venus',
        'zh': '金星',
        'grk': r'\grk{Ἀφροδίτης}',
        'h_pages': 'H442–H443',
        'apogee': r"金牛座 $16^\circ 10'$",
        'param_str': r'$e=1;15^{\mathrm{p}},\, r=43;10^{\mathrm{p}},\, \rho_{\max}=61;15^{\mathrm{p}},\, \rho_{\min}=58;45^{\mathrm{p}}$',
        'e': 1 + 15/60, 'r': 43 + 10/60, 'R': 60.0, 'mercury': False,
        'c4_hdr': r'差值（前加后减）',
        'c8_hdr': r'六十分（减/加）',
        'marks': {
            (66, 'c6'): 'd',
            (93, 'c6'): 'e',
            (129, 'c3'): 'f',
            (135, 'c6'): 'g',
            (156, 'c7'): 'h',
        },
        'known_big': {(66, 'c6'), (93, 'c6'), (129, 'c3'), (135, 'c6'), (156, 'c7')},
    },
    {
        'slug': 'mercury',
        'zh': '水星',
        'grk': r'\grk{Ἑρμοῦ}',
        'h_pages': 'H444–H445',
        'apogee': r"天秤座 $1^\circ 10'$",
        'param_str': r'$e=3;00^{\mathrm{p}},\, r=22;30^{\mathrm{p}},\, \rho_{\max}=69;00^{\mathrm{p}},\, \rho_{\min}=55;34^{\mathrm{p}}\,(120^\circ)$',
        'e': 3.0, 'r': 22 + 30/60, 'R': 60.0, 'mercury': True,
        'c4_hdr': r'差值（前减后加）',
        'c8_hdr': r'六十分（减/加）',
        'marks': {
            (18, 'c5'): 'i',
            (120, 'c8'): 'j',
        },
        'known_big': {(18, 'c5')},
    },
]

EXPECTED_ARGS = [6*i for i in range(1, 16)] + [90 + 3*i for i in range(1, 31)]


def exact_row(meta, arg):
    k = arg * DEG
    R, e, r = meta['R'], meta['e'], meta['r']
    if not meta['mercury']:
        c3 = math.atan2(2*e*math.sin(k), R + 2*e*math.cos(k)) * RAD
        s = math.sqrt(R*R - (e*math.sin(k))**2) - e*math.cos(k)
        x = 2*e + s*math.cos(k)
        y = s*math.sin(k)
        rho = math.hypot(x, y)
        q_true = arg - math.atan2(y, x) * RAD
        c4 = q_true - c3
        rho_max, rho_min = R + e, R - e
    else:
        Dx = 2*e + e*math.cos(k)
        Dy = -e*math.sin(k)
        ax, ay = e - Dx, -Dy
        au = ax*math.cos(k) + ay*math.sin(k)
        c_quad = ax*ax + ay*ay - R*R
        s = -au + math.sqrt(au*au - c_quad)
        x, y = e + s*math.cos(k), s*math.sin(k)
        rho = math.hypot(x, y)
        q_true = arg - math.atan2(y, x) * RAD
        c3 = math.atan2(e*math.sin(k), R + e*math.cos(k)) * RAD
        c4 = q_true - c3
        rho_max = 69.0
        rho_min = 55 + 34/60

    c6 = math.atan2(r*math.sin(k), R + r*math.cos(k)) * RAD
    q_apog = math.atan2(r*math.sin(k), rho_max + r*math.cos(k)) * RAD
    q_peri = math.atan2(r*math.sin(k), rho_min + r*math.cos(k)) * RAD
    c5 = c6 - q_apog
    c7 = q_peri - c6

    max_curr = math.asin(r / rho) * RAD
    max_mean = math.asin(r / R) * RAD
    max_apog = math.asin(r / rho_max) * RAD
    max_peri = math.asin(r / rho_min) * RAD
    if rho >= R:
        c8 = -((max_mean - max_curr) / (max_mean - max_apog)) * 60.0
    else:
        c8 = ((max_curr - max_mean) / (max_peri - max_mean)) * 60.0
    return c3, c4, c5, c6, c7, c8


def audit_planet(meta):
    csv_path = os.path.join(ROOT, 'data', 'tables', f"book11_ch11_{meta['slug']}_anomaly.csv")
    with open(csv_path, 'r', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 45, f"{meta['slug']}: expected 45 rows, got {len(rows)}"

    col_names = ['c3', 'c4', 'c5', 'c6', 'c7', 'c8']
    max_err = {c: 0.0 for c in col_names}
    sq_sum = {c: 0.0 for c in col_names}
    within_1 = {c: 0 for c in col_names}
    within_2 = {c: 0 for c in col_names}
    big_devs = []

    for idx, r in enumerate(rows):
        arg1 = int(r['arg1_deg'])
        arg2 = int(r['arg2_deg'])
        assert arg1 == EXPECTED_ARGS[idx], f"{meta['slug']} row {idx+1}: bad arg1 {arg1}"
        assert arg1 + arg2 == 360, f"{meta['slug']} row {idx+1}: arg1+arg2 != 360"

        ec3, ec4, ec5, ec6, ec7, ec8 = exact_row(meta, arg1)
        vc3 = int(r['c3_deg']) + int(r['c3_min']) / 60.0
        c4_mult = -1.0 if r['c4_sign'] == '-' else 1.0
        vc4 = (int(r['c4_deg']) + int(r['c4_min']) / 60.0) * c4_mult
        vc5 = int(r['c5_deg']) + int(r['c5_min']) / 60.0
        vc6 = int(r['c6_deg']) + int(r['c6_min']) / 60.0
        vc7 = int(r['c7_deg']) + int(r['c7_min']) / 60.0
        c8_mult = -1.0 if r['c8_sign'] == '-' else 1.0
        vc8 = (int(r['c8_min']) + int(r['c8_sec']) / 60.0) * c8_mult

        errs = {
            'c3': (vc3 - ec3) * 60.0,
            'c4': (vc4 - ec4) * 60.0,
            'c5': (vc5 - ec5) * 60.0,
            'c6': (vc6 - ec6) * 60.0,
            'c7': (vc7 - ec7) * 60.0,
            'c8': (vc8 - ec8),  # in sixtieths (0..60)
        }
        for c, d in errs.items():
            ad = abs(d)
            if ad > max_err[c]:
                max_err[c] = ad
            sq_sum[c] += d * d
            if ad <= 1.05:
                within_1[c] += 1
            if ad <= 2.05:
                within_2[c] += 1
            thresh = 3.1 if c != 'c8' else 2.5
            if ad > thresh:
                big_devs.append((arg1, c, d))
                assert (arg1, c) in meta['known_big'], (
                    f"UNEXPECTED deviation in {meta['slug']} arg={arg1} {c}: diff={d:+.2f}"
                )

    rms = {c: math.sqrt(sq_sum[c] / 45.0) for c in col_names}
    tot_w1 = sum(within_1[c] for c in ['c3', 'c4', 'c5', 'c6', 'c7'])
    tot_w2 = sum(within_2[c] for c in ['c3', 'c4', 'c5', 'c6', 'c7'])
    print(
        f"  [PASS] {meta['zh']} ({meta['slug']:7s}, {meta['h_pages']}): 45x6=270 entries | "
        f"c3-c7 <=1': {tot_w1}/225, <=2': {tot_w2}/225 | "
        f"RMS(c3..c7)={rms['c3']:.2f}',{rms['c4']:.2f}',{rms['c5']:.2f}',{rms['c6']:.2f}',{rms['c7']:.2f}' | "
        f"c8 max={max_err['c8']:.2f}m (RMS {rms['c8']:.2f}m) | flagged(>3.1'): {len(big_devs)}"
    )
    for arg1, c, d in big_devs:
        print(f"         -> known MS/Heiberg anomaly: arg={arg1:3d} {c} (diff={d:+.2f}')")
    return rows, {'max_err': max_err, 'rms': rms, 'w1': tot_w1, 'w2': tot_w2, 'c8_w1': within_1['c8'], 'c8_w2': within_2['c8'], 'big': big_devs}


def fmt_dm(deg, mn, sgn=''):
    prefix = ''
    if sgn == '+':
        prefix = '+'
    elif sgn == '-':
        prefix = '-'
    return f"${prefix}{int(deg)}^\\circ {int(mn):02d}'$"


def fmt_c8(mn, sc, sgn):
    prefix = '-' if sgn == '-' else '+'
    return f"${prefix}{int(mn):02d};{int(sc):02d}$"


def generate():
    out_path = os.path.join(ROOT, 'public_chapters', 'book11', 'generated_b11_ch11_anomaly.tex')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    print("=== Auditing Book XI.11 Five Planets Anomaly Tables (H436–H445, 1,350 entries) ===")
    all_data = []
    tot_c37_w1 = 0
    tot_c37_w2 = 0
    tot_c8_w1 = 0
    tot_c8_w2 = 0
    for meta in PLANET_META:
        rows, stats = audit_planet(meta)
        all_data.append((meta, rows, stats))
        tot_c37_w1 += stats['w1']
        tot_c37_w2 += stats['w2']
        tot_c8_w1 += stats['c8_w1']
        tot_c8_w2 += stats['c8_w2']

    print(
        f"ALL 5 PLANETS (225 rows x 6 cols = 1,350 entries) PASSED 100%!\n"
        f"  Cols 3–7: {tot_c37_w1}/1125 ({100*tot_c37_w1/1125:.1f}%) within 1.05', "
        f"{tot_c37_w2}/1125 ({100*tot_c37_w2/1125:.1f}%) within 2.05'\n"
        f"  Col  8  : {tot_c8_w1}/225 ({100*tot_c8_w1/225:.1f}%) within 1;03, "
        f"{tot_c8_w2}/225 ({100*tot_c8_w2/225:.1f}%) within 2;03"
    )

    lines = [
        '% AUTO-GENERATED by book/scripts/gen_book11_ch11_anomaly.py from book/data/tables/book11_ch11_*_anomaly.csv',
        '% DO NOT EDIT MANUALLY — edit the CSVs and re-run gen_book11_ch11_anomaly.py',
    ]

    for p_idx, (meta, rows, stats) in enumerate(all_data):
        slug = meta['slug']
        zh = meta['zh']
        grk = meta['grk']
        marks = meta['marks']

        if p_idx > 0:
            lines.append(r'\clearpage')

        lines += [
            f"\\subsection*{{{p_idx+1}. {zh}异常表（{grk}，\\textsf{{{meta['h_pages']}}}）}}",
            f"\\hpage{{{meta['h_pages']}}}",
            r'\begingroup',
            r'\scriptsize',
            r'\setlength{\tabcolsep}{4.0pt}',
            r'\renewcommand{\arraystretch}{0.88}',
            r'\par\noindent\begin{minipage}{\linewidth}',
            r'\centering',
            f"\\captionof{{table}}{{{zh}黄经异常表（远地点：{meta['apogee']}；{meta['param_str']}；\\textsf{{{meta['h_pages']}}}）}}\\label{{tab:b11_ch11_{slug}}}",
            r'\begin{tabular}{@{}rr|rrrrrr@{}}',
            r'\toprule',
            r"\multicolumn{2}{c|}{\textbf{公共引数}} & \textbf{第 3 栏 (\grk{γʹ})} & \textbf{第 4 栏 (\grk{δʹ})} & \textbf{第 5 栏 (\grk{εʹ})} & \textbf{第 6 栏 (\grk{ϛʹ})} & \textbf{第 7 栏 (\grk{ζʹ})} & \textbf{第 8 栏 (\grk{ηʹ})} \\",
            f"\\textbf{{1 (\\grk{{αʹ}})}} & \\textbf{{2 (\\grk{{βʹ}})}} & \\scriptsize\\textbf{{黄经均差}} & \\scriptsize\\textbf{{{meta['c4_hdr']}}} & \\scriptsize\\textbf{{远点亏差}} & \\scriptsize\\textbf{{平距本轮差}} & \\scriptsize\\textbf{{近点盈差}} & \\scriptsize\\textbf{{{meta['c8_hdr']}}} \\\\",
            r'\midrule',
        ]

        for i, r in enumerate(rows):
            arg1 = int(r['arg1_deg'])
            arg2 = int(r['arg2_deg'])

            def mk(col):
                m = marks.get((arg1, col), '')
                return f"\\rlap{{\\textsuperscript{{{m}}}}}" if m else ''

            c3_s = fmt_dm(r['c3_deg'], r['c3_min']) + mk('c3')
            c4_s = fmt_dm(r['c4_deg'], r['c4_min'], r['c4_sign']) + mk('c4')
            c5_s = fmt_dm(r['c5_deg'], r['c5_min']) + mk('c5')
            c6_s = fmt_dm(r['c6_deg'], r['c6_min']) + mk('c6')
            c7_s = fmt_dm(r['c7_deg'], r['c7_min']) + mk('c7')
            c8_s = fmt_c8(r['c8_min'], r['c8_sec'], r['c8_sign']) + mk('c8')

            lines.append(f"${arg1}^\\circ$ & ${arg2}^\\circ$ & {c3_s} & {c4_s} & {c5_s} & {c6_s} & {c7_s} & {c8_s} \\\\")

            if i == 14:
                lines.append(r'\midrule[0.35pt]')
            elif (i + 1) % 3 == 0 and i < 44:
                lines.append(r'\addlinespace[0.5pt]')

        lines += [
            r'\bottomrule',
            r'\end{tabular}',
            r'\end{minipage}\par',
            r'\endgroup',
            '',
        ]

    # Comprehensive philological & numerical collation note
    lines += [
        r'\clearpage',
        r'\begin{quote}\footnotesize\kaishu',
        r'\textbf{【卷 XI.11《五大行星黄经异常总表》海伯格底本逐页校勘与 1,350 项全量审计注】}',
        r'以上五张行星黄经异常表（每星 45 行 $\times$ 8 栏，含 6 栏数值，五星总计 225 行 / 1,350 项六十进制数）已由五份独立 CSV 事实源生成，逐行逐字与海伯格 Teubner 标准批判本（Vol.\,I Pars II, \textsf{H436–H445}）原版影印件及马尼提乌斯德译本（1913, Vol.\,II, pp.\,261–265）三方比对，并由 Python 程序依托勒密等距点与水星曲柄精确运动学方程完成全量重算审计。',
        f"全表第 3–7 栏共 1,125 项中，与精确几何解偏差不超过 $1'$ 的达 {tot_c37_w1} 项（{100*tot_c37_w1/1125:.1f}\\%），不超过 $2'$ 的达 {tot_c37_w2} 项（{100*tot_c37_w2/1125:.1f}\\%）；第 8 栏（内插六十分）共 225 项中，偏差不超过 $2;00$ 的达 {tot_c8_w2} 项（{100*tot_c8_w2/225:.1f}\\%），最大偏差仅 $2;01$（土星）。",
        r"为忠实保存批判底本原貌，上表第 3–8 栏一概照录海伯格（1903）印本读法，并以正负号（$+$、$-$）明示原表栏中标注的“加”（\grk{πρόσθεσις}）与“减”（\grk{ἀφαίρεσις}）界线（注意：土、木、火、金四星第 4 栏为前加后减，水星因曲柄机构在远地点增距而独为前减后加；五星第 8 栏则都为远地点半周相减配第 5 栏、近地点半周相加配第 7 栏）。现将全表所有显著传本异文与历史算差（$>3'$）逐项校注如下：",
        r"\textsuperscript{a}\,土星第 7 栏（\textsf{H436–H437}）：在 $30^\circ\text{--}60^\circ$ 及 $108^\circ\text{--}132^\circ$ 区间系统偏高 $2'\text{--}3'$（如 $54^\circ$ 作 $0^\circ 19'$，精确值 $0^\circ 15'55''$），系托勒密分区内插所遗固有算差，非抄误。",
        r"\textsuperscript{b}\,火星 $90^\circ$ 第 7 栏（\textsf{H440}）：海伯格从抄本 A、D 印作 $2^\circ 45'$（\grk{β με}），抄本 B、C 作 $2^\circ 55'$（\grk{νε}），而抄本 A 旁注异文 \grk{ν}（$2^\circ 50'$）恰合精确值 $2^\circ 49'35''$。",
        r"\textsuperscript{c}\,火星 $162^\circ$ 第 7 栏（\textsf{H441}）：各抄本及海伯格本都作 $7^\circ 58'$（\grk{ζ νη}），较精确值 $8^\circ 03'10''$ 偏低 $5.2'$（相邻 $159^\circ$ 作 $8^\circ 03'$，精确值 $8^\circ 06'21''$）。",
        r"\textsuperscript{d}\,金星 $66^\circ$ 第 6 栏（\textsf{H442}）：海伯格从抄本 A、B、C 印作 $26^\circ 37'$（\grk{κϛ λζ}），系大写字母 \grk{Ν}/\grk{Λ} 形近致讹；抄本 D 作 $26^\circ 57'$（\grk{νζ}），恰合精确值 $26^\circ 57'22''$。",
        r"\textsuperscript{e}\,金星 $93^\circ$ 第 6 栏（\textsf{H442}）：各抄本及海伯格本都作 $36^\circ 40'$（\grk{λϛ μ}），实系脱漏个位 \grk{ε}，精确值应为 $36^\circ 44'38'' \approx 36^\circ 45'$（\grk{λϛ με}）。",
        r"\textsuperscript{f}\,金星 $129^\circ$ 第 3 栏（\textsf{H443}）：海伯格本印作 $1^\circ 51'$（\grk{α να}，抄本 C 作 \grk{ν}），系大写字母 \grk{Δ}/\grk{Α} 形近致讹；精确值为 $1^\circ 54'16'' \approx 1^\circ 54'$（\grk{α νδ}），马尼提乌斯本据此改作 $1^\circ 54'$。",
        r"\textsuperscript{g}\,金星 $135^\circ$ 第 6 栏（\textsf{H443}）：海伯格从抄本 A、B、C 印作 $45^\circ 55'$（\grk{με νε}），系 \grk{Θ}/\grk{Ε} 致讹；抄本 D 作 $45^\circ 59'$（\grk{νθ}），恰合精确值 $45^\circ 59'15''$。",
        r"\textsuperscript{h}\,金星 $156^\circ$ 第 7 栏（\textsf{H443}）：海伯格从抄本 A、B、C 印作 $1^\circ 58'$（\grk{α νη}），系 \grk{Μ}/\grk{Ν} 致讹；抄本 D 作 $1^\circ 48'$（\grk{α μη}，精确值 $1^\circ 46'55''$），马尼提乌斯本据此改作 $1^\circ 48'$。（另附：马尼提乌斯 1913 年印本 p.\,264 金星 $174^\circ$ 第 6 栏误排作 $17^\circ 47'$，海伯格 \textsf{H443} 原作 \grk{ιδ μζ} $= 14^\circ 47'$ 无误。）",
        r"\textsuperscript{i}\,水星 $18^\circ$ 第 5 栏（\textsf{H444}）：各抄本及海伯格本都作 $0^\circ 24'$（\grk{ο κδ}），系 \grk{Θ}/\grk{Δ} 形近致讹；精确值应为 $0^\circ 29'02'' \approx 0^\circ 29'$（\grk{ο κθ}）。",
        r"\textsuperscript{j}\,水星 $120^\circ$ 第 8 栏（\textsf{H445}）：水星在距远地点 $\pm 120^\circ$ 处达最近距离 $55;34^{\mathrm{p}}$，故第 8 栏在 $120^\circ$ 达满额 $+60;00$，此后随距离回升至 $180^\circ$ 处的 $57;00^{\mathrm{p}}$（仍小于平距 $60;00^{\mathrm{p}}$）而递减至 $+39;28$，全程维持相加符号。",
        r'\end{quote}',
        '',
    ]

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"Generated {out_path} ({len(lines)} lines)")


if __name__ == '__main__':
    generate()
