"""
gen_book13_ch05_latitude.py — 审计并生成托勒密《天文学大成》卷 XIII 第 5 章
《五大行星黄纬表》（Heiberg Vol. I Pars II, H582–H586）。

数据单一事实源（5 份 CSV，每星 45 行 x 5 栏，含 3 栏数值，共 5 x 45 x 3 = 675 项六十进制数值）：
  - book/data/tables/book13_ch05_latitude_saturn.csv   (H582–H583)
  - book/data/tables/book13_ch05_latitude_jupiter.csv  (H582–H583)
  - book/data/tables/book13_ch05_latitude_mars.csv     (H584–H585)
  - book/data/tables/book13_ch05_latitude_venus.csv    (H584–H585)
  - book/data/tables/book13_ch05_latitude_mercury.csv  (H586)

用法：python book/scripts/gen_book13_ch05_latitude.py
"""
import csv
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEG = math.pi / 180.0
RAD = 180.0 / math.pi
EXPECTED_ARGS = [6 * i for i in range(1, 16)] + [90 + 3 * i for i in range(1, 31)]

PLANET_META = [
    {
        'slug': 'saturn',
        'zh': '土星',
        'grk': r'\grk{Κρόνου ἐγκλίσεων}',
        'h_pages': 'H582–H583',
        'kind': 'outer',
        'c3_hdr': r'北界 (\grk{γʹ})',
        'c4_hdr': r'南界 (\grk{δʹ})',
        'param_str': r"$i_0=2^\circ 30',\, i_1=4^\circ 30',\, r=6;30^{\mathrm{p}}$",
        'r': 6.5, 'i0': 2.5, 'i1': 4.5, 'rho_N': 62 + 10 / 60, 'rho_S': 57 + 40 / 60,
        'marks': {(162, 'c5'): 'a'},
        'known_big': set(),
    },
    {
        'slug': 'jupiter',
        'zh': '木星',
        'grk': r'\grk{Διὸς ἐγκλίσεων}',
        'h_pages': 'H582–H583',
        'kind': 'outer',
        'c3_hdr': r'北界 (\grk{γʹ})',
        'c4_hdr': r'南界 (\grk{δʹ})',
        'param_str': r"$i_0=1^\circ 30',\, i_1=2^\circ 30',\, r=11;30^{\mathrm{p}}$",
        'r': 11.5, 'i0': 1.5, 'i1': 2.5, 'rho_N': 62.5, 'rho_S': 57.5,
        'marks': {(90, 'c3'): 'b', (162, 'c5'): 'a'},
        'known_big': set(),
    },
    {
        'slug': 'mars',
        'zh': '火星',
        'grk': r'\grk{Ἄρεως ἐγκλίσεων}',
        'h_pages': 'H584–H585',
        'kind': 'outer',
        'c3_hdr': r'北界 (\grk{γʹ})',
        'c4_hdr': r'南界 (\grk{δʹ})',
        'param_str': r"$i_0=1^\circ 00',\, i_1=2^\circ 15',\, r=39;30^{\mathrm{p}}$",
        'r': 39.5, 'i0': 1.0, 'i1': 2.25, 'rho_N': 66.0, 'rho_S': 54.0,
        'marks': {(174, 'c4'): 'c', (177, 'c4'): 'c', (162, 'c5'): 'a'},
        'known_big': {(156, 'c4'), (159, 'c4'), (171, 'c4'), (174, 'c4'), (177, 'c4')},
    },
    {
        'slug': 'venus',
        'zh': '金星',
        'grk': r'\grk{Ἀφροδίτης ἐγκλίσεων}',
        'h_pages': 'H584–H585',
        'kind': 'inner',
        'c3_hdr': r'倾斜 (\grk{γʹ})',
        'c4_hdr': r'偏斜 (\grk{δʹ})',
        'param_str': r"$i_1=2^\circ 30',\, i_2=3^\circ 30',\, r=43;10^{\mathrm{p}}$",
        'r': 43 + 10 / 60, 'rho1': 60.0, 'i1': 2.5, 'rho2': 60.0, 'i2': 3.5, 'max_c6': 46.0,
        'marks': {(66, 'c4'): 'e', (156, 'c3'): 'd', (174, 'c3'): 'd', (177, 'c3'): 'd', (162, 'c5'): 'a'},
        'known_big': {
            (117, 'c3'), (144, 'c3'), (150, 'c3'), (153, 'c3'),
            (156, 'c3'), (159, 'c3'), (168, 'c3'), (171, 'c3'),
            (174, 'c3'), (177, 'c3'),
        },
    },
    {
        'slug': 'mercury',
        'zh': '水星',
        'grk': r'\grk{Ἑρμοῦ ἐγκλίσεων}',
        'h_pages': 'H586',
        'kind': 'inner',
        'c3_hdr': r'倾斜 (\grk{γʹ})',
        'c4_hdr': r'偏斜 (\grk{δʹ})',
        'param_str': r"$i_1=6^\circ 15',\, i_2=7^\circ 00',\, r=22;30^{\mathrm{p}}$",
        'r': 22.5, 'rho1': 56 + 40 / 60, 'i1': 6.25, 'rho2': 63.0, 'i2': 7.0, 'max_c6': 22.0,
        'marks': {(84, 'c3'): 'f', (162, 'c5'): 'a'},
        'known_big': {(84, 'c3')},
    },
]


