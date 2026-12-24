#!/usr/bin/env python3
"""使用本目录中的译稿生成独立的英文字母点标版，原稿和原 PDF 不变。

python latin_labels.py                  # 用 XeLaTeX 编译
python latin_labels.py --check          # 只检查字段及版本标记
python latin_labels.py --source 新目录  # 仅导出可编译的 TeX 源码
python latin_labels.py --personal       # 仅生成本地个人研究版，不纳入版本库
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'book'
ENTRY = 'main_public_domain.tex'
OUTPUT = ROOT / 'Ptolemy_Almagest_PublicDomain_LatinLabels.pdf'
FOLDERS = ('figures', 'macros', 'public_chapters',)
EDITION = '英文字母点标版'


def replace_once(s: str, old: str, new: str) -> str:
    if s.count(old) != 1:
        raise ValueError(f'需要重新核对唯一的字段 {old[:60]!r}')
    return s.replace(old, new)


# 只重定义图文共用的标记。gX 和 gXi 都指 Ξ，gCh 才是 Χ。
KEYS = 'A B G D E Z H Th I K L M N X O P R S T U Ph Ch Ps Om'.split()
LATIN = 'ABCDEFGHIKLMNOPQRSTUVWXY'


def patch(name: Path, text: str) -> str:
    if name.stem == 'ptolemy_style':
        pairs = dict(zip(KEYS, LATIN))
        pairs['Xi'] = pairs['X']
        for key, letter in pairs.items():
            lhs = r'\newcommand{\g' + key + '}'
            pat = re.escape(lhs) + r'\{(?:\\mathrm\{[A-Z]\}|\\[A-Z][a-z]+)\}'
            text, n = re.subn(pat, lambda _: lhs + r'{\mathrm{' + letter + '}}', text)
            if n != 1:
                raise ValueError(f'请复核点标 {key}')
    elif name.stem == 'preface_editorial':
        text = replace_once(text, '几何图形顶点一律保留海伯格原典希腊大写字母',
                            '几何图与正文的点标按希腊字母次序改用英文字母，跳过 J')
        text = replace_once(text, r'与重绘 TikZ 矢量原图 100\% 一一对应。',
                            r'例如 \grk{ΖΗΘ} 记作 $\gZ\gH\gTh$。星名、天文量和校勘引文沿用原记法。')
    elif name.stem == 'fig_b05_ch01_01':
        for pole in ('N', 'S'):
            text = replace_once(text, r'\Pi_' + pole, r'\gP_' + pole)
    elif name.stem == 'generated_app_a_observations':
        # 数表内有少数直接排印的标签，未调用点标宏。
        for old, new in [('BΓ', r'$\gB\gG$'), ('ΓM', r'$\gG\gM$'), ('BΔ', r'$\gB\gD$'),
                         ('均轮圆心 Θ', r'均轮圆心 $\gTh$'), ('BΘ', r'$\gB\gTh$'),
                         ('ΘΔ', r'$\gTh\gD$'), ('ZN(ZK=', r'$\gZ\gN$($\gZ\gK$=')]:
            text = replace_once(text, old, new)
    elif name.stem == 'b09_ch01_06':
        # 等距点与水星曲柄两段旁注。保留时角 H、阶符号 O 和天体编号。
        for old, new in [
            ('$Z$', r'$\gZ$'), ('EZ = ZD', r'\gE\gZ = \gZ\gD'),
            ('ED = DZ = ZH', r'\gE\gD = \gD\gZ = \gZ\gH'),
            ('圆心 $H$', r'圆心 $\gH$'), ('x_H, y_H', r'x_{\gH}, y_{\gH}'),
            ('|K - H|', r'|\gK - \gH|'),
        ]:
            text = replace_once(text, old, new)
        text = text.replace('$ZH$', r'$\gZ\gH$')
    elif name.stem == 'b13_ch04b_06':
        text = replace_once(text, r'图中脱漏字母 \grk{Η}', r'图中脱漏字母 \grk{Η}，本版标为 $\gH$')
    elif name.stem == 'README_ISOLATION':
        # 本地说明页中的目录名需按 TeX 排印。
        text = text.replace('`public_chapters/`', r'\texttt{public\_chapters/}')
    return text


def prepare(out: Path, entry: str, folders: tuple[str, ...]) -> None:
    """只读取列出的 TeX 目录，拒绝链接和未识别的扉页。"""
    paths = [SOURCE / entry]
    for folder in folders:
        base = SOURCE / folder
        if base.resolve() != base or not base.is_dir():
            raise FileNotFoundError(base)
        paths.extend(sorted(f for f in base.rglob('*') if f.suffix in ('.tex', '.sty', '.cls')))
    changed = covers = titles = 0
    for source in paths:
        if source.resolve() != source or not source.is_file():
            raise ValueError(source)
        name = source.relative_to(SOURCE)
        original = source.read_text(encoding='utf-8-sig')
        text = patch(name, original)
        if name.as_posix() == entry:
            text = replace_once(text, r'{\normalsize \today\par}',
                                r'{\small\sffamily ' + EDITION + r'\quad\textperiodcentered\quad \today\par}')
            covers += 1
        text, count = re.subn(r'(pdftitle\s*=\s*\{[^{}]+)\}', r'\1 · ' + EDITION + '}', text)
        titles += count
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8', newline='\n') as f:
            f.write(text)
        changed += (text != original)
    if (covers, titles) != (1, 1):
        raise ValueError(f'扉页或标题计数异常 {covers}, {titles}')
    print(f'{entry}  核对 {len(paths)} 个文件，修改 {changed} 个。', flush=True)


def typeset(out: Path, entry: str, dest: Path) -> None:
    if dest.resolve() != dest or dest.is_symlink() or not dest.stem.endswith('_LatinLabels'):
        raise ValueError(dest)
    job = out / Path(entry).stem
    prev = None
    for step in range(1, 6):
        command = ['xelatex', '-no-shell-escape', '-interaction=nonstopmode',
                   '-file-line-error', '-halt-on-error', entry]
        run = subprocess.run(command, cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if run.returncode or not job.with_suffix('.pdf').is_file():
            raise RuntimeError(run.stdout[-2400:].decode('utf-8', 'replace'))
        aux = [p.read_bytes() for p in sorted(out.iterdir()) if p.suffix in ('.aux', '.toc', '.out')]
        print(f'{entry}  第 {step} 遍', flush=True)
        if aux and aux == prev:
            break
        prev = aux
    else:
        raise RuntimeError('交叉引用未稳定')
    log = job.with_suffix('.log').read_text(encoding='utf-8', errors='replace')
    errors = [s for s in log.splitlines() if re.search(
        r'Missing character:|undefined (?:references|citations)|multiply defined labels|'
        r'Rerun to get|Label\(s\) may have changed|LaTeX Error', s, re.I)]
    if errors:
        raise RuntimeError('\n'.join(errors[:8]))
    # 先完成全部校验。在目标目录内原子替换同名的补丁版。
    with tempfile.TemporaryDirectory(prefix='labels-', dir=dest.parent) as tmp:
        if Path(tmp).resolve().parent != dest.parent:
            raise ValueError(tmp)
        scratch = Path(tmp) / dest.name
        shutil.copyfile(job.with_suffix('.pdf'), scratch)
        scratch.replace(dest)
    print(dest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--source', type=Path, metavar='DIR')
    parser.add_argument('--personal', action='store_true')
    args = parser.parse_args()
    entry, dest, folders = ENTRY, OUTPUT, FOLDERS
    if args.personal:
        entry = 'main_complete_personal.tex'
        dest = ROOT / OUTPUT.name.replace('_PublicDomain_', '_Personal_')
        folders += ('copyrighted_chapters',)
    with tempfile.TemporaryDirectory(prefix='latin-labels-', dir=ROOT) as tmp:
        out = Path(tmp)
        if out.resolve().parent != ROOT:
            raise ValueError(out)
        prepare(out, entry, folders)
        if args.source:
            shutil.copytree(out, args.source)
        elif not args.check:
            typeset(out, entry, dest)


if __name__ == '__main__':
    main()
