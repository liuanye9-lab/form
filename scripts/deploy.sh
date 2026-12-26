#!/usr/bin/env bash
# FORM 一键部署（在持有 lay-ecs-key.pem 的机器上执行，如 Mac）
# 用法：bash scripts/deploy.sh            # 部署 site/index.html
#       bash scripts/deploy.sh --rollback # 回滚到上一个 release
set -euo pipefail
cd "$(dirname "$0")/.."
HOST="${FORM_SSH_HOST:-lay-aliyun}"
ROOT=/var/www/form.lay28.top
if [[ "${1:-}" == "--rollback" ]]; then
  ssh "$HOST" "cd $ROOT/releases && prev=\$(ls -1 | sort | tail -2 | head -1) && ln -sfn releases/\$prev $ROOT/current.next && mv -Tf $ROOT/current.next $ROOT/current && echo rolled-back-to \$prev"
  exit 0
fi
# 门禁：先过回归
if command -v pwsh >/dev/null 2>&1; then pwsh -NoProfile -File tests/regression.ps1 -Html site/index.html; else echo "skip regression (pwsh missing)"; fi
TS=$(date -u +%Y%m%dT%H%M%SZ)
ssh "$HOST" "mkdir -p $ROOT/releases/$TS"
scp site/index.html "$HOST:$ROOT/releases/$TS/index.html"
if [[ -d site/assets ]]; then
  scp -r site/assets "$HOST:$ROOT/releases/$TS/assets"
  ssh "$HOST" "find $ROOT/releases/$TS/assets -type d -exec chmod 755 {} + && find $ROOT/releases/$TS/assets -type f -exec chmod 644 {} +"
fi
ssh "$HOST" "ln -sfn releases/$TS $ROOT/current.next && mv -Tf $ROOT/current.next $ROOT/current && cd $ROOT/releases && ls -1 | sort | head -n -5 | xargs -r -I{} rm -rf {} && readlink $ROOT/current"
echo "live: https://form.lay28.top/"