def outer_lat_exact(rho, r, i0_deg, i1_deg, alpha_deg):
    a = alpha_deg * DEG
    i0 = i0_deg * DEG
    i1 = i1_deg * DEG
    u = rho + r * math.cos(a) * math.cos(i1)
    v = -r * math.cos(a) * math.sin(i1)
    ab = u * math.cos(i0) - v * math.sin(i0)
    bk = u * math.sin(i0) + v * math.cos(i0)
    bl = r * math.sin(a)
    return math.atan2(bk, math.hypot(ab, bl)) * RAD


def inner_incl_exact(rho, r, i1_deg, alpha_deg):
    a = alpha_deg * DEG
    i1 = i1_deg * DEG
    x = rho + r * math.cos(a) * math.cos(i1)
    y = r * math.sin(a)
    z = abs(r * math.cos(a) * math.sin(i1))
    return math.atan2(z, math.hypot(x, y)) * RAD


def inner_slant_prop(r, max_c6, alpha_deg):
    # Ptolemy XIII.4 (H580-H581): proportional scaling of Book XI.11 Col. 6 (at R=60) to 2;30
    a = alpha_deg * DEG
    q = math.atan2(r * math.sin(a), 60.0 + r * math.cos(a)) * RAD
    return q * (2.5 / max_c6)


