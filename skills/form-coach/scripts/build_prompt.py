#!/usr/bin/env python3
"""把场景 + 用户填的内容拼成最终出图提示词。

用法:
  python3 build_prompt.py --scene 招生海报 --title "寒假素描班" \
      --time "2月3日开课" --phone "138-0000-0000" --selling "12天从零基础到能画静物" \
      [--recipe ink-paper] [--variant a|b]

设计原则: 提示词里只写"看起来是什么样", 不写设计术语, 也不写具体字体名。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load(name: str) -> dict:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SCENES = {s["name"]: s for s in load("scenes.json")["scenes"]}
RECIPES = {r["id"]: r for r in load("recipes.json")["recipes"]}


def build(scene_name: str, values: dict[str, str], recipe_id: str | None, variant: str) -> str:
    scene = SCENES.get(scene_name)
    if not scene:
        known = "、".join(SCENES)
        raise SystemExit(f"未知场景「{scene_name}」。可用: {known}")

    if recipe_id:
        recipe = RECIPES.get(recipe_id)
        if not recipe:
            raise SystemExit(f"未知配方「{recipe_id}」。可用: {'、'.join(RECIPES)}")
    else:
        idx = 0 if variant != "b" else 1
        recipe = RECIPES[scene["recipes"][idx]]

    missing = [f["label"] for f in scene["fields"] if f["required"] and not values.get(f["key"])]
    if missing:
        raise SystemExit(f"还缺必填项: {'、'.join(missing)}")

    lines = []
    for f in scene["fields"]:
        v = values.get(f["key"])
        if v:
            lines.append(f"{f['label']}：{v}")

    size = scene["size"]
    return f"""请生成一张{size['ratio']}竖版/方版海报，尺寸 {size['w']}×{size['h']} 像素，用于{size['use']}。

画面整体感觉：{recipe['mood']}。{recipe['look']}。
底色用 {recipe['bg']}，主要文字用 {recipe['fg']}，需要突出的那一处用 {recipe['accent']}，其余说明文字用 {recipe['muted']}。
{recipe['type']}。整体{recipe['space']}，形状用{recipe['radius']}，{recipe['shadow']}。

版面要求：
- 画面里只能有一个最抢眼的主角：{scene['hero']}。其余元素都要比它弱。
- 四边各留出画面宽度 6% 的空白，文字不许贴边。
- 最小的字不小于 {scene['min_font_px']} 像素，保证手机上不放大也能看清。
- 除了黑白灰，鲜艳的颜色最多两种。

文字内容（逐字照抄，不要改写，不要额外添加英文单词或装饰性小字）：
{chr(10).join('- ' + ln for ln in lines)}

排版注意：{scene['note']}

不要出现：真实品牌 logo、二维码占位图、名人肖像、与文字内容无关的装饰图标。
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="FORM Coach 出图提示词生成器")
    ap.add_argument("--scene", required=True, help="场景名，如 招生海报")
    ap.add_argument("--recipe", help="指定配方 id；不填则按场景推荐自动选")
    ap.add_argument("--variant", default="a", choices=["a", "b"], help="a 用第一推荐，b 用第二推荐")
    for key in ("title", "time", "phone", "selling", "join", "points", "price", "org", "wish", "subtitle"):
        ap.add_argument(f"--{key}", default="")
    args = ap.parse_args()

    values = {k: getattr(args, k) for k in (
        "title", "time", "phone", "selling", "join", "points", "price", "org", "wish", "subtitle"
    ) if getattr(args, k)}

    print(build(args.scene, values, args.recipe, args.variant))
    return 0


if __name__ == "__main__":
    sys.exit(main())
