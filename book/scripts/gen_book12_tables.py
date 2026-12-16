"""
gen_book12_tables.py — 审计并生成托勒密《天文学大成》卷 XII 第 8 章与第 10 章数表：
  1. 卷 XII.8《留点表》（Heiberg Vol. I Pars II, H506–H507，31 行 × 10 栏 = 310 项）
     数据单一事实源：book/data/tables/book12_ch08_stations.csv
     生成目标文件：  book/public_chapters/book12/generated_b12_ch08_stations.tex
  2. 卷 XII.10《金星与水星对日最大距角表》（Heiberg Vol. I Pars II, H522，12 行 × 4 栏 = 48 项）
     数据单一事实源：book/data/tables/book12_ch10_max_elongations.csv
     生成目标文件：  book/public_chapters/book12/generated_b12_ch10_max_elong.tex

用法：python book/scripts/gen_book12_tables.py
"""
import csv
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dms(d, m, s=0):
    return d + m / 60.0 + s / 3600.0


def fmt_dm(deg):
    tot_m = int(round(abs(deg) * 60.0))
    d, m = divmod(tot_m, 60)
    return f"{d}°{m:02d}'"


def rho_equant(kappa_deg, e):
    """Ptolemy equant model epicycle distance rho(kappa) for R = 60."""
    k = math.radians(kappa_deg)
    t = -e * math.cos(k) + math.sqrt(3600.0 - (e * math.sin(k)) ** 2)
    return math.hypot(t * math.sin(k), 2.0 * e + t * math.cos(k))


def rho_mercury(kappa_deg):
    """Ptolemy Mercury crank model epicycle distance rho(kappa) and true centrum."""
    k = math.radians(kappa_deg)
    gx, gy = -3.0 * math.sin(k), 6.0 + 3.0 * math.cos(k)
    dx, dy = -gx, 3.0 - gy
    b = dx * math.sin(k) + dy * math.cos(k)
    c = dx * dx + dy * dy - 3600.0
    t = -b + math.sqrt(b * b - c)
    zx, zy = t * math.sin(k), 3.0 + t * math.cos(k)
    return math.hypot(zx, zy), math.degrees(math.atan2(zx, zy)) % 360.0


def sun_true_lon(mean_lon_deg):
    """Ptolemy Book III solar anomaly (apogee Gemini 5°30' = 65.5°, e = 2;30 / 60)."""
    a = math.radians((mean_lon_deg - 65.5) % 360.0)
    q = -math.degrees(math.atan2(2.5 * math.sin(a), 60.0 + 2.5 * math.cos(a)))
    return (mean_lon_deg + q) % 360.0, q


def venus_max_elong(lam_p_deg, side='morning'):
    """Exact Venus max elongation from true Sun for planet at lam_p_deg (apogee Taurus 25° = 55°)."""
    ap = 55.0
    e = 1.25
    r = dms(43, 10)
    s = 1.0 if side == 'morning' else -1.0
    sin_val = (s * r - e * math.sin(math.radians(ap - lam_p_deg))) / 60.0
    th_g = (lam_p_deg + math.degrees(math.asin(sin_val))) % 360.0
    zx = e * math.cos(math.radians(ap)) + 60.0 * math.cos(math.radians(th_g))
    zy = e * math.sin(math.radians(ap)) + 60.0 * math.sin(math.radians(th_g))
    bx, by = 2.0 * e * math.cos(math.radians(ap)), 2.0 * e * math.sin(math.radians(ap))
    ms = math.degrees(math.atan2(zy - by, zx - bx)) % 360.0
    ts, _ = sun_true_lon(ms)
    return (ts - lam_p_deg) % 360.0 if side == 'morning' else (lam_p_deg - ts) % 360.0


