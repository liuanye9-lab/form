#!/usr/bin/env bash
# FORM Design Knowledge Base 一键安装（macOS / Linux）
# 自动安装 CLI、Agent Skill，运行 doctor 自检并打印带真实绝对路径的 MCP 配置
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
SKILL_DIR="${HOME}/.agents/skills/form-design"

mkdir -p "$BIN_DIR" "$SKILL_DIR"
chmod +x "$SRC/bin/form-design" "$SRC/mcp_server.py"
ln -sf "$SRC/bin/form-design" "$BIN_DIR/form-design"
cp -R "$SRC/SKILL.md" "$SRC/AGENT-HANDBOOK.md" "$SRC/knowledge" "$SRC/bin" "$SRC/mcp_server.py" "$SKILL_DIR/" 2>/dev/null || true

echo "✓ FORM Design KB v1.1 安装完成"
echo "  CLI     $BIN_DIR/form-design"
echo "  Skill   $SKILL_DIR"
echo "  MCP     python3 $SRC/mcp_server.py"
echo

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo "提示：如终端提示找不到命令，请加入 PATH："; echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""; echo ;;
esac

echo "1) 自检："
python3 "$SRC/bin/form-design" doctor --pretty | grep -E '"ok"|"version"|"search_smoke_ok"' || true
echo
echo "2) Claude Code 一行接入 MCP："
echo "  claude mcp add --transport stdio form-design -- python3 \"$SRC/mcp_server.py\""
echo
echo "3) 其他客户端查看完整 JSON 配置："
echo "  form-design mcp-config --client cursor"
