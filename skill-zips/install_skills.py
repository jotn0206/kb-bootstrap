#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小小冰 · 知识库搭建器 —— 依赖技能一键安装器 v1.0
用途：把本目录的 8 个技能 zip 解压到 WorkBuddy 用户级技能目录。
用法：
  python install_skills.py                 # 安装全部（已装则 SKIP）
  python install_skills.py huashu-design   # 只装指定技能
  python install_skills.py --dry-run       # 预演，不写文件
  python install_skills.py --force         # 覆盖已装技能（谨慎）
  python install_skills.py --skills-dir D:/custom/skills   # 自定义目标目录
说明：
  - 目标目录默认 ~/.workbuddy/skills/<技能名>/
  - 每个 zip 顶层须为技能名目录，解压后目录内应有 SKILL.md
  - 已存在且未加 --force 则跳过，不覆盖用户改动
  - 只解压本地 zip，不联网、不连 GitHub
"""
import os, sys, zipfile, shutil

VERSION = "1.1"
SKILLS = ["huashu-design", "humanizer-zh", "wechat-publish-template",
          "baoyu-post-to-wechat", "ian-xiaohei-illustrations",
          "DM-gzh-cover", "hv-analysis", "chinese-official-writing"]
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SKILLS_DIR = os.path.join(os.path.expanduser("~"), ".workbuddy", "skills")


def safe_extract(zf, target):
    """防目录穿越：拒绝 ../ 或绝对路径。"""
    for m in zf.namelist():
        p = m.replace("\\", "/")
        if p.startswith("/") or ".." in p.split("/"):
            raise ValueError("不安全路径: " + m)
    zf.extractall(target)


def install_one(name, skills_dir, force, dry_run):
    zip_path = os.path.join(HERE, name + ".zip")
    if not os.path.exists(zip_path):
        print("  [MISS] 找不到 zip：" + zip_path)
        return False
    dest = os.path.join(skills_dir, name)
    if os.path.exists(dest):
        if not force:
            print("  [SKIP] 已安装：" + dest + "（加 --force 覆盖）")
            return True
        if not dry_run:
            shutil.rmtree(dest)
    if dry_run:
        print("  [DRY ] 将解压 " + name + ".zip -> " + dest)
        return True
    os.makedirs(skills_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        if zf.testzip() is not None:
            print("  [FAIL] zip 损坏：" + zip_path)
            return False
        safe_extract(zf, skills_dir)
    ok = os.path.isfile(os.path.join(dest, "SKILL.md"))
    print("  [OK  ] " + name + ("（SKILL.md 校验通过）" if ok else "（警告：未找到 SKILL.md）"))
    return ok


def main():
    args = sys.argv[1:]
    dry_run = "--dry-run" in args
    force = "--force" in args
    skills_dir = DEFAULT_SKILLS_DIR
    if "--skills-dir" in args:
        i = args.index("--skills-dir")
        if i + 1 < len(args):
            skills_dir = args[i + 1]
    targets = [a for a in args if not a.startswith("--") and a != skills_dir]
    if not targets:
        targets = SKILLS
    print("=" * 60)
    print("  依赖技能一键安装器 v" + VERSION + "  " + ("(DRY-RUN)" if dry_run else ""))
    print("  目标目录：" + skills_dir)
    print("=" * 60)
    ok = 0
    for name in targets:
        if name not in SKILLS:
            print("  [SKIP] 未知技能：" + name)
            continue
        if install_one(name, skills_dir, force, dry_run):
            ok += 1
    print("-" * 60)
    print("完成：%d/%d 成功。装完让 AI 重新检测技能列表确认。" % (ok, len(targets)))
    if not dry_run:
        print("提示：技能更新后需重启/刷新 WorkBuddy 才会加载。")


if __name__ == "__main__":
    main()
