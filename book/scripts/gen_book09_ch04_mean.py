"""
gen_book09_ch04_mean.py — 审计并生成托勒密《天文学大成》卷 IX 第 4 章
《五大行星黄经与异常平运动表》（Heiberg Vol. I Pars II, H220–H249）。

数据单一事实源（5 份 CSV，每星 129 行 x 2 栏 = 258 项，五星共 645 行 / 1,290 项七级六十进制数）：
  - book/data/tables/book09_ch04_saturn_mean.csv   (H220–H225)
  - book/data/tables/book09_ch04_jupiter_mean.csv  (H226–H231)
  - book/data/tables/book09_ch04_mars_mean.csv     (H232–H237)
  - book/data/tables/book09_ch04_venus_mean.csv    (H238–H243)
  - book/data/tables/book09_ch04_mercury_mean.csv  (H244–H249)

用法：python book/scripts/gen_book09_ch04_mean.py
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = 360 * (60 ** 6)


def to_u(ds):
    v = 0
    for d in ds:
        v = v * 60 + d
    return v


def parse_sex(s):
    deg_s, frac_s = s.split(';')
    parts = [int(deg_s)] + [int(x) for x in frac_s.split(',')]
    assert len(parts) == 7, f"Expected 7 sexagesimal places, got {parts}"
    return to_u(parts)


D_SUN = to_u([0, 59, 8, 17, 13, 12, 31])

PLANET_META = [
    {
        'slug': 'saturn',
        'zh': '土星',
        'grk': r'\grk{Κρόνος}',
        'h_all': 'H220–H225',
        'h_18': 'H220–H221',
        'h_yh': 'H222–H223',
        'h_md': 'H224–H225',
        'epoch_lon': r"摩羯座 $26^\circ 43'$",
        'epoch_anom': r"$34^\circ 02'$",
        'epoch_apogee': r"天蝎座 $14^\circ 10'$",
        'lon_d': to_u([0, 2, 0, 33, 31, 28, 51]),
        'anom_d': to_u([0, 57, 7, 43, 41, 43, 40]),
        'anom_y': None,
        'hr_lon_mode': 'rhd',
        'hr_anom_mode': 'rhd',
        'hr_desc': '经度与异常小时栏均采“半舍五入” $\\lfloor(h\\cdot D + 11)/24\\rfloor$（精确半份 $12/24$ 舍去，大于半份进一）',
    },
    {
        'slug': 'jupiter',
        'zh': '木星',
        'grk': r'\grk{Ζεύς / Διός}',
        'h_all': 'H226–H231',
        'h_18': 'H226–H227',
        'h_yh': 'H228–H229',
        'h_md': 'H230–H231',
        'epoch_lon': r"天秤座 $4^\circ 41'$",
        'epoch_anom': r"$146^\circ 04'$",
        'epoch_apogee': r"室女座 $2^\circ 09'$",
        'lon_d': to_u([0, 4, 59, 14, 26, 46, 31]),
        'anom_d': to_u([0, 54, 9, 2, 46, 26, 0]),
        'anom_y': None,
        'hr_lon_mode': 'fl',
        'hr_anom_mode': 'fl',
        'hr_desc': '经度小时栏采向下截断 $\\lfloor h\\cdot D/24\\rfloor$；异常日速率恰被 $24$ 整除，24 项全部精确无余',
    },
    {
        'slug': 'mars',
        'zh': '火星',
        'grk': r'\grk{Ἄρης}',
        'h_all': 'H232–H237',
        'h_18': 'H232–H233',
        'h_yh': 'H234–H235',
        'h_md': 'H236–H237',
        'epoch_lon': r"白羊座 $3^\circ 32'$",
        'epoch_anom': r"$327^\circ 13'$",
        'epoch_apogee': r"巨蟹座 $16^\circ 40'$",
        'lon_d': to_u([0, 31, 26, 36, 53, 51, 33]),
        'anom_d': to_u([0, 27, 41, 40, 19, 20, 58]),
        'anom_y': None,
        'hr_lon_mode': 'mars_lon',
        'hr_anom_mode': 'fl',
        'hr_desc': '经度小时栏第 $1,2$ 小时按四舍五入进位（末位 $39, 18$），第 $3\\text{--}24$ 小时改采向下截断 $\\lfloor h\\cdot D/24\\rfloor$；异常小时栏全采向下截断',
    },
    {
        'slug': 'venus',
        'zh': '金星',
        'grk': r'\grk{Ἀφροδίτη}',
        'h_all': 'H238–H243',
        'h_18': 'H238–H239',
        'h_yh': 'H240–H241',
        'h_md': 'H242–H243',
        'epoch_lon': r"双鱼座 $0^\circ 45'$",
        'epoch_anom': r"$71^\circ 07'$",
        'epoch_apogee': r"金牛座 $16^\circ 10'$",
        'lon_d': D_SUN,
        'anom_d': to_u([0, 36, 59, 25, 53, 11, 28]),
        'anom_y': to_u([225, 1, 32, 28, 34, 39, 15]),  # 365 * 0;36,59,25,53,11,27
        'hr_lon_mode': 'fl',
        'hr_anom_mode': 'fl',
        'hr_desc': '经度全表与卷 III.2 太阳平运动表完全相同；小时两栏均采向下截断 $\\lfloor h\\cdot D/24\\rfloor$',
    },
    {
        'slug': 'mercury',
        'zh': '水星',
        'grk': r'\grk{Ἑρμῆς}',
        'h_all': 'H244–H249',
        'h_18': 'H244–H245',
        'h_yh': 'H246–H247',
        'h_md': 'H248–H249',
        'epoch_lon': r"双鱼座 $0^\circ 45'$",
        'epoch_anom': r"$21^\circ 55'$",
        'epoch_apogee': r"天秤座 $1^\circ 10'$",
        'lon_d': D_SUN,
        'anom_d': to_u([3, 6, 24, 6, 59, 35, 50]),
        'anom_y': None,
        'hr_lon_mode': 'fl',
        'hr_anom_mode': 'fl',
        'hr_desc': '经度全表与卷 III.2 太阳平运动表完全相同；小时两栏均采向下截断 $\\lfloor h\\cdot D/24\\rfloor$',
    },
]


def expected_hour(D, h, mode):
    if mode == 'fl':
        return (h * D) // 24
    if mode == 'rhd':
        return (h * D + 11) // 24
    if mode == 'mars_lon':
        if h in (1, 2):
            return (h * D + 12) // 24
        return (h * D) // 24
    raise ValueError(mode)


def audit_planet(meta):
    csv_path = os.path.join(ROOT, 'data', 'tables', f"book09_ch04_{meta['slug']}_mean.csv")
    rows = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rows.append(r)

    assert len(rows) == 129, f"{meta['slug']}: expected 129 rows, got {len(rows)}"

    by_sub = {}
    dl = meta['lon_d']
    da = meta['anom_d']
    yl = (365 * dl) % MOD
    ya = meta['anom_y'] if meta['anom_y'] is not None else (365 * da) % MOD

    for r in rows:
        st = r['subtable']
        by_sub.setdefault(st, []).append(r)
        arg = int(r['arg_val'])
        vl = parse_sex(r['lon'])
        va = parse_sex(r['anom'])
        if st in ('18yr', '1yr'):
            el = (arg * yl) % MOD
            ea = (arg * ya) % MOD
        elif st in ('month', 'day'):
            el = (arg * dl) % MOD
            ea = (arg * da) % MOD
        elif st == 'hour':
            el = expected_hour(dl, arg, meta['hr_lon_mode'])
            ea = expected_hour(da, arg, meta['hr_anom_mode'])
        else:
            raise ValueError(f"Unknown subtable {st}")
        assert vl == el, f"{meta['slug']} {st} {arg} lon mismatch: {vl} != {el}"
        assert va == ea, f"{meta['slug']} {st} {arg} anom mismatch: {va} != {ea}"

    assert len(by_sub['18yr']) == 45
    assert len(by_sub['1yr']) == 18
    assert len(by_sub['hour']) == 24
    assert len(by_sub['month']) == 12
    assert len(by_sub['day']) == 30
    print(f"  [PASS] {meta['zh']} ({meta['slug']}, {meta['h_all']}): 129 rows x 2 cols = 258 entries verified exact to 60^-6 deg.")
    return by_sub


def fmt_row(r, lon_mark='', anom_mark=''):
    return f"{r['arg_label']} & {r['lon']}{lon_mark} & {r['anom']}{anom_mark} \\\\"


def generate():
    out_path = os.path.join(ROOT, 'public_chapters', 'book09', 'generated_b09_ch04_mean.tex')
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    print("=== Auditing Book IX.4 Five Planets Mean Motion Tables (H220–H249) ===")
    all_data = []
    for meta in PLANET_META:
        by_sub = audit_planet(meta)
        all_data.append((meta, by_sub))
    print("ALL 5 PLANETS (645 rows x 2 cols = 1,290 seven-place sexagesimal entries) PASSED 100%!")

    col_hdr = r"\textbf{黄经增量（\grk{μήκους μοῖραι}）} & \textbf{异常增量（\grk{ἀνωμαλίας μοῖραι}）} \\"
    unit_hdr = (
        r" & \scriptsize($\mu^\circ;\alpha',\beta',\gamma',\delta',\varepsilon',\zeta'$)"
        r" & \scriptsize($\mu^\circ;\alpha',\beta',\gamma',\delta',\varepsilon',\zeta'$) \\"
    )

    lines = [
        '% AUTO-GENERATED by book/scripts/gen_book09_ch04_mean.py from book/data/tables/book09_ch04_*_mean.csv',
        '% DO NOT EDIT MANUALLY — edit the CSVs and re-run gen_book09_ch04_mean.py',
    ]

    for p_idx, (meta, by_sub) in enumerate(all_data):
        slug = meta['slug']
        zh = meta['zh']
        grk = meta['grk']
        if p_idx > 0:
            lines.append(r'\newpage')

        lines += [
            f"\\subsection*{{{zh}（{grk}）平运动表（\\textsf{{{meta['h_all']}}}）}}",
            f"\\noindent\\small\\kaishu 【纳波纳萨尔元年托特月初一正午平历元】平黄经：{meta['epoch_lon']}；平异常：{meta['epoch_anom']}；偏心圆远地点：{meta['epoch_apogee']}。\\normalfont\\par\\vspace{{0.25\\baselineskip}}",
            '',
        ]

        # Subtable 1: 18-year periods (45 rows, single clean page)
        lines += [
            r'\begingroup',
            r'\footnotesize',
            r'\setlength{\tabcolsep}{11pt}',
            r'\renewcommand{\arraystretch}{0.91}',
            r'\par\noindent\begin{minipage}{\linewidth}',
            r'\centering',
            f"\\captionof{{table}}{{{zh}平运动表（一）：18 年周期表（历元平黄经{meta['epoch_lon']}，异常 {meta['epoch_anom']}，远地点{meta['epoch_apogee']}；海伯格本 \\textsf{{{meta['h_18']}}}）}}\\label{{tab:b09_ch04_{slug}_18yr}}",
            r'\begin{tabular}{@{}r|rr@{}}',
            r'\toprule',
            r'\textbf{18 年周期} & ' + col_hdr,
            unit_hdr,
            r'\midrule',
        ]
        for i, r in enumerate(by_sub['18yr']):
            lines.append(fmt_row(r))
            if (i + 1) % 3 == 0 and i < 44:
                lines.append(r'\addlinespace[1.0pt]')
        lines += [
            r'\bottomrule',
            r'\end{tabular}',
            r'\end{minipage}\par',
            r'\endgroup',
            '',
            r'\newpage',
        ]

        # Subtable 2: Single years (18) + Hours (24) = 42 rows
        lines += [
            r'\begingroup',
            r'\footnotesize',
            r'\setlength{\tabcolsep}{11pt}',
            r'\renewcommand{\arraystretch}{0.92}',
            r'\par\noindent\begin{minipage}{\linewidth}',
            r'\centering',
            f"\\captionof{{table}}{{{zh}平运动表（二）：单年表（$1\\text{{--}}18$ 埃及年）与小时表（$1\\text{{--}}24$ 分点小时；海伯格本 \\textsf{{{meta['h_yh']}}}）}}\\label{{tab:b09_ch04_{slug}_yr_hr}}",
            r'\begin{tabular}{@{}r|rr@{}}',
            r'\toprule',
            r'\textbf{单年数} & ' + col_hdr,
            unit_hdr,
            r'\midrule',
        ]
        for i, r in enumerate(by_sub['1yr']):
            lm = r'\rlap{\textsuperscript{a}}' if (slug == 'jupiter' and int(r['arg_val']) == 1) else ''
            am = r'\rlap{\textsuperscript{b}}' if (slug == 'venus' and int(r['arg_val']) == 1) else ''
            lines.append(fmt_row(r, lon_mark=lm, anom_mark=am))
            if (i + 1) % 3 == 0 and i < 17:
                lines.append(r'\addlinespace[1.0pt]')
        lines += [
            r'\midrule',
            r'\textbf{小时数} & ' + col_hdr,
            r'\midrule',
        ]
        for i, r in enumerate(by_sub['hour']):
            lm = r'\rlap{\textsuperscript{c}}' if (slug == 'mars' and int(r['arg_val']) == 3) else ''
            am = r'\rlap{\textsuperscript{d}}' if (slug == 'saturn' and int(r['arg_val']) == 4) else ''
            lines.append(fmt_row(r, lon_mark=lm, anom_mark=am))
            if (i + 1) % 3 == 0 and i < 23:
                lines.append(r'\addlinespace[1.0pt]')
        lines += [
            r'\bottomrule',
            r'\end{tabular}',
            r'\end{minipage}\par',
            r'\endgroup',
            '',
            r'\newpage',
        ]

        # Subtable 3: Months (12) + Days (30) = 42 rows
        lines += [
            r'\begingroup',
            r'\footnotesize',
            r'\setlength{\tabcolsep}{11pt}',
            r'\renewcommand{\arraystretch}{0.92}',
            r'\par\noindent\begin{minipage}{\linewidth}',
            r'\centering',
            f"\\captionof{{table}}{{{zh}平运动表（三）：埃及月表（$30\\text{{--}}360$ 日）与单日表（$1\\text{{--}}30$ 日；海伯格本 \\textsf{{{meta['h_md']}}}）}}\\label{{tab:b09_ch04_{slug}_mo_day}}",
            r'\begin{tabular}{@{}r|rr@{}}',
            r'\toprule',
            r'\textbf{埃及月（日）} & ' + col_hdr,
            unit_hdr,
            r'\midrule',
        ]
        for i, r in enumerate(by_sub['month']):
            lines.append(fmt_row(r))
            if (i + 1) % 3 == 0 and i < 11:
                lines.append(r'\addlinespace[1.0pt]')
        lines += [
            r'\midrule',
            r'\textbf{单日数} & ' + col_hdr,
            r'\midrule',
        ]
        for i, r in enumerate(by_sub['day']):
            lines.append(fmt_row(r))
            if (i + 1) % 3 == 0 and i < 29:
                lines.append(r'\addlinespace[1.0pt]')
        lines += [
            r'\bottomrule',
            r'\end{tabular}',
            r'\end{minipage}\par',
            r'\endgroup',
            '',
        ]

    # Comprehensive philological & mathematical collation note at the end of Ch. 4
    lines += [
        r'\newpage',
        r'\begin{quote}\footnotesize\kaishu',
        r'\textbf{【卷 IX.4《五大行星平运动表》海伯格底本逐页校勘与程序全量审计注】}',
        r'以上五组共十五张数表（每星 129 行 $\times$ 2 栏 $= 258$ 项，五星总计 645 行 / 1,290 项七级六十进制数据）已全部由五份独立 CSV 事实源逐项完成精确整数算术审计，并逐页与海伯格 Teubner 标准批判本（Vol.\,I Pars II, \textsf{H220–H249}，特别覆盖电子化文本常遗漏的 \textsf{H236–H245} 十页）原版扫描影印件逐栏复核。',
        r'须说明四项重要校勘与数值特征：',
        r'\textsuperscript{a}\,木星单年表第 1 年黄经（\textsf{H228}）：海伯格表列作精确值 $30;20,22,52,52,58,35^\circ$（末二位 \grk{νη λε}），由此乘 $18$ 恰得 18 年增量 $186;06,51,51,53,34,30^\circ$；而卷 IX.3 正文（\textsf{H219}）误印作 \grk{λη}（$38$，抄本 D 作 \grk{νη}），本表从 \textsf{H228} 精确值。',
        r"\textsuperscript{b}\,金星单年表与 18 年周期表异常（\textsf{H238–H240}）：金星日异常精确比值 $1800^\circ / 2919;40^{\mathrm{d}} = 0;36,59,25,53,11,27,36\dots^\circ$，托勒密在日表、小时表与月表（\textsf{H241–H243}）中四舍五入取末位 $28$（$0;36,59,25,53,11,28^\circ$），但在推算单年表与 18 年周期表时改取截断值末位 $27$，故 1 埃及年异常为 $365 \times 0;36,59,25,53,11,27^\circ = 225;01,32,28,34,39,15^\circ$（较按末位 $28$ 算得的 $225;01,32,28,34,45,20^\circ$ 少 $0;0,0,0,0,6,05^\circ$），18 年增量为 $90;27,44,34,23,46,30^\circ$，全表 63 行均严格一致。此外，海伯格 \textsf{H238} 表头将金星历元黄经误排作 \grk{Ἰχθύων μ\textsuperscript{ο} με}（脱漏零度符 \grk{ο}），实与水星 \textsf{H244} 及太阳表同为双鱼座 $0^\circ 45'$（\grk{μ\textsuperscript{ο} ο με}）。",
        r"\textsuperscript{c}\,火星小时表第 3 小时黄经（\textsf{H235}）：火星黄经小时栏第 1、2 小时按四舍五入进位作末位 $39, 18$，自第 3 小时起改采向下截断 $\lfloor h\cdot D/24\rfloor$（故第 24 小时精确还原日速率末位 $33$）；海伯格 \textsf{H235} 第 3 小时末位印作 \grk{ϛ}（$06$），系失落十位字母 \grk{ν} 的误写，精确截断值应为 \grk{νϛ}（$56$），此处予以校定。",
        r"\textsuperscript{d}\,土星小时表第 4 小时异常（\textsf{H223}）：土星小时表经度与异常两栏均严格遵循“半舍五入”律 $\lfloor(h\cdot D+11)/24\rfloor$（精确半份 $12/24$ 舍去，超过半份进一）；第 4 小时异常余数为 $16/24$，海伯格依进位律印作 \grk{ιζ}（$17$，抄本 A、B、D 作截断值 \grk{ις} $=16$），本表采用海伯格本精确进位值。",
        r"最后，金星与水星平黄经均等于太阳平黄经，海伯格底本在 \textsf{H238–H249} 仍完整重排两星黄经各栏（其中 18 年表第 342、360、378 年的 $\delta'$ 位均准确作 $30, 51, 12$，无卷 III.2 \textsf{H210} 印本的错位），本译本也忠实全录以便检索。",
        r'\end{quote}',
        '',
    ]

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"Generated {out_path} ({len(lines)} lines)")


if __name__ == '__main__':
    generate()
