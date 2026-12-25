# 明道云核心产品能力图标规范

本规范管理明道云 / HAP / HDP 的 **44 枚**原创核心产品能力官方图标（43 枚单色 `currentColor` SVG + Mingo 双变体 `mingo-wordmark.svg` 与 `mingo-flamingo-1x1.png`，共 45 个静态文件）。

## 1. 适用边界与双轨路由

- 表达**明道云 / HAP / HDP 核心产品能力**（如工作表、视图、工作流、外部门户、HAP Compute、Mingo、开发者工具、云原生与私有部署等 44 项）时，**优先**选用 `assets/common/icons/brand-capabilities/` 内的官方资产。
- 表达**通用 UI 操作与装饰符号**（如箭头、对勾、关闭、搜索、提示、常规导航）时，继续读取 `references/common/material-symbols.md` 并只使用内置 Google Material Symbols Outlined。
- **Skills 概念**：公开能力图标包已移除原拼图草稿，表达 Skills 时暂用文字，待产品发布正式图标后再补入。
- **零第三方商标**：不得把第三方公司、模型、IM、云厂商或开源项目 Logo 混入本库或对外通用图标区。

## 2. 色彩与背景适配

- 43 枚单色 SVG 均已归一化为 `fill="currentColor"`，可随容器文字色自动切换：
  - **浅底**（纯白 `#FFFFFF` / 云灰 `#E0E5EC`）：推荐 `#082C5E`（墨蓝）、`#151A21`（正黑）或 `#1677FF`（品牌蓝）。
  - **深底**（品牌蓝 `#1677FF` / 墨蓝 `#082C5E`）：使用 `#FFFFFF`（纯白）自动反白。
- 不得擅自修改路径形状、描边或添加投影、渐变、外发光。

## 3. Mingo 双变体规则

Mingo 与其他 43 项能力同归核心能力图标区（**不**作为子产品 Logo 放入 `#logo`），包含两种官方视觉变体：

1. **`mingo-wordmark.svg`**（`svg/mingo-wordmark.svg`）：
   - 红紫渐变（`#C32C3A -> #935EF1`）宽幅字标，原始比例 **`2.57:1`**（`viewBox="0 0 997.69 387.98"`）。
   - **仅限浅底**（纯白 `#FFFFFF` 或极浅灰底）使用，严禁置于深色底、严禁改成单色或反白、严禁拉伸成正方形。
2. **`mingo-flamingo-1x1.png`**（`png/mingo-flamingo-1x1.png`）：
   - **1:1 高清静态透明底 PNG**（`1600×1600` RGBA），用于能力墙、小尺寸配图及伙伴物料。
   - 适用于透明、纯白（`#FFFFFF`）、云灰（`#E0E5EC`）与墨蓝（`#082C5E`）背景，**不得置于品牌蓝（`#1677FF`）背景**（粉红火烈鸟与品牌蓝撞色不和谐）。
   - 保持原色与 `1:1` 比例，严禁改单色或变形拉伸。

## 4. HTML / 网页调用规范

内联 `<svg>` 或火烈鸟 `<img>` **必须**携带 `data-brand-icon="<id>"` 与 `aria-hidden="true"`，以便 `material_symbols.py` 与 `brand_icons.py` 精确放行并校验白名单：

```html
<!-- 单色 SVG（继承父元素 color，随深浅底自动反白） -->
<span class="icon" style="color:#082C5E">
  <svg data-brand-icon="developer-tools" aria-hidden="true" viewBox="0 0 1024 1024" fill="currentColor">
    <path d="..." />
  </svg>
</span>

<!-- Mingo 宽幅字标（仅浅底，保持 2.57:1） -->
<svg data-brand-icon="mingo-wordmark" aria-hidden="true" width="257" height="100" viewBox="0 0 997.69 387.98">
  ...
</svg>

<!-- Mingo 1:1 高清火烈鸟 PNG（保持 1:1 原色） -->
<img data-brand-icon="mingo-flamingo-1x1" aria-hidden="true" src="./mingo-flamingo-1x1.png" width="64" height="64" alt="" />
```

## 5. PPT / 位图物料调用规范与校验命令

使用零第三方依赖脚本 `scripts/common/brand_icons.py`（`render` 按需使用 `rsvg-convert` 与 Pillow）：

```bash
# 校验全部 46 个受管资产的 SHA-256、数量与尺寸
python3 scripts/common/brand_icons.py verify-assets

# 按中英文名、ID、关键词或能力域检索
python3 scripts/common/brand_icons.py search "工作表"
python3 scripts/common/brand_icons.py search "developer"
python3 scripts/common/brand_icons.py search "mingo"

# 渲染单色 SVG 为带来源元数据的透明 PNG（供 PPT 使用）
python3 scripts/common/brand_icons.py render developer-tools \
  --output-dir generated-icons --size 256 --color "#082C5E"

# 渲染 Mingo 双变体（不要传 --color，自动保持原色与原始比例）
python3 scripts/common/brand_icons.py render mingo-wordmark --output-dir generated-icons --size 514
python3 scripts/common/brand_icons.py render mingo-flamingo-1x1 --output-dir generated-icons --size 256

# 校验交付物中的 data-brand-icon 引用与 PNG/PPTX 元数据
python3 scripts/common/brand_icons.py validate output.html --require-icons
python3 scripts/common/brand_icons.py validate generate-deck.js generated-icons --require-icons
python3 scripts/common/brand_icons.py validate output.pptx --require-icons
```

如物料未使用任何核心产品能力图标，去掉 `--require-icons` 运行校验；不得为了凑检查而添加无意义图标。