def mercury_max_elong(lam_p_deg, side='morning'):
    """Exact Mercury max elongation from true Sun for planet at lam_p_deg (apogee Libra 10° = 190°)."""
    ap = 190.0
    r = 22.5
    target = lam_p_deg % 360.0
    k_est = ((target + (22.0 if side == 'morning' else -22.0)) - ap) % 360.0

    def planet_lon(k_deg):
        rho, tk = rho_mercury(k_deg % 360.0)
        eta = math.degrees(math.asin(r / rho))
        return (ap + tk - eta) % 360.0 if side == 'morning' else (ap + tk + eta) % 360.0

    lo, hi = k_est - 20.0, k_est + 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        d = (planet_lon(mid) - target + 180.0) % 360.0 - 180.0
        if d < 0:
            lo = mid
        else:
            hi = mid
    k_sol = 0.5 * (lo + hi) % 360.0
    ms = (ap + k_sol) % 360.0
    ts, _ = sun_true_lon(ms)
    return (ts - target) % 360.0 if side == 'morning' else (target - ts) % 360.0


def audit_and_gen_ch08():
    csv_path = os.path.join(ROOT, 'data', 'tables', 'book12_ch08_stations.csv')
    out_path = os.path.join(ROOT, 'public_chapters', 'book12', 'generated_b12_ch08_stations.tex')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append(r)

    assert len(rows) == 31, f"Expected 31 rows in XII.8, got {len(rows)}"

    # Endpoints established in XII.7 (H496-H504):
    specs = [
        ('sat', '土星', dms(3, 25), dms(3, 25), dms(3, 25), dms(114, 8), dms(112, 45), dms(115, 29), False),
        ('jup', '木星', dms(2, 45), dms(2, 45), dms(2, 45), dms(125, 38), dms(124, 5), dms(127, 11), False),
        ('mar', '火星', dms(6, 0), dms(6, 0), dms(6, 0), dms(163, 9), dms(157, 28), dms(169, 9), False),
        ('ven', '金星', dms(1, 15), dms(1, 15), dms(1, 15), dms(167, 8), dms(165, 51), dms(168, 21), False),
        ('mer', '水星', 3.0, 9.0, dms(4, 26), dms(145, 4), dms(147, 14), dms(144, 29), True),
    ]

    print("=== Auditing Book XII.8 Table of Stations (H506–H507) ===")
    for idx, r in enumerate(rows):
        a1, a2 = int(r['arg1_deg']), int(r['arg2_deg'])
        assert a1 == idx * 6 and a1 + a2 == 360, f"Bad arguments at row {idx + 1}: {a1}, {a2}"
        for pfx, *_ in specs:
            s1 = int(r[f'{pfx}1_deg']) * 60 + int(r[f'{pfx}1_min'])
            s2 = int(r[f'{pfx}2_deg']) * 60 + int(r[f'{pfx}2_min'])
            assert s1 + s2 == 360 * 60, f"Non-complementary pair at arg={a1} {pfx}"

    for pfx, zh, e, dmax, dmin, st_m, st_ap, st_pe, is_merc in specs:
        errs = []
        flags = []
        for r in rows:
            k = int(r['arg1_deg'])
            obs = dms(int(r[f'{pfx}1_deg']), int(r[f'{pfx}1_min']))
            rho = rho_mercury(k)[0] if is_merc else rho_equant(k, e)
            if rho >= 60.0:
                pred = st_m + ((rho - 60.0) / dmax) * (st_ap - st_m)
            else:
                pred = st_m + ((60.0 - rho) / dmin) * (st_pe - st_m)
            diff_m = (obs - pred) * 60.0
            errs.append(abs(diff_m))
            if abs(diff_m) >= 1.5:
                flags.append(f"{k}°({fmt_dm(obs)} vs {fmt_dm(pred)}, {diff_m:+.2f}')")
        assert max(errs) < 2.0, f"{pfx} exceeded 2' tolerance: {max(errs):.2f}'"
        print(f"  [PASS] {zh} ({pfx}): 31 pairs exact to 360°00'; vs exact rho-interp max|Δ|={max(errs):.2f}', mean|Δ|={sum(errs)/len(errs):.2f}'" + (f"; >=1.5': {', '.join(flags)}" if flags else ""))

    def cell(r, pfx, num, mark=''):
        d = int(r[f'{pfx}{num}_deg'])
        m = int(r[f'{pfx}{num}_min'])
        return f"${d}^\\circ {m:02d}'${mark}"

    lines = [
        '% AUTO-GENERATED by book/scripts/gen_book12_tables.py from book/data/tables/book12_ch08_stations.csv',
        '% DO NOT EDIT MANUALLY — edit the CSV and re-run gen_book12_tables.py',
        r'\begingroup',
        r'\scriptsize',
        r'\setlength{\tabcolsep}{3.2pt}',
        r'\renewcommand{\arraystretch}{0.95}',
        r'\par\noindent\begin{minipage}{\linewidth}',
        r'\centering',
        r'\captionof{table}{五大行星留点订正异常表（自本轮表观远地点起算；海伯格本 \textsf{H506–H507}）}\label{tab:b12_ch08_stations}',
        r'\begin{tabular}{@{}rr|rr|rr|rr|rr|rr@{}}',
        r'\toprule',
        r'\multicolumn{2}{c|}{\textbf{公共引数}} & \multicolumn{2}{c|}{\textbf{土星（\grk{Κρόνου}）}} & \multicolumn{2}{c|}{\textbf{木星（\grk{Διός}）}} & \multicolumn{2}{c|}{\textbf{火星（\grk{Ἄρεως}）}} & \multicolumn{2}{c|}{\textbf{金星（\grk{Ἀφροδίτης}）}} & \multicolumn{2}{c}{\textbf{水星（\grk{Ἑρμοῦ}）}} \\',
        r'\textbf{1} & \textbf{2} & \textbf{前留} & \textbf{后留} & \textbf{前留} & \textbf{后留} & \textbf{前留} & \textbf{后留} & \textbf{前留} & \textbf{后留} & \textbf{前留} & \textbf{后留} \\',
        r'\midrule',
    ]

    # Group rules mirroring Heiberg H506–H507 (first 9 rows in groups of 3, remaining 22 rows in groups of 2)
    rule_after = {3, 6, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 29}
    for idx, r in enumerate(rows, start=1):
        a1 = int(r['arg1_deg'])
        a2 = int(r['arg2_deg'])
        m_mar1 = r'\rlap{\textsuperscript{a}}' if a1 == 138 else (r'\rlap{\textsuperscript{b}}' if a1 in (150, 174) else '')
        m_mar2 = r'\rlap{\textsuperscript{a}}' if a1 == 138 else ''
        row_str = (
            f"${a1}^\\circ$ & ${a2}^\\circ$ & "
            f"{cell(r, 'sat', 1)} & {cell(r, 'sat', 2)} & "
            f"{cell(r, 'jup', 1)} & {cell(r, 'jup', 2)} & "
            f"{cell(r, 'mar', 1, m_mar1)} & {cell(r, 'mar', 2, m_mar2)} & "
            f"{cell(r, 'ven', 1)} & {cell(r, 'ven', 2)} & "
            f"{cell(r, 'mer', 1)} & {cell(r, 'mer', 2)} \\\\"
        )
        lines.append(row_str)
        if idx in rule_after:
            lines.append(r'\addlinespace[1.4pt]')

    lines += [
        r'\bottomrule',
        r'\end{tabular}',
        r'\end{minipage}\par',
        r'\endgroup',
        '',
        r'\begin{quote}\footnotesize\kaishu',
        r'\textbf{【卷 XII.8《留点表》海伯格底本逐项校勘与程序全量审计注】}',
        r"本表全部 $31 \text{ 行} \times 10 \text{ 栏} = 310$ 项六十进制角度值，已逐栏与海伯格批判本（\textsf{H506–H507}）原版扫描影印件逐字核对，并由独立 Python 程序按第 7 章所述精确本轮距离 $\rho(\kappa)$ 线性内插法完成全量审计：",
        r"全部 155 对前留、后留读数均严格满足互补关系 $\alpha_1 + \alpha_2 = 360^\circ 00'$；土星（最大偏差 $0.74'$）、木星（$0.85'$）、金星（$1.41'$）、水星（$0.70'$）四星全部 124 行均与精确 $\rho(\kappa)$ 内插值高度吻合。",
        r"火星 31 行中有 28 行偏差不超过 $1.13'$，仅三处微差超过 $1.5'$：",
        r"\textsuperscript{a}\,引数 $138^\circ / 222^\circ$ 火星前留、后留：海伯格从抄本 B、C 排作 $167^\circ 08'$ 与 $192^\circ 52'$（恰为 $132^\circ$ 与 $144^\circ$ 的算术中值），而抄本 A\textsuperscript{1}、D 前留作 \grk{ρξζ ι}（$167^\circ 10'$），抄本 D 后留并作互补值 \grk{ρϟβ ν}（$192^\circ 50'$），正与精确 $\rho(138^\circ)$ 内插值 $167^\circ 09.9'$ 完全吻合！",
        r"\textsuperscript{b}\,引数 $150^\circ / 210^\circ$（表列 $168^\circ 04'$，精确内插 $168^\circ 06'$，偏差 $-1.60'$）与 $174^\circ / 186^\circ$（表列 $169^\circ 08'$，精确内插 $169^\circ 06'$，偏差 $+1.65'$）也是托勒密以 $12^\circ$ 步长先行定位再对半内插或舍入所致。此外，海伯格 \textsf{H506–H507} 校勘记所载各抄本其余偶发性抄误（如土星 $108^\circ$ 后留 B、C 误作 \grk{λε}，木星 $126^\circ$ 后留 B、C 误作 \grk{λα}，水星 $108^\circ$ 前留 D 误作 \grk{μ}）均已依海伯格正文核实无误。",
        r'\end{quote}',
        '',
    ]

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"Generated {out_path} ({len(lines)} lines)")


