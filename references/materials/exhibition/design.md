# 国内参展模板

先看物料用途和可见区。主张优先，去掉无功能的装饰、重复解释和未经批准的入口。仅使用主库 `assets/common/logos/` 下的官方组合标，按源 SVG 的真实宽高比缩放，保留标志高度四分之一的安全距离。屏幕墨蓝 #082C5E，印刷 C91 M53 Y0 K63。

## 参展组合标（版面模板固化值）

左上标志须兼顾远距识别和主标题层级。先看整幅，再以目标距离试印。展板按高度分档，楣板约占 19%，易拉宝约占 25%。下表各放大组合标尺寸**仅作为对应参展版面模板固化参数，不作为跨物料通用标准**；主库公共规范 [logo.md](../../common/logo.md) 的通用公式与原始 SVG 保持不变。`grid.standard_logo_px` 记录通用计算，`grid.logo_px` 记录对应参展模板实排。

|物料|通用计算|模板固化值|
|---|---|---|
|2 米宽硬板或喷绘|48 px / 256 mm|2.3、2.4 米高为 80 px / 约 426.7 mm，3 米高为 88 px / 约 469.3 mm|
|标准易拉宝|112 px / 112 mm|200 px / 200 mm，其他宽度取约 25% 并就近对齐 8 px|
|A5 产品与伙伴展示桌牌|88 px / 22 mm|顶部居中，192 px / 48 mm，约为含静区码宽的 60%|
|A4 扫码登记桌牌|112 px / 28 mm|反白组合标 272 px / 68 mm，与 A5 展示桌牌占宽一致|
|产品与伙伴会刊广告|160 px / 30 mm|居中组合标 256 px / 48 mm，两种成品高度共用|
|产品与伙伴竖版贴面 800 × 900 mm|160 px / 118.5 mm|顶部反白标居中，272 px / 201.5 mm，占版宽约 25.2%。横版和咨询台沿用原尺寸|
|3 米宽楣板|160 px|208 px / 约 577.8 mm|

展板、喷绘和易拉宝的主张反转区下缘距说明约 0.38 个标题字号，按 8 px 取整且不少于 16 px。标准展板为 16 px，两款标准易拉宝均为 32 px。易拉宝说明两行字框留 16 px（产品行距 54 px、伙伴 52 px）。375 px 画布的展板与背景板说明字框沿用 8 px，剩余留白留给可见区，禁止拉开两行填满版面。

## 文案和原始版本
- 官方第 1 版 [01 展览展示规范](../../../assets/exhibition/originals/HAP13-Exhibition-Spec.html#kv) 第 01 节标为“固定，不改写”。主视觉副标题为“让 AI 开发的应用运行在安全可靠的底座上”。展板和背景板按原文断行，产品易拉宝沿用主视觉。原规范没有单列易拉宝。通用规格中 2 m 拉网展架标宽 256 mm，本模板按参展版面固化加大值，不改变跨物料通用公式。
- [官网首页](https://www.mingdao.com/)与 02 产品三折页封面使用“让 AI 写的软件，跑在安全可靠的底座上。”，[产品介绍](https://www.mingdao.com/landing/intro/)首屏同文无句号。现用于产品会刊广告，不自行替换展览规范的固定文案。
- 伙伴易拉宝与广告沿用核准的明道云伙伴计划参展文案：“帮伙伴高质量交付企业数字化项目 / 打造面向细分市场的解决方案”。仅保留已审定的断行与标点处理。

## 分物料排版
1. 展板和背景板仅做竖版产品宣传。375 px 宽的六列网格，满版墨蓝，左上反白标，右上留空。主张第二行反转。硬板默认 300 dpi、零出血，裱框 3–5 mm。喷绘背景 72 dpi、单侧出血 30 mm。保留展台遮挡或屏幕避让，冲突时退回核对。
2. 易拉宝以 800 × 2000 mm 为基准。夹持区底部至少 100 mm，按供应商模板复核。150–200 dpi。统一墨蓝、无码，无扫码引导。产品版右上留白，伙伴版右上放计划名并与左侧标志垂直居中。居中两行文字去掉断行尾逗号，句内有标点时保留。
3. [会刊单面广告与直接取用的产品三折页](catalog.md) 分开处理。居中标志沿用广告模板，官方产品三折页原件不做标志、排版或标点改动。
4. 小物料。互动桌牌 A4 竖版仅保留贴面中的扫码提示与组合标。无活动登记地址时预留 141.5 mm 方形贴码位。指定地址须来自活动负责人。1 米码体至少 125 mm，单边静区按 12/182 公式，不重复加白框。产品展示码指向 https://www.mingdao.com/landing/intro/ ，伙伴展示码沿用 https://www.mingdao.com ，不得宣称直接登记。A5 展示桌牌按 450 mm，手持品按 200–220 mm 近读校验。B1 横贴面左码右文，B2 竖贴面上码下文。A 咨询台只放组合标和主张，楣板用确认的展位号。

## 执行入口与字体策略

以品牌库根目录为当前目录，使用 Python 3.11–3.13（详见 [inputs.md](inputs.md) 与 [qa.md](qa.md)）：

- 首次建环境并冒烟：`python -B scripts/exhibition/setup.py <新环境目录> --smoke <新自检目录>`
- 单件生成：`python -B scripts/exhibition/make.py examples/exhibition/<示例>.json <新输出目录>`（强测备用字体可选 `--source-han`）
- 全量复测：`python -B scripts/exhibition/samples.py <新目录>`（可加 `--source-han`）
- 专项回归：`python -B scripts/exhibition/regression.py`（可加 `--source-han`）
- 交印打包：`python -B scripts/exhibition/press.py <单件输出目录> <新印刷包.zip>`
- 字体查找与回退：优先探测 macOS `PingFang.ttc`（含 `/System/Library/Fonts/`、`/System/Library/Fonts/Supplemental/` 及新版 `/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*.asset/AssetData/PingFang.ttc`）；无苹方或显式指定 `--source-han` / `"source_han": true` 时，通过 `fontTools.varLib.instancer` 动态实例化主库 `assets/common/fonts/nocoly/NotoSansSC-VF.ttf` 的 Regular(400) / Bold(700)（缓存写入系统临时目录，不污染仓库），不再随库携带静态思源黑体 OTF。
