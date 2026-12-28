# 资产复用与校验说明

本参展补充模块直接合入官方品牌库，复用以下主库公共资产与规范，不再维护重复副本：

- 公共与品牌规范：`references/common/`、`references/brands/mingdao.md`、`references/materials/print/`（以主库最新版为准；参展放大组合标仅固化于参展版面模板，不改动 `references/common/logo.md`）。
- 官方 Logo：`assets/common/logos/mingdao.svg`、`assets/common/logos/子产品 logo/明道云&HAP.svg`、`明道云&HAP_dark.svg`。
- 通用图标与校验器：`assets/common/icons/material-symbols/` 与 `scripts/common/material_symbols.py`（双轨校验器）。
- 备用中文字体：`assets/common/fonts/nocoly/NotoSansSC-VF.ttf`（仅在无苹方 `PingFang SC` 或显式传 `--source-han` 时，由 `fontTools.varLib.instancer` 动态实例化 400/700 字重至系统临时目录；不再随库携带静态思源黑体 `SourceHanSansCN-{Regular,Bold}.otf`）。

`assets/exhibition/brand-rules.json` 记录各参考文档与官方资产的路径及快照 Git blob 哈希。`scripts/exhibition/brand.py` 在每次生成时强校验 3 枚官方 Logo 的 Git blob 与 `NotoSansSC-VF.ttf` 的 SHA-256（对齐 `assets/common/fonts/nocoly/SOURCE.json`），并核验全部引用规范文件存在且非空，同时在 `audit.json` 记录当前 blob 与快照匹配状态（不阻断主库后续正常文档演进）。

官方产品三折页 PDF 与展览展示规范 HTML 原件存放在 `assets/exhibition/originals/`，指纹登记在 `assets/exhibition/sources.json`。
