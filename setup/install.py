#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小小冰 · 知识库搭建器 —— 一键安装器 v1.0.7
用途：依赖检测 + 生成「开箱可用的初始库」（目录 + 模板 + 示例内容 + 首篇草稿骨架）。
v1.0.7 新增：卡片模板随新库生成到 00-配置/卡片模板.md（含「原文摘要」字段）；示例卡补 source_summary。
v1.0.5 修复：① Obsidian 检测覆盖官方默认路径 Programs/obsidian 并读注册表版本；
             ② 档案 updated 占位符统一为 __DATE__ 正确替换；③ 预置 02_wiki/index.md 与 log.md。
纪律（共识 Q5/Q6 + v1.0.3 合理默认 + v1.0.4 依赖离线优先）：
  - 只读检测依赖，不强制安装任何系统级软件；
  - 缺依赖只报告 + 给官方指引，不阻塞 L0 核心链路；
  - 依赖取源离线优先：先读 12-依赖资源包.md（号主自托管），
    禁止主动连 GitHub；链接为空/失效即走官方渠道，失败即降级不循环重试；
  - 不做任何对外发布、删文件、装系统软件动作（这三类需用户单独确认）；
  - v1.0.3「合理默认」：预置示例内容均带【示例·请覆盖】标记，
    且明确标注「不得直接对外发布」，用户填 3 项即可覆盖，事后确认。
用法：
  python install.py <目标根目录> [--force] [--profile 创作者|通用]
  python install.py <目标根目录> --detect-only
示例：
  python install.py D:/my-wiki
  python install.py D:/my-wiki --profile 创作者