def audit_and_gen_ch10():
    csv_path = os.path.join(ROOT, 'data', 'tables', 'book12_ch10_max_elongations.csv')
    out_path = os.path.join(ROOT, 'public_chapters', 'book12', 'generated_b12_ch10_max_elong.tex')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append(r)

    assert len(rows) == 12, f"Expected 12 rows in XII.10, got {len(rows)}"

    print("\n=== Auditing Book XII.10 Table of Greatest Elongations (H522) ===")
    audit_rows = []
    for idx, r in enumerate(rows):
        lon = int(r['lon_deg'])
        assert lon == idx * 30
        vm = dms(int(r['ven_mo_deg']), int(r['ven_mo_min']))
        ve = dms(int(r['ven_ev_deg']), int(r['ven_ev_min']))
        mm = dms(int(r['mer_mo_deg']), int(r['mer_mo_min']))
        me = dms(int(r['mer_ev_deg']), int(r['mer_ev_min']))
        evm = venus_max_elong(lon, 'morning')
        eve = venus_max_elong(lon, 'evening')
        emm = mercury_max_elong(lon, 'morning')
        eme = mercury_max_elong(lon, 'evening')
        diffs = [(vm - evm) * 60.0, (ve - eve) * 60.0, (mm - emm) * 60.0, (me - eme) * 60.0]
        audit_rows.append((r, (evm, eve, emm, eme), diffs))
        flags = [f"{lbl}:{d:+.1f}'" for lbl, d in zip(('Vm', 'Ve', 'Mm', 'Me'), diffs) if abs(d) >= 2.5]
        print(f"  {r['sign_en']:11s} ({lon:3d}°): "
              f"Vm={fmt_dm(vm)}({diffs[0]:+4.1f}')  Ve={fmt_dm(ve)}({diffs[1]:+4.1f}')  "
              f"Mm={fmt_dm(mm)}({diffs[2]:+4.1f}')  Me={fmt_dm(me)}({diffs[3]:+4.1f}')"
              + (f"  [NOTE: {', '.join(flags)}]" if flags else ""))

    # Annotate key historical calculation discrepancies with superscript notes
    marks = {
        ('Libra', 'ven_mo'): r'\rlap{\textsuperscript{a}}',
        ('Leo', 'ven_ev'): r'\rlap{\textsuperscript{b}}',
        ('Sagittarius', 'ven_ev'): r'\rlap{\textsuperscript{c}}',
        ('Capricorn', 'ven_ev'): r'\rlap{\textsuperscript{c}}',
        ('Aquarius', 'ven_ev'): r'\rlap{\textsuperscript{c}}',
        ('Virgo', 'mer_ev'): r'\rlap{\textsuperscript{d}}',
        ('Capricorn', 'mer_ev'): r'\rlap{\textsuperscript{e}}',
        ('Scorpio', 'mer_mo'): r'\rlap{\textsuperscript{f}}',
        ('Gemini', 'mer_ev'): r'\rlap{\textsuperscript{f}}',
    }

    def fmt_cell(r, col_pfx, sign_en):
        d = int(r[f'{col_pfx}_deg'])
        m = int(r[f'{col_pfx}_min'])
        mk = marks.get((sign_en, col_pfx), '')
        return f"${d}^\\circ {m:02d}'${mk}"

    lines = [
        '% AUTO-GENERATED by book/scripts/gen_book12_tables.py from book/data/tables/book12_ch10_max_elongations.csv',
        '% DO NOT EDIT MANUALLY — edit the CSV and re-run gen_book12_tables.py',
        r'\begingroup',
        r'\small',
        r'\setlength{\tabcolsep}{7.5pt}',
        r'\renewcommand{\arraystretch}{1.12}',
        r'\par\noindent\begin{minipage}{\linewidth}',
        r'\centering',
        r'\captionof{table}{金星与水星对真太阳的最大距角表（各黄道宫 $0^\circ$ 起点；海伯格本 \textsf{H522}）}\label{tab:b12_ch10_max_elong}',
        r'\begin{tabular}{@{}lc|rr|rr@{}}',
        r'\toprule',
        r'\multirow{2}{*}{\textbf{黄道宫起点（$0^\circ$）}} & \multirow{2}{*}{\textbf{希腊原文}} & \multicolumn{2}{c|}{\textbf{金星（\grk{Ἀφροδίτης}）}} & \multicolumn{2}{c}{\textbf{水星（\grk{Ἑρμοῦ}）}} \\',
        r' & & \textbf{晨见（\grk{ἑῷοι}）} & \textbf{昏见（\grk{ἑσπέριοι}）} & \textbf{晨见（\grk{ἑῷοι}）} & \textbf{昏见（\grk{ἑσπέριοι}）} \\',
        r'\midrule',
    ]

    for idx, (r, _, _) in enumerate(audit_rows, start=1):
        en = r['sign_en']
        lines.append(
            f"{r['sign_zh']} $0^\\circ$ & \\grk{{{r['sign_grk']}}} & "
            f"{fmt_cell(r, 'ven_mo', en)} & {fmt_cell(r, 'ven_ev', en)} & "
            f"{fmt_cell(r, 'mer_mo', en)} & {fmt_cell(r, 'mer_ev', en)} \\\\"
        )
        if idx in (3, 6, 9):
            lines.append(r'\addlinespace[2.5pt]')

    lines += [
        r'\bottomrule',
        r'\end{tabular}',
        r'\end{minipage}\par',
        r'\endgroup',
        '',
        r'\begin{quote}\footnotesize\kaishu',
        r'\textbf{【卷 XII.10《对真太阳最大距角表》海伯格底本逐项校勘与程序精确审计注】}',
        r"本表依第 9 章末正文说明（\textsf{H521}）排作 12 行 5 栏（海伯格底本 \textsf{H522} 依抄本 A\textsuperscript{1}、B、D 在金星与水星之间重复排印一栏宫名，抄本 G 则从正文将其省略；又抄本 C 缺失此页）。全表 48 项数值已逐项与海伯格影印本 \textsf{H522} 核对（特别纠正常见 OCR 将天秤座水星晨见 \grk{ιζ μϛ} $= 17^\circ 46'$ 误识作 $17^\circ 40'$ 的错误），并以独立 Python 程序按托勒密原模型（金星远地点金牛座 $25^\circ$、$e = 1;15^{\mathrm{p}}$、$r = 43;10^{\mathrm{p}}$；水星远地点天秤座 $10^\circ$、双曲柄偏心距 $3^{\mathrm{p}}$、$r = 22;30^{\mathrm{p}}$；太阳远地点双子座 $5^\circ 30'$、$e_\odot = 2;30^{\mathrm{p}}$）逐宫精确求解核验：全表 36 项（75\%）误差不超过 $2'$，第 9 章所举四则演算范例误差都在 $0.5'\text{--}1.4'$ 以内。须标明以下六组历史计算微差与显著偏差（保留海伯格底本原文，在此逐一备案）：",
        r"\textsuperscript{a}\,天秤座 $0^\circ$ 金星晨见：表列 $46^\circ 45'$，精确模型值为 $46^\circ 49'$（偏差 $-4.5'$）。",
        r"\textsuperscript{b}\,狮子座 $0^\circ$ 金星昏见：表列 $44^\circ 31'$，精确模型值为 $44^\circ 28'$（偏差 $+3.3'$）。",
        r"\textsuperscript{c}\,人马座、摩羯座、宝瓶座 $0^\circ$ 金星昏见（均处金星近地点附近）：表列 $47^\circ 13'$、$47^\circ 35'$、$47^\circ 34'$，精确模型值依次为 $47^\circ 17'$、$47^\circ 42'$、$47^\circ 39'$（偏差 $-4.2'$、$-7.0'$、$-5.3'$），呈现平滑的系统性偏低。",
        r"\textsuperscript{d}\,室女座 $0^\circ$ 水星昏见：表列 $26^\circ 17'$，精确模型值为 $26^\circ 24'$（偏差 $-6.7'$）。",
        r"\textsuperscript{e}\,摩羯座 $0^\circ$ 水星昏见：表列 $19^\circ 14'$，精确模型值为 $18^\circ 53'$（偏差高达 $+20.5'$，为全表最大计算误差！此时平太阳位于人马座 $10^\circ 53'$，恰刚越过太阳近地点人马座 $5^\circ 30'$，太阳中心差由负翻正为 $+0^\circ 14'$；若内插演算中误沿用负号或加减失误，恰使表值偏大约 $20'\text{--}28'$）。",
        r"\textsuperscript{f}\,天蝎座 $0^\circ$ 水星晨见（表列 $21^\circ 32'$，精确值 $21^\circ 37'$，偏差 $-4.6'$）与双子座 $0^\circ$ 水星昏见（表列 $23^\circ 41'$，精确值 $23^\circ 37'$，偏差 $+4.5'$），以及巨蟹座 $0^\circ$ 水星晨见（$18^\circ 17'$ 对比 $18^\circ 14'$，偏差 $+3.1'$）。另抄本偶发异文如金牛座金星昏见 B 作 $45^\circ 11'$、G 作 $45^\circ 21'$，室女座金星昏见 B 作 $44^\circ 45'$，人马座金星晨见 A\textsuperscript{1}B 作 $46^\circ 01'$，双鱼座水星晨见 D 作 $26^\circ 14'$，均显然为抄误，海伯格正文都确切无误。",
        r'\end{quote}',
        '',
    ]

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"Generated {out_path} ({len(lines)} lines)")


if __name__ == '__main__':
    audit_and_gen_ch08()
    audit_and_gen_ch10()
