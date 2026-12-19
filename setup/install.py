#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小小冰 · 知识库搭建器 —— 一键安装器 v1.0.1
用途：依赖检测 + 初始库目录生成 + 模板落地。
纪律（共识 Q5/Q6）：
  - 只读检测依赖，不强制安装任何系统级软件；
  - 缺依赖只报告 + 给官方指引，不阻塞 L0 核心链路；
  - 不做任何对外发布、删文件、装系统软件动作（这三类需用户单独确认）。
用法：
  python install.py <目标根目录> [--force]
示例：
  python install.py D:/my-wiki
"""

import os
import sys
import shutil
import argparse

VERSION = "1.0.1"

# ---------- 依赖检测（只读，不安装） ----------

def check_opencv():
    """检测 python 版本（L0，AI 引擎由宿主提供，此处仅报告运行时）"""
    return True, "Python " + sys.version.split()[0]

def check_obsidian():
    """L1：按平台检测 Obsidian 安装路径"""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA", "")
        p = os.path.join(base, "Obsidian") if base else ""
        ok = bool(p and os.path.isdir(p))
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
    print("=" * 60)
    print("  依赖检测（只读，不安装任何软件）  ·  v" + VERSION)
    print("=" * 60)
    rows = []
    for label, level, fn in [
        ("Python 运行时", "L0", check_opencv),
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
        print("       -> 缺失技能为 L1 增强依赖，不阻塞核心链路。请到官方技能市场按名安装，勿用非官方仓库。")
    print("-" * 60)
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

def write_if_absent(path, content, force=False):
    if os.path.exists(path) and not force:
        print("  [SKIP] 已存在：" + os.path.relpath(path, ROOT))
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("  [NEW ] " + os.path.relpath(path, ROOT))

def build(root, force=False):
    global ROOT
    ROOT = root
    os.makedirs(root, exist_ok=True)
    print("=" * 60)
    print("  生成初始库：" + root)
    print("=" * 60)
    for d in DIRS:
        full = os.path.join(root, *d.split("/"))
        os.makedirs(full, exist_ok=True)
        print("  [DIR ] " + d)
    for rel, content in README_TEMPLATES.items():
        write_if_absent(os.path.join(root, *rel.split("/")), content, force)
    write_if_absent(os.path.join(root, "00-配置", "AGENTS.md"), AGENTS_TEMPLATE, force)
    write_if_absent(os.path.join(root, "00-配置", "写作风格规范.md"), STYLE_TEMPLATE, force)
    print("-" * 60)
    print("  完成。下一步：按 P1 采集表填身份/内容档案，再跑 P2 定制骨架。")

def main():
    ap = argparse.ArgumentParser(description="小小冰 · 知识库搭建器 一键安装器 v" + VERSION)
    ap.add_argument("root", help="目标知识库根目录")
    ap.add_argument("--detect-only", action="store_true", help="只做依赖检测，不生成目录")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的模板文件（谨慎：会覆盖用户改动）")
    args = ap.parse_args()
    print("小小冰 · 知识库搭建器 / install.py v" + VERSION)
    run_detect()
    if args.detect_only:
        print("（--detect-only：已跳过目录生成）")
        return
    build(args.root, force=args.force)

if __name__ == "__main__":
    main()
