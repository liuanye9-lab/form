#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 data/curated-sites.json 同步到单文件站点；不重写其他大数据常量。"""
import argparse, io, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--html', type=Path, default=ROOT / 'site/index.html')
parser.add_argument('--data', type=Path, default=ROOT / 'data/curated-sites.json')
args = parser.parse_args()
rows = json.loads(args.data.read_text(encoding='utf-8'))
# 新增批次放 d/，避免每次改写包含大量历史策展文案的主 JSON。
for batch in sorted((args.data.parent / 'curated-sites.d').glob('*.json')):
    rows.extend(json.loads(batch.read_text(encoding='utf-8')))
items = []
seen = set()
for row in rows:
    key = row['key']
    if key in seen:
        raise SystemExit(f'duplicate key: {key}')
    seen.add(key)
    tags = [row['category'], *row['styles'], *row['scenes']]
    if row.get('repository'):
        tags.extend(['开源', 'Open Source'])
    items.append({
        'key': key,
        'source': 'FORM 精选',
        'title': row['title'],
        'url': row['url'],
        'original_url': row['url'],
        'image': f"assets/curated/{key.removeprefix('curated-')}.webp",
        'published_at': row.get('published_at', '2026-12-26'),
        'category': row['category'],
        'groups': row['groups'],
        'tags': tags,
        'summary': row['summary'],
        'repository': row.get('repository', ''),
        'license': row.get('license', ''),
        'reference_type': row.get('reference_type', ''),
        'source_refs': ['FORM 精选'],
        'collections': [],
        'curated': True,
    })
payload = json.dumps(items, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
block = f'// ===== FORM CURATED: generated from data/curated-sites.json =====\nconst CURATED_DESIGNS={payload};\n// ===== END FORM CURATED ====='
s = args.html.read_text(encoding='utf-8')
pattern = r'// ===== FORM CURATED:.*?// ===== END FORM CURATED ====='
if re.search(pattern, s, flags=re.S):
    s, n = re.subn(pattern, lambda _: block, s, count=1, flags=re.S)
elif 'const KOMBAI_ENTRIES=[];' in s:
    s = s.replace('const KOMBAI_ENTRIES=[];', block + '\nconst KOMBAI_ENTRIES=[];', 1)
else:
    raise SystemExit('cannot find insertion point')

def rep(old, new):
    global s
    if old not in s:
        if new in s:
            return
        raise SystemExit('missing expected code: ' + old[:100])
    if s.count(old) != 1:
        raise SystemExit(f'expected exactly one match, got {s.count(old)}: {old[:100]}')
    s = s.replace(old, new, 1)

rep("const EXTERNAL_ENTRIES=(EXTERNAL_DESIGNS?.items||[]).map(normalizeExternal);\nconst ALL_ENTRIES=[...KOMBAI_ENTRIES,...EXTERNAL_ENTRIES];",
    "const EXTERNAL_ENTRIES=(EXTERNAL_DESIGNS?.items||[]).map(normalizeExternal);\nconst CURATED_ENTRIES=(CURATED_DESIGNS||[]).map(normalizeExternal);\nconst ALL_ENTRIES=[...KOMBAI_ENTRIES,...EXTERNAL_ENTRIES,...CURATED_ENTRIES];")
search_old = "entry.kindName,groupNames,...entry.tags].join(' ').toLowerCase()"
search_new = "entry.kindName,groupNames,entry.summary,entry.repository,entry.license,...entry.tags].join(' ').toLowerCase()"
if search_old in s:
    rep(search_old, search_new)
else:
    rep(search_new, search_new)
rep("const SOURCES=['Kombai Gallery','Land-book','Httpster','One Page Love','Web Design Inspiration'];",
    "const SOURCES=['FORM 精选','Kombai Gallery','Land-book','Httpster','One Page Love','Web Design Inspiration'];")
rep("const SOURCE_INFO={'Kombai Gallery':{short:'Kombai'}",
    "const SOURCE_INFO={'FORM 精选':{short:'FORM 精选'},'Kombai Gallery':{short:'Kombai'}")
rep("const total=()=> (KOMBAI_CATALOG?.total||0)+(EXTERNAL_DESIGNS?.total||0);",
    "const total=()=> (KOMBAI_CATALOG?.total||0)+(EXTERNAL_DESIGNS?.total||0)+(CURATED_DESIGNS?.length||0);")
rep("if(['Minimal','Brutalism','3D','Dark','Colorful','Gradient','Glassmorphism','Retro & Vintage','Futuristic','Experimental','Typography','Illustrative','Photography','Pixel Art','Hand-drawn','Pastel','Monochrome','Green','Blue','Red','Purple'].includes(t))",
    "if(['Minimal','Brutalism','3D','Dark','Colorful','Gradients','Glassmorphism','Retro & Vintage','Futuristic','Experimental','Typography','Typographic','Editorial','Illustrative','Photography','Pixel Art','Hand-drawn','Pastel','Monochrome','Playful','Bold','Product-first','Green','Blue','Red','Purple'].includes(t))")
rep("['定价页','注册页','作品集','电商','博客','关于我们','产品详情','产品列表','招聘页','案例研究','落地页','个人网站','Landing Page','Portfolio','Pricing','Blog','E-commerce']",
    "['定价页','注册页','作品集','电商','博客','关于我们','产品详情','产品列表','招聘页','案例研究','落地页','个人网站','AI 工具','杂志','活动','Landing Page','Portfolio','Pricing','Blog','E-commerce']")
# 外部/精选条目 URL 与来源页相同，不重复显示两个相同按钮。
if "const originalDifferent=entry.source==='FORM 精选'" not in s:
    rep("  const originalDifferent=entry.source==='Kombai Gallery'?(entry.originalUrl&&entry.originalUrl!==entry.page):!!directURL;\n  const primaryURL=entry.source==='Kombai Gallery'?entry.originalUrl:directURL;",
        "  const originalDifferent=entry.source==='Kombai Gallery'?(entry.originalUrl&&entry.originalUrl!==entry.page):!!directURL&&directURL!==entry.page;\n  const primaryURL=entry.source==='Kombai Gallery'?entry.originalUrl:directURL;")
    rep("  const originalDifferent=entry.source==='Kombai Gallery'?(entry.originalUrl&&entry.originalUrl!==entry.page):!!directURL&&directURL!==entry.page;\n  const primaryURL=entry.source==='Kombai Gallery'?entry.originalUrl:directURL;",
        "  const originalDifferent=entry.source==='FORM 精选'||(entry.source==='Kombai Gallery'?(entry.originalUrl&&entry.originalUrl!==entry.page):!!directURL&&directURL!==entry.page);\n  const primaryURL=entry.source==='Kombai Gallery'?entry.originalUrl:(entry.source==='FORM 精选'?entry.originalUrl:directURL);")
rep("<a class=\"action-link ${originalDifferent?'':'primary'}\" href=\"${esc(entry.page)}\" target=\"_blank\" rel=\"noopener noreferrer\"><span>${entry.source==='Kombai Gallery'?'打开原始条目':'查看收录详情'}</span>${icon('external')}</a>",
    "${entry.source==='FORM 精选'?'':`<a class=\"action-link ${originalDifferent?'':'primary'}\" href=\"${esc(entry.page)}\" target=\"_blank\" rel=\"noopener noreferrer\"><span>${entry.source==='Kombai Gallery'?'打开原始条目':'查看收录详情'}</span>${icon('external')}</a>`}")
args.html.write_text(s, encoding='utf-8', newline='\n')
print(f'curated entries: {len(items)}')
print(f'html size: {args.html.stat().st_size:,} bytes')
