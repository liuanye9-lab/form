#!/usr/bin/env python3
"""FORM Design MCP 服务（stdio）。

把设计知识库暴露成 6 个工具，任何支持 MCP 的 Agent 都能直接调用：
  form_kb_search     大白话检索（规则 / 风格 / 效果 / 配方一起搜）
  form_kb_style      查一种视觉风格的完整用法
  form_kb_effect     查一种视觉效果的做法与适用场景
  form_kb_recipe     按场景取可执行配方
  form_kb_audit      交付前检查清单
  form_kb_catalog    列出所有风格 / 效果 / 主题

协议：JSON-RPC 2.0，按行读写，兼容 initialize / tools/list / tools/call。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "bin"))
import importlib.util
from importlib.machinery import SourceFileLoader

_loader = SourceFileLoader("form_design", str(ROOT / "bin" / "form-design"))
spec = importlib.util.spec_from_loader("form_design", _loader)
fd = importlib.util.module_from_spec(spec)
_loader.exec_module(fd)

TOOLS = [
    {
        "name": "form_kb_search",
        "description": "用大白话检索 FORM 设计知识库，返回相关的规则、视觉风格、视觉效果与场景配方。任何设计问题先调用这个。",
        "inputSchema": {"type": "object", "properties": {
            "query": {"type": "string", "description": "问题或关键词，例如「海报字体怎么选」「深色背景配色」"},
            "limit": {"type": "integer", "default": 8, "minimum": 1, "maximum": 20}},
            "required": ["query"]},
    },
    {
        "name": "form_kb_style",
        "description": "查看某一种视觉风格的完整用法：观感、适用场景、字体、配色、布局和常见坑。",
        "inputSchema": {"type": "object", "properties": {"name": {"type": "string", "description": "风格名或 id，例如「编辑刊物风」「dark-tech」"}}, "required": ["name"]},
    },
    {
        "name": "form_kb_effect",
        "description": "查看某一种视觉效果：是什么、怎么做、什么时候用、什么时候不要用、实现成本。",
        "inputSchema": {"type": "object", "properties": {"name": {"type": "string", "description": "效果名或 id，例如「视差」「sticky-stack」"}}, "required": ["name"]},
    },
    {
        "name": "form_kb_recipe",
        "description": "按交付场景（招生海报、活动物料、课程介绍、节日祝福、公众号头图、落地页）取一份可执行配方。",
        "inputSchema": {"type": "object", "properties": {"scene": {"type": "string", "description": "场景名，例如「招生海报」"}}, "required": ["scene"]},
    },
    {
        "name": "form_kb_audit",
        "description": "生成交付前检查清单，共 7 组约 28 条，用于自查设计是否可读、有重点、不拥挤。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "form_kb_catalog",
        "description": "列出知识库里所有风格、效果与主题，用于让用户挑一个方向。",
        "inputSchema": {"type": "object", "properties": {"what": {"type": "string", "enum": ["styles", "effects", "topics"], "default": "styles"}}},
    },
]


def call(name: str, args: dict):
    if name == "form_kb_search":
        return fd.search(args.get("query", ""), int(args.get("limit", 8)))
    if name == "form_kb_style":
        return fd.style_detail(args.get("name", ""))
    if name == "form_kb_effect":
        return fd.effect_detail(args.get("name", ""))
    if name == "form_kb_recipe":
        return fd.recipe_for(args.get("scene", ""))
    if name == "form_kb_audit":
        return fd.audit()
    if name == "form_kb_catalog":
        what = args.get("what", "styles")
        if what == "styles":
            return {"styles": [{"id": s["id"], "name": s["name"], "use": s.get("use")} for s in fd.load("styles")["styles"]]}
        if what == "effects":
            return {"effects": [{"id": e["id"], "name": e["name"], "when": e.get("when")} for e in fd.load("effects")["effects"]]}
        topics = []
        for f in ("typography", "color", "layout"):
            topics += [{"id": t["id"], "title": t["title"]} for t in fd.load(f)["topics"]]
        return {"topics": topics}
    raise ValueError(f"未知工具：{name}")


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        method = msg.get("method")
        msg_id = msg.get("id")
        if method == "initialize":
            reply(msg_id, {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                           "serverInfo": {"name": "form-design-kb", "version": "1.0.0"}})
        elif method == "tools/list":
            reply(msg_id, {"tools": TOOLS})
        elif method == "tools/call":
            params = msg.get("params", {})
            try:
                data = call(params.get("name", ""), params.get("arguments", {}) or {})
                reply(msg_id, {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}]})
            except Exception as exc:  # noqa: BLE001
                reply(msg_id, {"content": [{"type": "text", "text": json.dumps({"error": str(exc)}, ensure_ascii=False)}], "isError": True})
        elif method and method.startswith("notifications/"):
            continue
        elif msg_id is not None:
            reply(msg_id, {"error": {"code": -32601, "message": f"Method not found: {method}"}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