"""
VERSION = "1.0.7"

import os
import sys
import shutil
import argparse

# ---------- 依赖检测（只读，不安装） ----------

def check_python():
    """L0：报告运行时，AI 引擎由宿主提供"""
    return True, "Python " + sys.version.split()[0]

def _obsidian_version_win():
    """v1.0.4-fix：从注册表卸载项只读 Obsidian 版本号（失败返回空串，不装任何东西）"""
    try:
        import winreg
    except ImportError:
        return ""
    roots = [
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]
    for hive, sub in roots:
        try:
            key = winreg.OpenKey(hive, sub)
        except OSError:
            continue
        i = 0
        while True:
            try:
                child_name = winreg.EnumKey(key, i)
            except OSError:
                break
            i += 1
            try:
                child = winreg.OpenKey(key, child_name)
                name = str(winreg.QueryValueEx(child, "DisplayName")[0])
                if "obsidian" in name.lower():
                    ver = str(winreg.QueryValueEx(child, "DisplayVersion")[0])
                    winreg.CloseKey(child)
                    winreg.CloseKey(key)
                    return ver
                winreg.CloseKey(child)
            except OSError:
                continue
        winreg.CloseKey(key)
    return ""


def check_obsidian():
    """L1：按平台检测 Obsidian 安装路径与版本（v1.0.4-fix：覆盖官方默认安装路径）"""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            os.path.join(base, "Obsidian") if base else "",
            os.path.join(base, "Programs", "obsidian") if base else "",
            os.path.join(base, "Programs", "Obsidian") if base else "",
            os.path.join(os.environ.get("ProgramFiles", ""), "Obsidian"),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Obsidian"),
        ]
        p = next((c for c in candidates if c and os.path.isdir(c)), "")
        if not p:
            return False, "未检测到（将降级为纯 Markdown 目录，无双链预览）"
        ver = _obsidian_version_win()
        exe = os.path.join(p, "Obsidian.exe")
        detail = p + ("  v" + ver if ver else "") + ("  [Obsidian.exe OK]" if os.path.isfile(exe) else "")
        if ver:
            import re
            nums = tuple(int(x) for x in re.findall(r"\d+", ver)[:2])
            if nums and nums < (1, 5):
                return False, detail + "  【版本过低，需 ≥1.5】"
        return True, detail
    elif sys.platform == "darwin":
        p = "/Applications/Obsidian.app"
        ok = os.path.isdir(p)
    else:
        p = shutil.which("obsidian") or ""
        ok = bool(p)
    return ok, (p if ok else "未检测到（将降级为纯 Markdown 目录，无双链预览）")

def check_browser():
    """L1：检测 Edge / Chrome"""
    found = []
    for name in ("msedge", "chrome", "google-chrome", "chromium"):
        if shutil.which(name):
            found.append(name)
    if not found and sys.platform == "win32":
        for p in (
            os.path.join(os.environ.get("ProgramFiles", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Microsoft", "Edge", "Application", "msedge.exe"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
        ):
            if p and os.path.isfile(p):
                found.append(p)
    return bool(found), (", ".join(found) if found else "未检测到（Web Clipper 环节跳过）")

def check_skills():
    """L1：检测常用技能是否已安装（用户级 skills 目录）"""
    home = os.path.expanduser("~")
    skills_dir = os.path.join(home, ".workbuddy", "skills")
    names = ["humanizer-zh", "wechat-publish-template", "baoyu-post-to-wechat",
             "wechat-article-search", "frontend-design", "ian-xiaohei-illustrations"]
    present, missing = [], []
    for n in names:
        (present if os.path.isdir(os.path.join(skills_dir, n)) else missing).append(n)
    return present, missing

def run_detect():
    print("=" * 64)
    print("  依赖检测（只读，不安装任何软件）  ·  v" + VERSION)
    print("=" * 64)
    rows = []
    for label, level, fn in [
        ("Python 运行时", "L0", check_python),
        ("Obsidian", "L1", check_obsidian),
        ("浏览器 (Edge/Chrome)", "L1", check_browser),
    ]:
        ok, detail = fn()
        rows.append((label, level, "OK" if ok else "--", detail))
    for label, level, status, detail in rows:
        print("  [{0}] {1:24} {2:4}  {3}".format(level, label, status, detail))
    present, missing = check_skills()
    print("  [L1] {0:24}      {1}".format("已装技能", ", ".join(present) or "无"))
    print("  [L1] {0:24}      {1}".format("缺失技能", ", ".join(missing) or "无"))
    if missing:
        print("       -> 缺失技能为 L1 增强依赖，不阻塞核心链路。")
        print("       -> 取源顺序：本机已装 > 12-依赖资源包.md(号主自托管) > 官方技能市场 > GitHub(仅用户明确要求)。")
        print("       -> 禁止主动连 GitHub；链接为空/失效即走官方渠道，失败即降级、不循环重试。")
    print("-" * 64)
    return True

# ---------- 目录与模板生成 ----------

DIRS = [
    "00-配置",
    "01_raw/_inbox",
    "02_wiki/个人库/01-工作",
    "02_wiki/个人库/02-生活",
    "02_wiki/个人库/03-学习",
    "02_wiki/公众号库/01-选题池",
    "02_wiki/公众号库/02-素材卡片",
    "02_wiki/公众号库/03-金句库",
    "02_wiki/公众号库/04-标题库",
    "02_wiki/公众号库/05-已发布",
    "03_output",
]

README_TEMPLATES = {
    "00-配置/README.md": "# 00-配置\n\n规则层：AGENTS.md、身份档案、公众号档案、写作风格规范、log.md。\n\n**放置**：只放规则与档案，不放素材与成稿。\n**命名**：`身份档案.md` / `公众号档案.md` / `写作风格规范.md` / `AGENTS.md` / `log.md`。\n",
    "01_raw/README.md": "# 01_raw（只读层）\n\n原始素材层。**AI 不许改写原件**：只读取、不修改、不重命名。\n\n**放置**：网页剪藏、PDF、书籍原文、客户/案例原始材料。\n**不放**：AI 提炼后的卡片（去 02_wiki）。\n",
    "01_raw/_inbox/README.md": "# _inbox\n\nWeb Clipper 剪藏落地点，或手动放入待摄入素材。\n摄入后由 /ingest 编译成卡，原件保留在此或归档，不删除。\n",
    "02_wiki/README.md": "# 02_wiki（知识层）\n\nAI 维护的结构化卡片层。分**个人库**与**公众号库**，双库隔离，互通规则写在 00-配置/AGENTS.md。\n\n**放置**：概念卡、实体卡、素材卡、选题卡、金句卡。\n**命名**：一事一卡，含来源字段。\n",
    "03_output/README.md": "# 03_output（成品层）\n\n成品层：文章 / 方案 / PPT / 公众号 / 图片。\n\n**放置**：成稿与发布归档（含 publish.json）。\n**首篇投递**：本地发布包放本目录 `YYYY-MM-DD-标题/`，含成稿 + 配图 + publish.json。\n",
}

AGENTS_TEMPLATE = """# AGENTS.md（由 kb-bootstrap 生成，按身份档案定制）

