# 明道云核心产品能力图标（44 枚定稿）

本目录为 `mingdao-brand-asset-design` 官方内置的 **44 枚**明道云原创核心产品能力图标（43 枚单色 `currentColor` SVG + Mingo 双变体 `mingo-wordmark.svg` 与 `mingo-flamingo-1x1.png`，共 45 个静态文件），已彻底剔除第三方公司/产品商标。

规范细则与 HTML/PPT 调用方式见 [`references/common/brand-capability-icons.md`](../../../../references/common/brand-capability-icons.md)，检索与校验脚本见 `scripts/common/brand_icons.py`。

## 目录结构

- `svg/*.svg`：44 个独立 SVG（43 单色 `currentColor` + `mingo-wordmark.svg`）
- `png/mingo-flamingo-1x1.png`：1:1 高清静态透明底火烈鸟 PNG（`1600×1600`，1,470,892 bytes）。适用于透明、纯白（`#FFFFFF`）、云灰（`#E0E5EC`）与墨蓝（`#082C5E`）背景，**不得置于品牌蓝（`#1677FF`）背景**（粉红火烈鸟与品牌蓝撞色不和谐）。
- `manifest.json`：44 枚核心能力机读清单
- `SOURCE.json`：版本来源与全部受管文件 SHA-256 校验值

## 44 枚图标总表

| # | 规范 ID | 中文名 | 英文名 | 能力域 | 规格 |
|---|---|---|---|---|---|
| 1 | `worksheet` | 工作表 | Worksheet | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 2 | `view` | 视图 | View | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 3 | `statistics` | 统计图表 | Statistics & Charts | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 4 | `custom-page` | 自定义页面 | Custom Page | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 5 | `workflow` | 工作流 | Workflow | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 6 | `roles-permissions` | 角色权限 | Roles & Permissions | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 7 | `external-portal` | 外部门户 | External Portal | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 8 | `chatbot` | 对话机器人 | Conversational Bot | 核心应用搭建积木 | 单色 `currentColor` SVG |
| 9 | `kanban-view` | 看板视图 | Kanban View | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 10 | `gantt-view` | 甘特图视图 | Gantt View | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 11 | `gallery-view` | 画廊视图 | Gallery View | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 12 | `hierarchy-view` | 层级视图 | Hierarchy View | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 13 | `calendar-view` | 日历视图 | Calendar View | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 14 | `map-view` | 地图视图 | Map View | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 15 | `custom-action` | 自定义动作 | Custom Action | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 16 | `cloud-print` | 打印模板 | Print Template | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 17 | `multi-terminal` | 多端协同 | Multi-Device Collaboration | 多维视图与表单交互 | 单色 `currentColor` SVG |
| 18 | `exclusive-branch` | 排他分支 | Exclusive Branch | 超自动化与流程引擎 | 单色 `currentColor` SVG |
| 19 | `parallel-branch` | 并行分支 | Parallel Branch | 超自动化与流程引擎 | 单色 `currentColor` SVG |
| 20 | `approval` | 流程审批 | Approval | 超自动化与流程引擎 | 单色 `currentColor` SVG |
| 21 | `pbp` | 封装业务流程 | Packaged Business Process | 超自动化与流程引擎 | 单色 `currentColor` SVG |
| 22 | `subprocess` | 子流程 | Subprocess | 超自动化与流程引擎 | 单色 `currentColor` SVG |
| 23 | `formula-function` | 公式与函数 | Formula & Function | 超自动化与流程引擎 | 单色 `currentColor` SVG |
| 24 | `database` | 数据底座 | Database | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 25 | `aggregate-table` | 聚合表 | Aggregate Table | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 26 | `multi-table-relation` | 多表关联 | Multi-Table Relation | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 27 | `data-integration` | 数据集成与同步 | Data Integration | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 28 | `integration-hub` | 应用与数据集成管道 | Integration Hub | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 29 | `webhook` | Webhook 回调 | Webhook | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 30 | `developer-tools` | 开发者工具 | Developer Tools | 数据架构与集成管道 | 单色 `currentColor` SVG |
| 31 | `mingo-wordmark` / `mingo-flamingo-1x1` | Mingo 品牌字标 / 高清火烈鸟 | Mingo Wordmark / Flamingo PNG | AI 能力与全栈算力 | 双变体（2.57:1 SVG 仅浅底 + 1:1 1600×1600 PNG 禁品牌蓝 `#1677FF` 底） |
| 32 | `ai-agent` | AI 智能体 | AI Agent | AI 能力与全栈算力 | 单色 `currentColor` SVG |
| 33 | `ai-capability` | AI 能力强化 | AI Enhancement | AI 能力与全栈算力 | 单色 `currentColor` SVG |
| 34 | `hap-compute` | HAP Compute 算力 | HAP Compute | AI 能力与全栈算力 | 单色 `currentColor` SVG |
| 35 | `knowledge-base` | 知识库与检索 | Knowledge Base | AI 能力与全栈算力 | 单色 `currentColor` SVG |
| 36 | `platform-governance` | 平台治理与审计 | Platform Governance | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 37 | `system-admin` | 系统后台管理 | System Admin | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 38 | `security-shield` | 安全与合规防护 | Security & Compliance | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 39 | `watermark` | 防泄密水印 | Security Watermark | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 40 | `cloud-deployment` | 云原生与私有部署 | Cloud & Private Deployment | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 41 | `cluster-deployment` | 集群高可用部署 | Cluster Deployment | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 42 | `plugin-extension` | 开放插件架构 | Plugin Extension | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 43 | `no-code` | 零代码标识 | No-Code | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
| 44 | `ecosystem` | 伙伴与开放生态 | Partner Ecosystem | 企业治理、安全与部署生态 | 单色 `currentColor` SVG |
