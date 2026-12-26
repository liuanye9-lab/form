#!/usr/bin/env python3
"""FORM Design MCP 服务（stdio · v1.1）。

把 FORM 设计知识库（含 11 条第一性原理小技巧）暴露成 7 个零依赖 MCP 工具：
  form_kb_search     双语加权检索（原则 / 规则 / 风格 / 效果 / 配方一起搜）
  form_kb_principle  查第一性原理与设计小技巧（含四问真懂标准与失效边界）
  form_kb_style      查一种视觉风格的完整用法
  form_kb_effect     查一种视觉效果的做法与适用场景
  form_kb_recipe     按交付场景取可执行配方
  form_kb_audit      交付前检查清单
  form_kb_catalog    列出所有风格 / 效果 / 主题 / 原则 / 配方

协议：JSON-RPC 2.0（NDJSON stdio），完整兼容 initialize / ping / tools/list / tools/call / resources/list / prompts/list。
"""
from __future__ import annotations

import importlib.util
import json
import sys
from importlib.machinery import SourceFileLoader
from pathlib import Path

if hasattr(sys.stdin, "reconfigure"):
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SERVER_VERSION = "1.1.0"
ROOT = Path(__file__).resolve().parent
_loader = SourceFileLoader("form_design", str(ROOT / "bin" / "form-design"))
spec = importlib.util.spec_from_loader("form_design", _loader)
fd = importlib.util.module_from_spec(spec)
_loader.exec_module(fd)

TOOLS = [
    {
        "name": "form_kb_search",
        "description": "用中英文大白话检索 FORM 设计知识库，按相关性返回第一性原理、规则、视觉风格、视觉效果与场景配方。任何设计决策先调用这个。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "问题或关键词，例如「同心圆」「深色背景配色」「Three.js vs Blender」「海报字体」"},
                "limit": {"type": "integer", "default": 8, "minimum": 1, "maximum": 20},
            },
            "required": ["query"],
        },
    },
    {
        "name": "form_kb_principle",
        "description": "查看 FORM 第一性原理与设计小技巧（同心圆、格式塔 2:1、7:5 构图、深色顶光海拔、Three.js vs Blender 选型、人机 Coach 闭环等），包含原理、检查项与失效边界。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "留空返回全部目录；或传关键词/ID，例如「同心圆」「3D」「mk-geometry-concentric」"},
            },
        },
    },
    {
        "name": "form_kb_style",
        "description": "查看某一种视觉风格的完整用法：观感、适用场景、字体、配色、布局和常见坑。",
        "inputSchema": {
            "type": "object",
            "properties": {"name": {"type": "string", "description": "风格名或 id，例如「编辑刊物风」「dark-tech」"}},
            "required": ["name"],
        },
    },
    {
        "name": "form_kb_effect",
        "description": "查看某一种视觉效果：是什么、怎么做、什么时候用、什么时候不要用、实现成本。",
        "inputSchema": {
            "type": "object",
            "properties": {"name": {"type": "string", "description": "效果名或 id，例如「视差」「sticky-stack」"}},
            "required": ["name"],
        },
    },
    {
        "name": "form_kb_recipe",
        "description": "按交付场景（招生海报、活动物料、课程介绍、节日祝福、公众号头图、落地页）取一份可执行配方。",
        "inputSchema": {
            "type": "object",
            "properties": {"scene": {"type": "string", "description": "场景名，例如「招生海报」「落地页」"}},
            "required": ["scene"],
        },
    },
    {
        "name": "form_kb_audit",
        "description": "生成交付前检查清单，共 7 组约 28 条，用于自查设计是否可读、有重点、不拥挤。",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "form_kb_catalog",
        "description": "列出知识库里所有风格、效果、主题、第一性原理或场景配方，用于让用户挑方向。",
        "inputSchema": {
            "type": "object",
            "properties": {
                "what": {
                    "type": "string",
                    "enum": ["styles", "effects", "topics", "principles", "recipes"],
                    "default": "styles",
                }
            },
        },
    },
]


def call(name: str, args: dict):
    if name == "form_kb_search":
        return fd.search(args.get("query", ""), int(args.get("limit", 8)))
    if name == "form_kb_principle":
        return fd.principle_detail(args.get("name", ""))
    if name == "form_kb_style":
        return fd.style_detail(args.get("name", ""))
    if name == "form_kb_effect":
        return fd.effect_detail(args.get("name", ""))
    if name == "form_kb_recipe":
        return fd.recipe_for(args.get("scene", ""))
    if name == "form_kb_audit":
        return fd.audit()
    if name == "form_kb_catalog":
        return fd.catalog(args.get("what", "styles"))
    raise ValueError(f"未知工具：{name}")


def send_json(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def reply_result(msg_id, result: dict) -> None:
    send_json({"jsonrpc": "2.0", "id": msg_id, "result": result})


def reply_error(msg_id, code: int, message: str) -> None:
    send_json({"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}})


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict):
            continue
        method = msg.get("method")
        msg_id = msg.get("id")

        if method == "initialize":
            req_ver = (msg.get("params") or {}).get("protocolVersion") or "2024-11-05"
            reply_result(msg_id, {
                "protocolVersion": req_ver,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "form-design-kb", "version": SERVER_VERSION},
            })
        elif method == "ping":
            reply_result(msg_id, {})
        elif method == "tools/list":
            reply_result(msg_id, {"tools": TOOLS})
        elif method == "resources/list":
            reply_result(msg_id, {"resources": []})
        elif method == "prompts/list":
            reply_result(msg_id, {"prompts": []})
        elif method == "tools/call":
            params = msg.get("params") or {}
            try:
                data = call(params.get("name", ""), params.get("arguments") or {})
                reply_result(msg_id, {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}]})
            except Exception as exc:  # noqa: BLE001
                reply_result(msg_id, {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)}, ensure_ascii=False)}],
                    "isError": True,
                })
        elif method and method.startswith("notifications/"):
            continue
        elif msg_id is not None:
            reply_error(msg_id, -32601, f"Method not found: {method}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