## 三层职责
- `01_raw/`：原始证据，只读，AI 不改原件。
- `02_wiki/`：结构化卡片，AI 维护，个人库与公众号库双库隔离。
- `03_output/`：成品与发布归档。

## 铁律
1. 01_raw 只读；2. 结论可溯源；3. 不确定即标注；4. 不编造；5. 更新索引；6. 操作追加 log；7. 不隐藏冲突。
8. **示例隔离**：凡标【示例·请覆盖】的内容不得直接对外发布，须先替换为用户真实信息。

## 命令
`/ingest` 摄入 ｜ `/lint` 体检 ｜ `/newpost` 取料成稿 ｜ `/query` 查询 ｜ `/选题发现` 选题。

## 脱敏检查项
对外产出前检查：无真实姓名/电话/微信/二维码/具体门牌；案例已脱敏。

## 双库互通
个人库 → 公众号库：需显式标注来源卡；反向不自动同步。

## 链接规范
使用 `[[wiki链接]]` 裸名，跨层链接按 basename 解析。
"""

STYLE_TEMPLATE = """# 写作风格规范（按身份档案定制）

## 分支 A · 对内
语气：平实、准确、可追溯。用于笔记、方案、复盘。

## 分支 B · 对外
语气：按公众号档案的调性生成，口语化、有观点。用于公众号/小红书/教程稿。

## 禁用词库（按职业风险定制，勿用通用版）
> 生成时按 P1 档案的"脱敏场景"填写职业专属红线。
- 通用：不承诺效果、不编造数据、不留联系方式。
- 职业专属：（待按身份档案填入）

每篇产出强制打 `分支A` 或 `分支B` 标签。
"""

# ---------- v1.0.3 新增：示例内容（合理默认，带显式覆盖标记） ----------

SAMPLE_MARK = "【示例·请覆盖】"

IDENTITY_SAMPLE = """---
title: "身份档案"
type: config
status: draft
sample: true
updated: __DATE__
---

# 身份档案

> {mark} 这是一份**默认画像**，用来让你开箱即可开始；请在 3 个必填项上替换成你自己的信息。
> 未完成覆盖前，本档案**不得作为对外发布的事实依据**。

## 必填 3 项（请覆盖）

| 项 | 默认值 | 你的真实信息 |
|---|---|---|
| 内容渠道 | 公众号（可改为小红书/本地） | ＿＿ |
| 领域方向 | 知识库管理与 AI 工作流 | ＿＿ |
| 你的边界 | 不承诺效果、不编造数据、不留联系方式 | ＿＿ |

## 可选默认（可改可删）

- 职业与岗位：{mark} 内容创作者 / 知识工作者
- 行业或地域：{mark} 未指定（不影响搭建）
- 日常产出：{mark} 教程 / 复盘 / 方法清单
- 想沉淀领域：{mark} 工作 · 学习（未建投资目录）
- 脱敏场景：{mark} 无特殊限制
- 语气偏好：{mark} 对内平实准确，对外口语有观点

## 覆盖范围提示
- 你只需改「必填 3 项」，其余默认在 P2 会被 AI 当作**待确认假设**处理，不会当成事实写进对外稿。
- 想整份重填：把本文件删掉，重新说「搭建知识库」并走 P1 问答。
""".format(mark=SAMPLE_MARK)

PUBLIC_SAMPLE = """---
title: "公众号档案"
type: config
status: draft
sample: true
updated: __DATE__
---

# 公众号档案

> {mark} 默认内容系统画像，供你开箱试跑；对外发布前须替换为真实账号信息。

