# CHANGELOG · 小小冰 · 知识库搭建器

> 内部技能标识：`kb-bootstrap`（目录名与触发词不变）

## v1.0.2 — 2026-12-19（YAML 解析修复）

- 修复技能市场上传解析失败：`description_en` 中的 `Triggers: ` 为 ASCII 冒号+空格，YAML plain scalar 误判为 mapping 分隔符（平台报 `yaml: line 6: mapping values are not allowed`）
- 全部长文本 frontmatter 字段改用单引号包裹：`display_name` / `display_name_en` / `description` / `description_zh` / `description_en`
- 已用 `yaml.safe_load` 实测：SKILL.md 与三件套 frontmatter 全部解析通过
- 功能与流程无变化；仅修复提交格式

## v1.0.1 — 2026-12-19（技能市场适配版）

- SKILL.md frontmatter 补齐官方市场必填字段：`display_name` / `display_name_en` / `description_zh` / `description_en` / `examples_zh` / `examples_en` / `author`，`version` 改为无引号 `1.0.1`
- 新增中英文展示名、简介与 3 条示例问法（市场详情页「试试这样用」）
- 包内全部文件版本号同步至 1.0.1（三件套、安装器、README）
- 功能与流程无变化；仅适配 WorkBuddy 技能市场提交规范

## v1.0.0 — 2026-12-19（产品化首版）

**定位**：从"能跑的技能"升级为"面向内容创作者的搭建产品"。

### 品牌与门面
- 新增对外产品名「小小冰 · 知识库搭建器」，纳入品牌体系；内部标识 `kb-bootstrap` 保留
- SKILL.md frontmatter 增加 `product_name` / `version` 字段
- 新增面向用户的 `README.md`（5 分钟启动 + 常见问题）与 `CHANGELOG.md`

### 铁律改写（默认自动）
- "阻塞即停" → "默认自动，三类高风险才停"（对外发布 / 删文件 / 装系统软件）
- "一次一阶段逐步确认" → "信息依赖才中断"，阶段末汇报但不等待确认
- 保留"禁止编造"与"每步可验证"

### 分级执行（拆安装悬崖）
- 新增「执行分级」：L0 核心链路零依赖必达 / L1 增强链路缺依赖不阻塞
- P0 环境检查分级：L0（OS/AI 引擎/目录）必选，L1（Obsidian/Web Clipper）可缺可降级
- P4 五大工作流分级：L0（采集/调研/创作）必测，L1（发布/PPT）缺依赖标记降级
- "发出第一篇"放行定义：公众号草稿箱 / 小红书 / 本地发布包任一即可

### 首篇硬验收
- P5 增加"首篇投递"硬验收项，需留投递凭据（media_id / 链接 / 发布包路径）
- 发布链路不通时降级本地发布包，不卡死交付
- 明确边界：本技能保证到"第一篇"闭环，持续使用由 `knowledge-base-dual-engine` 承接

### 配套资产补齐
- 补齐随包分发的 `09-一键搭建提示词集.md` / `10-信息采集表.md` / `11-验收测试清单.md`
- 新增 `setup/install.py` 一键安装器：依赖检测（只读）+ 初始库目录生成 + 模板落地
  - `--detect-only` 只检测不写文件；`--force` 覆盖模板（默认不覆盖用户改动）
  - 已实测：检测模式与完整生成模式均通过

### 保留未动
- 配图路线 A/B、故障速查表、内容发布关键约束（5 项排版校验）等成熟内容完整保留
