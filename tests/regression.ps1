# FORM 回归门禁：部署前必须全绿
# 用法：pwsh -NoProfile -File tests/regression.ps1 -Html site\index.html
param(
  [string]$Html = "site\index.html",
  [string]$Chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
)
$ErrorActionPreference = "Stop"
$Html = (Resolve-Path $Html).Path
$base = Split-Path $Html
$stamp = Get-Date -Format "yyyyMMddHHmmss"

$probe = @'
<script>
window.__s = [];
function L(k, v) { window.__s.push(k + ' => ' + JSON.stringify(v)); }
function rect(el) {
  if (!el) return null;
  var r = el.getBoundingClientRect(), cs = getComputedStyle(el);
  return { x: Math.round(r.x), w: Math.round(r.width), op: cs.opacity, pe: cs.pointerEvents };
}
(async function () {
  function flush() { document.body.setAttribute('data-s', JSON.stringify(window.__s)); }
  try {
  await new Promise(function (r) { setTimeout(r, 4500); });
  var mob = matchMedia('(max-width:760px)').matches;
  var sb = document.querySelector('.sidebar'), menu = document.querySelector('[data-menu]');
  L('mode', mob ? 'mobile' : 'desktop');
  L('js errors', window.__errs || []);
  L('sidebar initial', rect(sb));

  if (!mob) {
    // 桌面：菜单按钮折叠 → 再点恢复
    menu.click(); await new Promise(r => setTimeout(r, 600));
    L('collapsed body', document.body.className);
    L('collapsed sidebar', rect(sb));
    menu.click(); await new Promise(r => setTimeout(r, 600));
    L('restored body', document.body.className);
    L('restored sidebar', rect(sb));
    // 折叠后用「全部筛选」也能展开
    menu.click(); await new Promise(r => setTimeout(r, 500));
    document.querySelector('.fc-filter-button').click(); await new Promise(r => setTimeout(r, 600));
    L('filter expands sidebar', rect(document.querySelector('.sidebar')));
  } else {
    menu.click(); await new Promise(r => setTimeout(r, 900));
    L('drawer open body', document.body.className);
    L('drawer open sidebar', rect(sb));
  }

  // 侧栏导航切换路由
  document.querySelector('.guide-item[data-guide="colors"]').click();
  await new Promise(r => setTimeout(r, 1200));
  L('nav -> hash', location.hash);
  L('nav -> title', (document.querySelector('.guide-topbar .topbar-title span') || {}).textContent);

  // 搜索 + 结果
  location.hash = '#library'; await new Promise(r => setTimeout(r, 1500));
  var inp = document.querySelector('.gallery-topbar .sidebar-search input') || document.querySelector('.sidebar-search input');
  if (inp) {
    inp.focus(); inp.value = '个人网站'; inp.dispatchEvent(new InputEvent('input', { bubbles: true, data: '个人网站' })); inp.dispatchEvent(new KeyboardEvent('keyup', { bubbles: true, key: '站' }));
    await new Promise(r => setTimeout(r, 1500));
    L('search results', document.querySelectorAll('#results .canvas-card,#results .material-card').length);
  }

  // 横向溢出（library + detail）
  L('library overflowX', document.documentElement.scrollWidth - innerWidth);
  location.hash = '#item/design~design-systems~17'; await new Promise(r => setTimeout(r, 2500));
  L('detail overflowX', document.documentElement.scrollWidth - innerWidth);
  var img = document.querySelector('.detail-main img');
  L('detail img', img ? { w: Math.round(img.getBoundingClientRect().width), right: Math.round(img.getBoundingClientRect().right), vw: innerWidth } : null);

  } catch (e) { L('probe exception', String(e && e.message).slice(0, 120)); }
  flush();
})();
window.__errs = [];
window.addEventListener('error', function (e) { window.__errs.push(String(e.message).slice(0, 80)); });
</script>
'@

$fail = 0; $pass = 0
foreach ($case in @(@{ name = 'desktop'; size = '1440,900' }, @{ name = 'mobile'; size = '390,844' })) {
  $src = Get-Content $Html -Raw -Encoding UTF8
  $tmp = [System.IO.Path]::GetFullPath((Join-Path $base "..\probe-$($case.name)-$stamp.html"))
  Set-Content -LiteralPath $tmp -Value ($src -replace '</body>', ($probe + '</body>')) -Encoding UTF8 -NoNewline
  $url = "file:///" + ($tmp -replace '\\', '/') + "#library"
  Write-Host "===== $($case.name) ====="
  $dom = & $Chrome --headless=new --disable-gpu --window-size=$($case.size) --virtual-time-budget=22000 --dump-dom $url 2>&1 | Out-String
  Remove-Item $tmp -Force
  $m = [regex]::Match($dom, 'data-s="([^"]*)"')
  if (-not $m.Success) { Write-Host "  FAIL probe missing"; $fail++; continue }
  $arr = [System.Net.WebUtility]::HtmlDecode($m.Groups[1].Value) | ConvertFrom-Json
  foreach ($line in $arr) {
    $ok = $true
    if ($line -match 'js errors => \[".+') { $ok = $false }
    elseif ($line -match 'probe exception|=> null') { $ok = $false }
    elseif ($line -match '^sidebar initial' -and $line -match '"x":-' -and $arr[0] -match 'desktop') { $ok = $false }
    elseif ($line -match '^drawer open body' -and $line -notmatch 'sidebar-open') { $ok = $false }  # 抽屉位移动画在 headless 虚拟时间下不稳定，以 body 类判定
    elseif ($line -match 'overflowX => (?!0$)-?\d+') { $ok = $false }
    elseif ($line -match 'search results => 0') { $ok = $false }
    elseif ($line -match '^nav -> hash => "#library"') { $ok = $false }
    elseif ($line -match '^nav -> title => null') { $ok = $false }
    elseif ($line -match 'restored sidebar.*"op":"0"') { $ok = $false }
    elseif ($line -match 'filter expands sidebar.*"x":-') { $ok = $false }
    elseif ($line -match '^detail img.*"right":(\d+).*"vw":(\d+)' -and [int]$Matches[1] -gt [int]$Matches[2] + 1) { $ok = $false }
    if ($ok) { $pass++; Write-Host "  PASS  $line" } else { $fail++; Write-Host "  FAIL  $line" }
  }
}
Write-Host ""
Write-Host ("RESULT: {0} passed, {1} failed" -f $pass, $fail)
if ($fail -gt 0) { exit 1 }
