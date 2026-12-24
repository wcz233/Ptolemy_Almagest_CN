# 托勒密《天文学大成》（*Almagest* 十三卷全本）中文全译注本

> **[翻译路线](ROADMAP.md)**　只据原著逐句直译为现代书面汉语，按原有数学概念转写现代符号。起草、定词和校对都不得查阅或沿用已有中译本及其衍生资料。下文记载现有成书与文件结构。

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

> **Κλαυδίου Πτολεμαίου Μαθηματικὴ Σύνταξις / Syntaxis Mathematica / Almagestum** — Claudius Ptolemaeus（约公元 147–150 年）

## 项目说明

本项目直接立足海伯格古希腊语批判版，完成克劳狄乌斯·托勒密《天文学大成》**全十三卷 146 章**的中文直译、全套 **TikZ 矢量几何/天球/仪器原图**重绘、程序化核验生成的**全套六十进制天文数表与 48 星座 1,028 条全天恒星表**以及四篇公有历史附录。

- **成书 PDF**：[`Ptolemy_Almagest_PublicDomain.pdf`](./Ptolemy_Almagest_PublicDomain.pdf)（共 **461 页**，XeLaTeX 零报错、零未定义引用编译）
- **法理底本（100% 公有领域）**：
  - 主底本：J. L. Heiberg 编 *Claudii Ptolemaei Opera quae exstant omnia*（Vol. I Pars I–II, Teubner, 1898–1903；Vol. II, 1907）古希腊语标准批判本；
  - 参校本：Karl Manitius 德译全二卷（1912–1913）、Abbé Halma 希法对照本（1813–1816）、1538 年巴塞尔希腊文首印本（含赛翁古注）、1515 年威尼斯热拉尔拉丁首印本及 Peters & Knobel 星表校勘本（1915）。
- **收录范围**：
  - 卷 I–II：宇宙论纲要、托勒密定理与圆内弦表、梅涅劳斯球面定理、气候带与升度/夹角数表
  - 卷 III–VI：太阳理论与回归年、月球单/双异常、浑仪与视差仪、地月日距离与视差表、朔望与日月食理论
  - 卷 VII–VIII：岁差论证、全天 48 星座 1,028 条恒星表、银河、天球仪与恒星偕日升落
  - 卷 IX–XIII：五大行星经度模型（等距点、水星双近地点、外行星三冲日迭代反演）、阿波罗尼奥斯留逆行理论、行星黄纬与伏见现象
  - 公共附录：古代天象观测与历法总表、48 星座中西对照总表、赛翁古注关键算例选译与跨版本页码索引
- **版权纯度声明**：本仓库仅收录 100% 公有领域原典自主译文、自主矢量图与公有天文数据 CSV/脚本，已与任何受现代版权保护之参考译注彻底物理隔离。详见 [`ROADMAP.md`](./ROADMAP.md)。

## 目录结构

- `Ptolemy_Almagest_PublicDomain.pdf`：人类公有版十三卷全本 PDF（461 页）
- `book/main_public_domain.tex`：公有全本 XeLaTeX 主入口
- `book/macros/`：排版宏与六十进制/希腊数字宏
- `book/figures/`：全书 TikZ 矢量几何与仪器原图源码
- `book/data/`：全套天文数表、48 星座 1,028 条星表与历史观测 CSV 数据
- `book/scripts/`：数据转 LaTeX 表格自动生成与核验脚本
- `book/public_chapters/`：卷首、全十三卷正文与四篇公共附录源码

## 英文字母点标版

[阅读补丁版 PDF](Ptolemy_Almagest_PublicDomain_LatinLabels.pdf)　·　[生成脚本](latin_labels.py)

几何图、弦与弧的组合标记、黄极下标和观测表中的图形引用按同一顺序转写，ΖΗΘ 对应 FGH。原文引语、星名、星官、中外天文对照、天文量和数表的单位都沿用原版。

在本书仓库根目录运行 `python latin_labels.py`，使用 XeLaTeX 生成独立的补丁版。原稿和原版 PDF 保持不变。`--check` 可单独检查改写，`--source 新目录` 可导出排版用的 TeX 文件。

## 本地编译

进入 `book/` 目录执行两轮 XeLaTeX 编译：

```bash
cd book
xelatex -interaction=nonstopmode main_public_domain.tex
xelatex -interaction=nonstopmode main_public_domain.tex
```

## 许可证

本仓库中的中文译注、LaTeX 源码、TikZ 矢量图及脚本等原创内容采用 [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)（`LicenseRef-MITNC-1.0`）许可协议（历史原典底本仍属公有领域）。
