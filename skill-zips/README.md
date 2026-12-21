# 增强技能 zip（8 个）

本目录收录 `13-完整使用指南.md` 引用的全部 8 个增强技能，均为脱敏副本（旧项目私有定制已清理），本机原件未动。

| zip | 用途 | 大小 |
|---|---|---|
| `huashu-design.zip` | 配图 / 版式设计 | 41.4 MB |
| `ian-xiaohei-illustrations.zip` | 小黑手绘插画 | 14 KB |
| `DM-gzh-cover.zip` | 公众号封面图制作（含 8 张样板图） | 8.6 MB |
| `humanizer-zh.zip` | 去 AI 味 | 20 KB |
| `wechat-publish-template.zip` | 公众号朱红排版 | 20 KB |
| `baoyu-post-to-wechat.zip` | 公众号发布 | 92 KB |
| `hv-analysis.zip` | 卡次克横纵分析法 | 3.5 KB |
| `chinese-official-writing.zip` | 中文公文写作（国标 Word） | 385 KB |

## 安装

**方式一（推荐 · 无需命令行）**：把这 9 个文件（8 个 zip + `install_skills.py`）下载到电脑同一文件夹，在 WorkBuddy 对话框说：

```
帮我把这个文件夹里的 8 个技能 zip 装上：<文件夹路径>
```

**方式二（命令行）**：在同一文件夹执行 `python install_skills.py`（`--dry-run` 预演、`--force` 覆盖）。

安装器把 zip 解压到 `~/.workbuddy/skills/<技能名>/`，逐个校验 `SKILL.md`，已装自动跳过、不覆盖改动。全程只解压本地 zip，不联网、不连 GitHub。装完重启 WorkBuddy 生效。

> 这些技能是可选增强项。核心建库流程（搭建知识库）不依赖它们，缺任一技能不影响主流程。