## 必填 3 项（请覆盖）

| 项 | 默认值 | 你的真实信息 |
|---|---|---|
| 号名 | （未填写 → 发布走本地发布包） | ＿＿ |
| 一句话定位 | 分享知识库管理与工作流实操 | ＿＿ |
| 目标受众 | 想搭建个人知识库的内容创作者 | ＿＿ |

## 可选默认（可改可删）

- 内容形态：{mark} 长文教程 + 方法清单
- 更新节奏：{mark} 每周 1 篇
- 内容支柱：{mark} ① 知识库搭建 ② 工作流 ③ 工具评测
- 调性：{mark} 第一人称实战、可复刻、不端着
- 禁用内容：{mark} 不承诺涨粉/收益、不留微信二维码

## 与个人库的隔离
个人库随手笔记默认**不进**公众号库；需要对外时须显式标注来源卡并经你确认。
""".format(mark=SAMPLE_MARK)

SAMPLE_SOURCE = """---
title: "{mark} 示例：一条可编译的原始素材"
type: raw
status: draft
sample: true
sources: ["本地示例文件（非真实来源）"]
raw: "01_raw/_inbox/示例-原始素材.md"
---

# {mark} 一条可编译的原始素材

> 这是安装器预置的**示例素材**，用途：让 P3 `/ingest` 指令有真实文件可测，解除"冷启动没有素材"的死循环。
> 它不是事实来源，编译出的卡片同样带示例标记。你可以直接删掉本文件，换成自己的素材。

一段关于知识库的观察：很多人把知识库当成文件夹，于是拼命分类，却从不在写东西时回来取用。
判断一个知识库是否活着，不看它存了多少，而看它能否在你需要的时候给出可用的素材。

—— 示例文本，非引用、非真实作者。
""".format(mark=SAMPLE_MARK)

SAMPLE_CARD = """---
title: "{mark} 知识库活着的判据"
type: concept
category: 示例
status: draft
sample: true
lead: "知识库的价值不看存了多少，看能不能在写东西时取出来用。"
tags: [知识库, 示例, 摄入]
sources: ["01_raw/_inbox/示例-原始素材.md"]
raw: "01_raw/_inbox/示例-原始素材.md"
source_summary: "很多人把知识库当文件夹，拼命分类却从不在写东西时回来取用；判断知识库是否活着的依据，是它能否在需要时给出可用素材，而非存了多少。"
---

# {mark} 知识库活着的判据

> 本卡由安装器预置，演示 `/ingest` 编译后的卡片长什么样。带示例标记，**不得对外发布**。

## 先给答案
判断知识库是否活着，看它能否在需要时提供可用素材，而不是看分类有多整齐。

## 要点
- 只分类不取用 = 数字仓库，不是知识库。
- 摄入 → 编译 → 取料 → 回填 的循环跑起来，库才生长。

## 来源
- 原始素材：`01_raw/_inbox/示例-原始素材.md`（示例文件，非真实来源）

## 待确认
- 你的真实场景里，取料的最高频场景是什么？（P1 后可补）
""".format(mark=SAMPLE_MARK)

FIRST_DRAFT_SKELETON = """---
title: "{mark} 我的第一篇：把一份素材变成一张卡"
type: article
status: draft
sample: true
lead: "拿到知识库后，第一件事不是继续分类，而是把一份素材真正编译成一张能用的卡。"
tags: [教程, 首篇, 示例]
sources: ["02_wiki/个人库/03-学习/示例-知识库活着的判据.md"]
raw: "01_raw/_inbox/示例-原始素材.md"
---

# {mark} 我的第一篇：把一份素材变成一张卡

> 这是**首篇草稿骨架**，让你坐下就能改，而不是坐下先填表。
> 骨架里的观点基于示例素材，发布前必须替换成你自己的真实经历与素材。

## 一句话论点（请改成你的真实观点）
知识库的价值不在存了多少，在于能不能取出来用。

## 三段结构骨架

1. **一个具体场景**：你最近一次找不到资料，是什么时候？（填入你的真实经历）
2. **一个反常识判断**：分类整齐 ≠ 知识库有用。（用你自己的话说）
3. **一个可复刻动作**：拿一份素材，走一遍「摄入 → 编译 → 取料」。（写出你实际用的命令）

