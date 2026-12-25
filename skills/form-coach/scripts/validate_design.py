#!/usr/bin/env python3
"""出图前的自检：字数、配色数量、尺寸、是否混入设计术语。

用法:
  python3 validate_design.py --scene 招生海报 --recipe night-gold \
      --text "寒假素描班|2月3日开课|138-0000-0000|12天从零基础到能画静物"

退出码 0 表示通过，1 表示有问题。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# 这些词一旦出现在"给用户看的文字"里，说明 Agent 又开始讲行话了
JARGON = [
    "色板", "色值", "字阶", "字号层级", "栅格", "视觉层级", "留白率",
    "字体搭配", "字重", "行高", "对齐栅格", "设计语言", "调性",
]

# 春节符号：节日场景默认禁止，避免元旦海报被做成春节海报
SPRING_FESTIVAL = ["灯笼", "春联", "福字", "生肖", "红包", "鞭炮"]


def load(name: str) -> dict:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def luminance(value: str) -> float:
    r, g, b = [c / 255 for c in hex_to_rgb(value)]
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def main() -> int:
    ap = argparse.ArgumentParser(description="FORM Coach 出图前自检")
    ap.add_argument("--scene", required=True)
    ap.add_argument("--recipe", required=True)
    ap.add_argument("--text", default="", help="图上所有文字，用 | 分隔")
    args = ap.parse_args()

    scene = next((s for s in load("scenes.json")["scenes"] if s["name"] == args.scene), None)
    recipe = next((r for r in load("recipes.json")["recipes"] if r["id"] == args.recipe), None)
    if not scene or not recipe:
        print("找不到场景或配方")
        return 1

    problems: list[str] = []
    texts = [t.strip() for t in args.text.split("|") if t.strip()]

    # 1 文字可读性
    body_contrast = contrast(recipe["fg"], recipe["bg"])
    if body_contrast < 4.5:
        problems.append(f"正文和底色太接近（对比度 {body_contrast:.1f}，需要 ≥ 4.5），手机上看不清")
    accent_contrast = contrast(recipe["accent"], recipe["bg"])
    if accent_contrast < 3.0:
        problems.append(f"强调色和底色太接近（对比度 {accent_contrast:.1f}，需要 ≥ 3.0），突出不出来")

    # 2 颜色数量
    colors = {c.lower() for c in (recipe["fg"], recipe["accent"], recipe["muted"]) if c.lower() != recipe["bg"].lower()}
    neutral = {"#111111", "#ffffff", "#000000", "#1c1b18", "#f5efe3", "#f2efe6", "#f7f4fb", "#fbefe6"}
    vivid = [c for c in colors if c not in neutral]
    if len(vivid) > 2:
        problems.append(f"鲜艳颜色有 {len(vivid)} 种，超过 2 种，画面会乱")

    # 3 文字长度
    for t in texts:
        if len(t) > 24:
            problems.append(f"「{t[:12]}…」有 {len(t)} 个字，一行放不下，建议拆成两行或缩短")
    if len(texts) > 6:
        problems.append(f"图上一共 {len(texts)} 段文字，超过 6 段会显得拥挤")

    # 4 行话
    for t in texts:
        for word in JARGON:
            if word in t:
                problems.append(f"「{t}」里出现了行话「{word}」，用户看不懂")
                break

    # 5 节日场景的春节符号
    if scene["id"] == "jieri":
        for t in texts:
            hit = [w for w in SPRING_FESTIVAL if w in t]
            if hit:
                problems.append(f"节日文案里出现「{'、'.join(hit)}」，元旦/通用节日不该有这些元素")

    # 6 尺寸与最小字号
    if scene["size"]["w"] < 1080:
        problems.append("宽度小于 1080，发朋友圈会被压缩")
    if scene["min_font_px"] < 32:
        problems.append("最小字号小于 32px，手机上看不清")

    if problems:
        print("自检未通过：")
        for p in problems:
            print(f"  - {p}")
        return 1

    print(f"自检通过：{scene['name']} × {recipe['name']}，{len(texts)} 段文字，正文对比度 {body_contrast:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
