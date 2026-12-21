# kb-bootstrap 技能 · 安装说明

本文件夹是 `kb-bootstrap`（知识库一键搭建器）技能的**分发版**，配套「知识库双引擎工具包」使用。
把整个 `kb-bootstrap-skill` 文件夹放到你的技能目录即可启用。

## 安装方式（二选一）

### A. 用户级（推荐，所有项目都能用）
把文件夹放到 WorkBuddy 用户级技能目录：

```bash
cp -r kb-bootstrap-skill ~/.workbuddy/skills/kb-bootstrap
```

放好后目录应为：`~/.workbuddy/skills/kb-bootstrap/SKILL.md`

### B. 项目级（仅当前项目可用）
放到项目根目录下的 `.workbuddy/skills/`：

```bash
cp -r kb-bootstrap-skill <你的项目>/.workbuddy/skills/kb-bootstrap
```

## 验证启用
重启/刷新 WorkBuddy，在对话框发送：

```
一键生成知识库
```

（同义触发：搭建知识库 / 从零建库 / kb-setup）
AI 调起本技能即从 P0 环境检查跑到 P5 验收。

## 依赖技能（P4 阶段会自动引导安装，无需手动）
- `humanizer-zh`（去 AI 味）
- `ian-xiaohei-illustrations`（小黑手绘配图，WorkBuddy 用户级）
- `wechat-publish-template` / `baoyu-post-to-wechat`（公众号发布）
- `wechat-article-search`（公众号检索）
- `opencli`（多平台内容检索）
- `frontend-design`（代码驱动设计稿，opencode 路线）
- `huashu-design`（配图/版式设计）

> **v1.0.7 依赖取源 + 代装**：装依赖**不再主动连 GitHub**。优先读 `12-依赖资源包.md`（号主自托管的夸克网盘链接），链接为空或失效则走官方技能市场/官网，仍失败即降级记录、不阻塞安装。所有二进制由号主自托管、风险自担，AI 不代下载系统软件。**技能 zip 由 AI 代装**：下载 zip 后在 WorkBuddy 说「帮我把这个文件夹里的技能装上：<路径>」，AI 亲自解压校验，用户无需敲命令。

## 说明
- 本技能**独立可用**：`09-一键搭建提示词集 / 10-信息采集表 / 11-验收测试清单 / setup/install.py` 等文件**已随包分发**（v1.0.2 起），无需另行获取。安装器会生成一份开箱可用的初始库（含示例内容与首篇草稿骨架，均带【示例·请覆盖】标记）。
- 与 `knowledge-base-dual-engine` 分工：本技能负责"从零建好并测通"，那个负责"日常录入/写稿/体检"。
