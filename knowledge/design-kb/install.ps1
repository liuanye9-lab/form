# FORM Design Knowledge Base 一键安装（Windows PowerShell）
$ErrorActionPreference = "Stop"
$Src = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillDir = Join-Path $HOME ".agents\skills\form-design"
$BinDir = Join-Path $HOME ".local\bin"

New-Item -ItemType Directory -Force -Path $SkillDir, $BinDir | Out-Null
Copy-Item -Recurse -Force -Path (Join-Path $Src "SKILL.md"), (Join-Path $Src "AGENT-HANDBOOK.md"), (Join-Path $Src "knowledge"), (Join-Path $Src "bin"), (Join-Path $Src "mcp_server.py") -Destination $SkillDir

# Create lightweight wrapper in ~/.local/bin
$Wrapper = Join-Path $BinDir "form-design.cmd"
"@echo off`r`npython `"$Src\bin\form-design`" %*" | Set-Content -Path $Wrapper -Encoding ASCII

$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($UserPath -notlike "*$BinDir*") {
  [Environment]::SetEnvironmentVariable("Path", "$UserPath;$BinDir", "User")
  $env:Path = "$env:Path;$BinDir"
}

Write-Host "FORM Design KB v1.1 安装完成" -ForegroundColor Green
Write-Host "  CLI    $Wrapper"
Write-Host "  Skill  $SkillDir"
Write-Host "  MCP    python `"$Src\mcp_server.py`""
Write-Host ""
python (Join-Path $Src "bin\form-design") doctor --pretty
Write-Host ""
Write-Host "Claude Code 一行接入 MCP：" -ForegroundColor Cyan
Write-Host "  claude mcp add --transport stdio form-design -- python `"$Src\mcp_server.py`""