## 待替换清单（发布前逐项确认）

- [ ] 把示例观点换成你的真实经历
- [ ] 把示例素材换成你的真实素材
- [ ] 确认档案里「必填 3 项」已覆盖
- [ ] 跑一遍 P3 的三个指令测试
- [ ] 选择投递渠道（公众号草稿箱 / 小红书 / 本地发布包）

## 发布纪律
删除本文件顶部所有【示例·请覆盖】标记后再对外；未确认的字段一律不写进对外稿。
""".format(mark=SAMPLE_MARK)

WIKI_INDEX_TEMPLATE = """# 02_wiki 索引

> AI 维护：每编译一张卡片，追加一行 `- [[卡片]] — 一句描述 ｜ Updated: YYYY-MM-DD`。

## 个人库
（暂无卡片，摄入后自动追加）

## 公众号库
（暂无卡片，摄入后自动追加）
"""

LOG_TEMPLATE = """# 操作日志

> 只追加不重写。格式：`YYYY-MM-DD 动作：对象与结果`。
> 由 /ingest /lint /newpost 等指令追加，记录摄入、体检、发布归档。

"""

# v1.0.7：卡片模板随新库生成（含「原文摘要」字段），原件同目录 templates-card-template.md
CARD_TEMPLATE = """---
title: {{卡片标题}}
type: concept | entity | howto | view | workflow
category: {{所属栏目}}
lead: {{一句话结论/行动点 —— 读者扫第一行即得答案}}
tags: ["规范术语", "读者口语词1", "读者口语词2"]
aliases: ["口语叫法", "缩写"]
sources: ["出处/作者, YYYY-MM-DD"]
raw: ["raw/原始素材/xxx.md"]
source_summary: "{{原文摘要：对 raw 原始素材的客观浓缩，2-4 句，保留关键事实/数据/原话；不写卡片自己的判断，不替代 raw 原件}}"
date: {{YYYY-MM-DD}}
last_verified: {{YYYY-MM-DD}}
verified: true | false
status: active | draft | archived
related: ["卡片A", "卡片B"]
---

# {{标题}}

> {{一句话来源 / 归属栏目}}

**结论先行**：{{最该被记住的一句，不写"本文主要介绍…"式开场白}}

## 正文
{{要点。多步任务编号，每步一个动作}}

## 原文摘要
> {{将 frontmatter 的 source_summary 原样展示于此：原文说了什么，不夹带卡片判断。无对应原文时删整节。}}

## 常见误区 / 风险点
- ⚠️ {{数据口径未核 / 已过时}} → 写稿前核验
- ❌ {{硬性红线}}

## 关联（≤5）
- [[卡片A]] — {{一句关系}}

---
<!-- 原文摘要字段规范：位置=frontmatter 紧随 raw；展示=正文引用块只说原文说了什么；导出=/newpost 取料进素材来源清单，对外稿只引事实、不整段照搬，raw 原件仍是唯一证据链。-->
"""

ONBOARD = """# 你的知识库已经可用了 —— 从这 3 件事开始

安装器已经帮你建好目录、模板和一份**可以直接改的示例内容**。你不需要先填 17 项表格。

## 现在只做 3 件事

1. **打开 `00-配置/身份档案.md`**，把「必填 3 项」换成你自己的（内容渠道 / 领域方向 / 你的边界）。
2. **打开 `00-配置/公众号档案.md`**，同样覆盖「必填 3 项」。
3. **打开 `03_output/首篇草稿骨架.md`**，按里面的「待替换清单」改成你的真实经历。

## 想先试试效果？

- 示例素材在 `01_raw/_inbox/示例-原始素材.md`，示例卡片在 `02_wiki/个人库/03-学习/示例-知识库活着的判据.md`。
- 直接对 AI 说：`把示例素材编译成一张卡` —— 这就是 P3 的 `/ingest` 测试。
- 说 `检查一下知识库` —— 这是 `/lint` 体检（AI 会先人为埋 3 个问题来验证）。

## 一条红线

