# 物料选择与参数

UTF-8 JSON，示例均位于 `examples/exhibition/`。`size=[宽,高]`，单位 mm。例号沿用固定编号，按用途选择。输入必须符合当前模板允许的类型。未知参数会中止生成。展板和易拉宝使用 `background=navy` 时需已有用户确认。`series` 默认为 `product`。需要伙伴主题时指定 `partner`。

|示例|kind|用途和限制|
|---|---|---|
|01、02、03|board|产品硬板。必填 `size`，限 `[2000,2400]`、`[2000,3000]`、`[2000,2300]`。|
|27-backdrop 及 2300、3000 变体|backdrop|产品喷绘。与硬板同三种净尺寸，出血与精度按喷绘。|
|04、20|rollup|产品或伙伴。`show_qr` 只允许 `false`。`clamp` 为底部收卷预留。先做标准样板，核准非标后另传 `adapted_from=[800,2000]`。|
|35–38|advert|`background` 默认 `navy`（品牌墨蓝）。仅明确要求旧白底时使用 `white`。产品或伙伴单面广告。210 × 297 或 210 × 285 mm。`bleed` 为 3 或经确认的 0。|
|07|fold|官方 02 产品三折页原件（`series` 仅支持 `product`），原样输出未改动官方 PDF。|
|09、10、13、21、22、24|counter|产品或伙伴贴面。净尺寸 1200×1000、800×900 或 980×700。|
|11、23|table|产品或伙伴 A5 竖向展示桌牌。|
|12|fascia|楣板，提供真实 `booth`，样例 `A12` 不可直接印刷。|
|26|interaction|互动桌牌，无 `registration_url` 时留贴码位。提供经确认的活动 HTTPS 地址才可生成登记码。|

展板可设 `obstruction` 指定整宽底部遮挡高度，局部遮挡用 `avoid=[[左,上,宽,高]]`。安装示意与印刷文件分离。`bleed` 是单侧出血，`distance` 是扫码距离。

字体回退：`source_han=true`（或 CLI `--source-han`）强制使用主库 `assets/common/fonts/nocoly/NotoSansSC-VF.ttf` 动态实例化 Regular(400) / Bold(700) 备用字体做复测（实例缓存写入系统临时目录，不写入仓库）；原版三折页不替换字体。输出目录必须是新目录。