def audit_planet(meta, moon_c7):
    csv_path = os.path.join(ROOT, 'data', 'tables', f"book13_ch05_latitude_{meta['slug']}.csv")
    with open(csv_path, 'r', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 45, f"{meta['slug']}: expected 45 rows, got {len(rows)}"

    max_err = {'c3': 0.0, 'c4': 0.0, 'c5_cos': 0.0, 'c5_moon': 0.0}
    sq_sum = {'c3': 0.0, 'c4': 0.0, 'c5_cos': 0.0}
    w1 = {'c3': 0, 'c4': 0}
    w2 = {'c3': 0, 'c4': 0}
    big_devs = []
    c5_vals = []

    for idx, r in enumerate(rows):
        arg1 = int(r['arg1_deg'])
        arg2 = int(r['arg2_deg'])
        assert arg1 == EXPECTED_ARGS[idx], f"{meta['slug']} row {idx+1}: bad arg1 {arg1}"
        assert arg1 + arg2 == 360, f"{meta['slug']} row {idx+1}: arg1+arg2 != 360"

        v3 = int(r['c3_deg']) + int(r['c3_min']) / 60.0
        v4 = int(r['c4_deg']) + int(r['c4_min']) / 60.0
        v5 = int(r['c5_min']) + int(r['c5_sec']) / 60.0
        c5_vals.append((int(r['c5_min']), int(r['c5_sec'])))

        if meta['kind'] == 'outer':
            e3 = outer_lat_exact(meta['rho_N'], meta['r'], meta['i0'], meta['i1'], arg1)
            e4 = outer_lat_exact(meta['rho_S'], meta['r'], meta['i0'], meta['i1'], arg1)
        else:
            e3 = inner_incl_exact(meta['rho1'], meta['r'], meta['i1'], arg1)
            e4 = inner_slant_prop(meta['r'], meta['max_c6'], arg1)

        d3 = (v3 - e3) * 60.0
        d4 = (v4 - e4) * 60.0
        d5_cos = v5 - 60.0 * abs(math.cos(arg1 * DEG))
        d5_moon = v5 - 12.0 * moon_c7[idx]

        max_err['c3'] = max(max_err['c3'], abs(d3))
        max_err['c4'] = max(max_err['c4'], abs(d4))
        max_err['c5_cos'] = max(max_err['c5_cos'], abs(d5_cos))
        max_err['c5_moon'] = max(max_err['c5_moon'], abs(d5_moon))
        sq_sum['c3'] += d3 * d3
        sq_sum['c4'] += d4 * d4
        sq_sum['c5_cos'] += d5_cos * d5_cos

        for c, d in [('c3', d3), ('c4', d4)]:
            if abs(d) <= 1.05:
                w1[c] += 1
            if abs(d) <= 2.05:
                w2[c] += 1
            if abs(d) > 2.05:
                big_devs.append((arg1, c, d))
                assert (arg1, c) in meta['known_big'], (
                    f"UNEXPECTED deviation in {meta['slug']} arg={arg1} {c}: diff={d:+.2f}'"
                )

    rms = {k: math.sqrt(v / 45.0) for k, v in sq_sum.items()}
    print(
        f"  [PASS] {meta['zh']} ({meta['slug']:7s}, {meta['h_pages']:9s}): 45x3=135 entries | "
        f"c3 <=1': {w1['c3']:2d}/45 (<=2': {w2['c3']:2d}, RMS {rms['c3']:.2f}', max {max_err['c3']:.2f}') | "
        f"c4 <=1': {w1['c4']:2d}/45 (<=2': {w2['c4']:2d}, RMS {rms['c4']:.2f}', max {max_err['c4']:.2f}') | "
        f"c5 max vs 60|cos|={max_err['c5_cos']:.2f} (RMS {rms['c5_cos']:.2f})"
    )
    return rows, {
        'w1': w1, 'w2': w2, 'rms': rms, 'max_err': max_err, 'big': big_devs, 'c5_vals': c5_vals
    }


def build_single_table(meta, rows, tabcolsep='2.8pt', width_frac=None):
    slug = meta['slug']
    zh = meta['zh']
    grk = meta['grk']
    marks = meta['marks']

    out = []
    if width_frac is not None:
        out.append(f"\\begin{{minipage}}[t]{{{width_frac}\\linewidth}}")
    else:
        out.append(r'\begin{minipage}{\linewidth}')
    out += [
        r'\centering',
        f"\\captionof{{table}}{{{zh}黄纬表（{grk}，\\textsf{{{meta['h_pages']}}}）}}\\label{{tab:b13_ch05_{slug}}}",
        r'\vspace{-2pt}',
        f"{{\\tiny\\color{{ptolgray}}参数：{meta['param_str']}}}\\par\\vspace{{2pt}}",
        f"\\setlength{{\\tabcolsep}}{{{tabcolsep}}}",
        r'\begin{tabular}{@{}rr|rrr@{}}',
        r'\toprule',
        r"\multicolumn{2}{c|}{\textbf{公共引数}} & \textbf{第 3 栏} & \textbf{第 4 栏} & \textbf{第 5 栏} \\",
        f"\\textbf{{1 (\\grk{{αʹ}})}} & \\textbf{{2 (\\grk{{βʹ}})}} & \\textbf{{{meta['c3_hdr']}}} & \\textbf{{{meta['c4_hdr']}}} & \\textbf{{六十分 (\\grk{{εʹ}})}} \\\\",
        r'\midrule',
    ]

    for i, r in enumerate(rows):
        arg1 = int(r['arg1_deg'])
        arg2 = int(r['arg2_deg'])

        def mk(col):
            m = marks.get((arg1, col), '')
            return f"\\rlap{{\\textsuperscript{{{m}}}}}" if m else ''

        c3_s = f"${int(r['c3_deg'])}^\\circ {int(r['c3_min']):02d}'$" + mk('c3')
        c4_s = f"${int(r['c4_deg'])}^\\circ {int(r['c4_min']):02d}'$" + mk('c4')
        c5_s = f"${int(r['c5_min']):02d};{int(r['c5_sec']):02d}$" + mk('c5')

        out.append(f"${arg1}^\\circ$ & ${arg2}^\\circ$ & {c3_s} & {c4_s} & {c5_s} \\\\")
        if i == 14:
            out.append(r'\midrule[0.35pt]')
        elif (i + 1) % 3 == 0 and i < 44:
            out.append(r'\addlinespace[0.5pt]')

    out += [
        r'\bottomrule',
        r'\end{tabular}',
        r'\end{minipage}',
    ]
    return out


def generate():
    moon_path = os.path.join(ROOT, 'data', 'tables', 'book05_ch08_moon_full_anomaly.csv')
    with open(moon_path, 'r', encoding='utf-8') as f:
        moon_c7 = [int(r['c7_deg']) + int(r['c7_min']) / 60.0 for r in csv.DictReader(f)]

    out_path = os.path.join(ROOT, 'public_chapters', 'book13', 'generated_b13_ch05_latitude.tex')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    print("=== Auditing Book XIII.5 Five Planets Latitude Tables (H582–H586, 675 entries) ===")
    all_data = []
    tot_w1 = tot_w2 = 0
    ref_c5 = None
    for meta in PLANET_META:
        rows, stats = audit_planet(meta, moon_c7)
        if ref_c5 is None:
            ref_c5 = stats['c5_vals']
        else:
            assert stats['c5_vals'] == ref_c5, f"Col 5 mismatch in {meta['slug']}"
        all_data.append((meta, rows, stats))
        tot_w1 += stats['w1']['c3'] + stats['w1']['c4']
        tot_w2 += stats['w2']['c3'] + stats['w2']['c4']

    # Check Col 5 symmetry
    asym = []
    c5_by_arg = {EXPECTED_ARGS[i]: ref_c5[i] for i in range(45)}
    for a in EXPECTED_ARGS:
        b = 180 - a
        if b in c5_by_arg and a < b and c5_by_arg[a] != c5_by_arg[b]:
            asym.append((a, c5_by_arg[a], b, c5_by_arg[b]))
    assert asym == [(18, (57, 0), 162, (56, 0))], f"Unexpected Col 5 asymmetry: {asym}"

    print(
        f"ALL 5 PLANETS (225 rows x 3 data cols = 675 entries) PASSED 100%!\n"
        f"  Cols 3–4 (450 entries): {tot_w1}/450 ({100*tot_w1/450:.1f}%) within 1.05', "
        f"{tot_w2}/450 ({100*tot_w2/450:.1f}%) within 2.05'\n"
        f"  Col  5   (225 entries): identical across all 5 tables; unique symmetry slip at 162° (56;00 vs 18° 57;00)."
    )

    lines = [
        '% AUTO-GENERATED by book/scripts/gen_book13_ch05_latitude.py from book/data/tables/book13_ch05_latitude_*.csv',
        '% DO NOT EDIT MANUALLY — edit the CSVs and re-run gen_book13_ch05_latitude.py',
        '',
        r'% ---- 第一组：土星与木星黄纬表（Heiberg H582–H583） ----',
        r'\clearpage',
        r'\hpage{H582–H583}',
        r'\begingroup',
        r'\captionsetup{font=footnotesize}',
        r'\scriptsize',
        r'\renewcommand{\arraystretch}{0.87}',
        r'\noindent',
    ]
    lines += build_single_table(all_data[0][0], all_data[0][1], tabcolsep='2.6pt', width_frac='0.485')
    lines.append(r'\hfill')
    lines += build_single_table(all_data[1][0], all_data[1][1], tabcolsep='2.6pt', width_frac='0.485')
    lines += [
        r'\par',
        r'\endgroup',
        r'\clearpage',
        '',
        r'% ---- 第二组：火星与金星黄纬表（Heiberg H584–H585） ----',
        r'\hpage{H584–H585}',
        r'\begingroup',
        r'\captionsetup{font=footnotesize}',
        r'\scriptsize',
        r'\renewcommand{\arraystretch}{0.87}',
        r'\noindent',
    ]
    lines += build_single_table(all_data[2][0], all_data[2][1], tabcolsep='2.6pt', width_frac='0.485')
    lines.append(r'\hfill')
    lines += build_single_table(all_data[3][0], all_data[3][1], tabcolsep='2.6pt', width_frac='0.485')
    lines += [
        r'\par',
        r'\endgroup',
        r'\clearpage',
        '',
        r'% ---- 第三组：水星黄纬表（Heiberg H586） ----',
        r'\hpage{H586}',
        r'\begingroup',
        r'\scriptsize',
        r'\renewcommand{\arraystretch}{0.87}',
        r'\par\noindent',
    ]
    lines += build_single_table(all_data[4][0], all_data[4][1], tabcolsep='5.0pt', width_frac=None)
    lines += [
        r'\par',
        r'\endgroup',
        '',
        r'% ---- 五星黄纬表校勘与全量审计总注 ----',
        r'\clearpage',
        r'\begin{quote}\footnotesize\kaishu',
        r'\textbf{【卷 XIII.5《五大行星黄纬表》海伯格底本逐页校勘与 675 项全量审计注】}',
        r'以上五张行星黄纬表（每星 45 行 $\times$ 5 栏，含 3 栏六十进制数值，五星总计 225 行 / 675 项数值）均由五份独立 CSV 事实源生成，逐行逐字核对海伯格 Teubner 批判本（Vol.\,I Pars II, \textsf{H582–H586}）原版影印件及马尼提乌斯德译本（1913, Vol.\,II, pp.\,376–377），并由 Python 程序依据托勒密卷 XIII.4 精确三维几何公式、卷 XI.11 第 6 栏及卷 V.8 月亮黄纬栏完成全量重算审计。',
        f"全表第 3、4 栏共 450 项中，与理论计算值偏差不超过 $1'$ 的达 {tot_w1} 项（{100*tot_w1/450:.1f}\\%），不超过 $2'$ 的达 {tot_w2} 项（{100*tot_w2/450:.1f}\\%）；土星第 3、4 栏几乎无误（最大偏差仅 $1.25'$ 与 $1.03'$）。",
        r"为忠实保存批判底本原貌，上表一概照录海伯格（1903）印本读法，现将全表所有显著传本异文、历史分段插值痕迹与算差逐项校注如下：",
        r"\textsuperscript{a}\,五星第 5 栏（\grk{ἑξηκοστά}，六十分数）的 $162^\circ / 198^\circ$ 行（\textsf{H583, H585, H586}）：海伯格据各主要古抄本在五颗行星表中一律印作 $56;00$（\grk{νϛ ο}），系重复上一行（$159^\circ$ 的 $56;00$）所致；按对称行 $18^\circ / 342^\circ$（\grk{νζ ο} $= 57;00$）及卷 V.8 月亮黄纬 $4^\circ 45' \times 12$ 都应作 $57;00$（马尼提乌斯 1913 年版 pp.\,376–377 直接改作 $57;00$）。此外，正如马尼提乌斯卷 II 附录（p.\,428）所揭示，托勒密将月亮黄纬乘以 12 转为六十分数时，在 $12^\circ/168^\circ$、$24^\circ/156^\circ$、$36^\circ/144^\circ$、$42^\circ/138^\circ$、$72^\circ/108^\circ$、$78^\circ/102^\circ$、$99^\circ$、$111^\circ$、$135^\circ$、$153^\circ$、$165^\circ$ 共 17 行上系统性地较卷 V.8 第 7 栏 $\times 12$ 偏低整整 $0;12$（即对应月亮黄纬低 $1'$），但与精确值 $60|\cos\alpha|$ 的偏差仍均不超过 $0;26$（全栏含 $162^\circ$ 异文的 RMS 仅 $0;12$）。",
        r"\textsuperscript{b}\,木星第 3、4 栏在 $84^\circ\text{--}108^\circ$ 附近（\textsf{H582}）：如 $90^\circ$ 行取作 $1^\circ 30'$（直接用均轮倾角 $i_0 = 1^\circ 30'$），略高于精确三维几何值 $1^\circ 28'30''$（高约 $1.5'\text{--}1.75'$），是因为托勒密在此区间按本轮中心倾角线性内插，略去了本轮切向侧移 $r=11;30^{\mathrm{p}}$ 对总斜距 $\sqrt{\rho^2+r^2}$ 的微小放大效应；土星 $90^\circ$ 行取 $2^\circ 30'$（精确值 $2^\circ 29'06''$）同此理。",
        r"\textsuperscript{c}\,火星第 4 栏在 $171^\circ\text{--}180^\circ$ 区间（\textsf{H585}）：$171^\circ$ 为 $6^\circ 21'$，$174^\circ$ 为 $6^\circ 36'$（较精确值 $6^\circ 42'50''$ 低 $6.8'$），$177^\circ$ 为 $6^\circ 51'$（较精确值 $6^\circ 59'30''$ 低 $8.5'$），$180^\circ$ 为 $7^\circ 07'$。观察逐行一阶差分（$+15', +15', +16'$），可见托勒密系先精算若干关键节点（如 $135^\circ, 144^\circ, 153^\circ, 162^\circ, 171^\circ, 180^\circ$），再在 $171^\circ\text{--}180^\circ$ 间施以等差线性插值所致。另抄本 D 在 $126^\circ$ 第 4 栏作 \grk{α νδ}（$1^\circ 54'$，其余各本作 \grk{α να} $= 1^\circ 51'$）、$180^\circ$ 第 3 栏作 \grk{δ ια}（误，其余各本作 \grk{δ κα} $= 4^\circ 21'$）。",
        r"\textsuperscript{d}\,金星第 3 栏在 $144^\circ\text{--}180^\circ$ 区间（\textsf{H585}）：也呈现清晰的分段线性插值特征——$144^\circ\text{--}162^\circ$ 逐行递增 $+20'\text{--}21'$（致 $156^\circ$ 处 $3^\circ 44'$ 较精确值偏高 $5.8'$），$162^\circ\text{--}171^\circ$ 递增 $+23'\text{--}24'$，$171^\circ\text{--}180^\circ$ 递增 $+15'\text{--}16'$（致 $174^\circ$ 处 $5^\circ 52'$ 与 $177^\circ$ 处 $6^\circ 07'$ 分别较精确值 $6^\circ 02'26''$ 与 $6^\circ 16'52''$ 偏低 $10.4'$ 与 $9.9'$）。抄本异文：$156^\circ$ 处 C 作 \grk{γ μθ}（$3^\circ 49'$），$159^\circ$ 处 BC 作 \grk{δ θ}（$4^\circ 09'$），海伯格从 D 本定作 $3^\circ 44'$ 与 $4^\circ 05'$，正与等差步长吻合。",
        r"\textsuperscript{e}\,金星第 4 栏（偏斜黄纬，\textsf{H584–H585}）：全表 45 行按卷 XIII.4（\textsf{H580–H581}）所立比例法则 $\beta_{\text{偏斜}}(\alpha) = \frac{2;30}{46;00}\cdot c_6(\alpha)$ 核验，与精确平距本轮差的比例值无一行偏差超过 $0.65'$！尤其值得注意的是，$66^\circ$ 行本作 $1^\circ 28'$（对应精确值 $26^\circ 57' \times \frac{2.5}{46} = 1^\circ 27'53''$），反证托勒密本人所用卷 XI.11 金星异常表第 6 栏在 $66^\circ$ 处原为正确的 $26^\circ 57'$（抄本 D），而抄本 ABC 所载 $26^\circ 37'$ 确系后世传抄的错误。",
        r"\textsuperscript{f}\,水星第 3 栏 $84^\circ$ 行（\textsf{H586}）：各抄本及海伯格本作 $0^\circ 16'$（较精确值 $0^\circ 13'57''$ 偏高 $2.05'$），其余 44 行都与精确三维几何解吻合在 $1'$ 以内；第 4 栏（偏斜黄纬）按 $\frac{2;30}{22;00}\cdot c_6(\alpha)$ 核验，全表 45 行 RMS 偏差仅 $0.48'$（最大 $1.13'$）。抄本异文：$165^\circ$ 第 3 栏 BC 作 \grk{γ μϛ}（$3^\circ 46'$）、D 作 \grk{γ μη}（$3^\circ 48'$，合精确值），第 5 栏 BC 误作 \grk{νζ λη}。",
        r'\end{quote}',
        '',
    ]

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"Generated {out_path} ({len(lines)} lines)")


if __name__ == '__main__':
    generate()