凡带【示例·请覆盖】标记的内容，**不得直接对外发布**。发布前必须替换为你的真实信息。
其余可选默认会被 AI 当作"待确认假设"，不会当成事实写进对外稿。

## 下一步

覆盖完 3 项后，对 AI 说：`按 P3 跑指令测试` → `按 P5 投递我的第一篇`。
""".format(mark=SAMPLE_MARK)

# ---------- 生成逻辑 ----------

def write_if_absent(path, content, force=False):
    if os.path.exists(path) and not force:
        print("  [SKIP] 已存在：" + os.path.relpath(path, ROOT))
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if content == "__DATE__":
        return
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("  [NEW ] " + os.path.relpath(path, ROOT))

def build(root, force=False, profile="创作者"):
    global ROOT
    ROOT = root
    import datetime
    today = datetime.date.today().isoformat()
    def dated(s):
        return s.replace("__DATE__", today)
    os.makedirs(root, exist_ok=True)
    print("=" * 64)
    print("  生成可用初始库：" + root + "  (profile=" + profile + ")")
    print("=" * 64)
    for d in DIRS:
        full = os.path.join(root, *d.split("/"))
        os.makedirs(full, exist_ok=True)
        print("  [DIR ] " + d)
    for rel, content in README_TEMPLATES.items():
        write_if_absent(os.path.join(root, *rel.split("/")), content, force)
    # v1.0.4-fix: 预置索引与日志，供 /ingest 更新、/lint 追加（原缺失导致 L4 通关标准无落点）
    write_if_absent(os.path.join(root, "02_wiki", "index.md"), WIKI_INDEX_TEMPLATE, force)
    write_if_absent(os.path.join(root, "log.md"), LOG_TEMPLATE, force)
    write_if_absent(os.path.join(root, "00-配置", "AGENTS.md"), AGENTS_TEMPLATE, force)
    write_if_absent(os.path.join(root, "00-配置", "写作风格规范.md"), STYLE_TEMPLATE, force)
    # v1.0.7：卡片模板随新库生成（含原文摘要字段），供 /ingest 编译新卡时套用
    write_if_absent(os.path.join(root, "00-配置", "卡片模板.md"), CARD_TEMPLATE, force)
    print("-" * 64)
    print("  v1.0.3 预置示例内容（合理默认，均带【示例·请覆盖】标记）：")
    write_if_absent(os.path.join(root, "00-配置", "身份档案.md"), dated(IDENTITY_SAMPLE), force)
    write_if_absent(os.path.join(root, "00-配置", "公众号档案.md"), dated(PUBLIC_SAMPLE), force)
    write_if_absent(os.path.join(root, "01_raw", "_inbox", "示例-原始素材.md"), SAMPLE_SOURCE, force)
    write_if_absent(os.path.join(root, "02_wiki", "个人库", "03-学习", "示例-知识库活着的判据.md"), SAMPLE_CARD, force)
    write_if_absent(os.path.join(root, "03_output", "首篇草稿骨架.md"), FIRST_DRAFT_SKELETON, force)
    write_if_absent(os.path.join(root, "README-开始使用.md"), ONBOARD, force)
    print("-" * 64)
    print("  完成。开箱可做：覆盖身份档案「必填 3 项」→ 改首篇草稿骨架 → 跑 P3/P5。")
    print("  红线：带【示例·请覆盖】的内容不得直接对外发布。")

def main():
    ap = argparse.ArgumentParser(description="小小冰 · 知识库搭建器 一键安装器 v" + VERSION)
    ap.add_argument("root", help="目标知识库根目录")
    ap.add_argument("--detect-only", action="store_true", help="只做依赖检测，不生成目录")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的文件（谨慎：会覆盖用户改动）")
    ap.add_argument("--profile", choices=["创作者", "通用"], default="创作者", help="默认画像（v1.0.3）")
    args = ap.parse_args()
    print("小小冰 · 知识库搭建器 / install.py v" + VERSION)
    run_detect()
    if args.detect_only:
        print("（--detect-only：已跳过目录生成）")
        return
    build(args.root, force=args.force, profile=args.profile)

if __name__ == "__main__":
    main()
