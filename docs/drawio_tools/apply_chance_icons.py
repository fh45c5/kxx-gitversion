# -*- coding: utf-8 -*-
"""把 Downloads/技官 的 18 个 PNG 注册为 GFX_GEO_chance_* 并实装到格鲁吉亚国策树。"""
import os, re, shutil

MOD = r"C:\Users\12737\Documents\Paradox Interactive\Hearts of Iron IV\mod\modmod"
SRC = r"C:\Users\12737\Downloads\技官"
GFX = os.path.join(MOD, 'interface', 'KXX_GEO_goals.gfx')
GEO = os.path.join(MOD, 'common', 'national_focus', 'georgia.txt')
ICON_DIR = os.path.join(MOD, 'gfx', 'interface', 'goals', 'KXX_GEO')
LOC = os.path.join(MOD, 'localisation', 'KR_Georgia_l_simp_chinese.yml')
DOCS = os.path.join(MOD, 'docs')

# 图标文件名 -> 国策 id
MAP_ID = {
    '培养社会主义建设者': 'GEO_chance_socialist_builders',
    '塑造管理阶层': 'GEO_chance_politics_first',
    '工业齿轮永不停息': 'GEO_chance_gears',
    '布尔什维克掌握技术': 'GEO_chance_efficiency',
    '成立最高国民经济苏维埃': 'GEO_chance_industrial_drive',
    '技官公司式效率': 'GEO_chance_relentless_machine',
    '新布尔什维克英雄': 'GEO_chance_socialist_heroism',
    '新神黎明': 'GEO_chance_dawn_new_god',
    '格鲁吉亚，达到一个目的的一种手段': 'GEO_chance_technocracy',
    '汲取群众智慧': 'GEO_chance_vertical_control',
    '激发无产阶级潜能': 'GEO_chance_worker_reform',
    '群山之燃烧心脏': 'GEO_chance_burning_heart',
    '诸神黄昏之后': 'GEO_chance_after_ragnokok',
    '谢尔戈的第二次机会': 'GEO_chance_second_chance',
    '超越资产阶级道德': 'GEO_chance_beyond_moral',
    '铭记柯巴的殉难': 'GEO_chance_technocrats',
    '革命于枪口所向': 'GEO_chance_tiger_wolf',
    '高加索全面电气化': 'GEO_chance_transform_mountains',
}

missing = [k for k in MAP_ID if not os.path.isfile(os.path.join(SRC, k + '.png'))]
assert not missing, '缺少图标: %s' % missing
assert os.path.isdir(ICON_DIR)

# 1) 复制图标
for cn, fid in MAP_ID.items():
    suffix = fid[4:]  # 去掉 GEO_
    shutil.copy2(os.path.join(SRC, cn + '.png'), os.path.join(ICON_DIR, 'GEO_%s.png' % suffix))


def sprite_pair(suffix):
    path = 'gfx/interface/goals/KXX_GEO/GEO_%s.png' % suffix
    L = []
    L.append('\tSpriteType = {')
    L.append('\t\tname = "GFX_GEO_%s"' % suffix)
    L.append('\t\ttexturefile = "%s"' % path)
    L.append('\t}')
    L.append('\tSpriteType = {')
    L.append('\t\tname = "GFX_GEO_%s_shine"' % suffix)
    L.append('\t\ttexturefile = "%s"' % path)
    L.append('\t\teffectFile = "gfx/FX/buttonstate.lua"')
    for rot in ('-90.0', '90.0'):
        L.append('\t\tanimation = {')
        L.append('\t\t\tanimationmaskfile = "%s"' % path)
        L.append('\t\t\tanimationtexturefile = "gfx/interface/goals/shine_overlay.dds"')
        L.append('\t\t\tanimationrotation = %s' % rot)
        L.append('\t\t\tanimationlooping = no')
        L.append('\t\t\tanimationtime = 0.75')
        L.append('\t\t\tanimationdelay = 0')
        L.append('\t\t\tanimationblendmode = "add"')
        L.append('\t\t\tanimationtype = "scrolling"')
        L.append('\t\t\tanimationrotationoffset = { x = 0.0 y = 0.0 }')
        L.append('\t\t\tanimationtexturescale = { x = 1.0 y = 1.0 }')
        L.append('\t\t}')
    L.append('\t}')
    return '\n'.join(L)


# 2) 追加 sprite 定义
raw_gfx = open(GFX, 'rb').read()
bom_gfx = raw_gfx.startswith(b'\xef\xbb\xbf')
gfx_text = raw_gfx.decode('utf-8-sig')
existing = set(re.findall(r'name\s*=\s*"(GFX_GEO_[A-Za-z0-9_]+)"', gfx_text))
new_sprites = ['GFX_GEO_%s' % fid[4:] for fid in MAP_ID.values()]
clash = [n for n in new_sprites if n in existing or (n + '_shine') in existing]
assert not clash, '名称冲突: %s' % clash
stripped = gfx_text.rstrip()
assert stripped.endswith('}')
body = stripped[:-1].rstrip('\n')
blocks = '\n\n'.join(sprite_pair(fid[4:]) for fid in MAP_ID.values())
gfx_new = body + '\n' + blocks + '\n}\n'
open(GFX, 'wb').write((b'\xef\xbb\xbf' if bom_gfx else b'') + gfx_new.encode('utf-8'))

# 3) 更新国策 icon
raw_geo = open(GEO, 'rb').read()
bom_geo = raw_geo.startswith(b'\xef\xbb\xbf')
geo_text = raw_geo.decode('utf-8-sig')
changed = []
for cn, fid in MAP_ID.items():
    suffix = fid[4:]
    pat = re.compile(r'(?s)(\tfocus\s*=\s*\{\s*id\s*=\s*' + re.escape(fid) + r'.*?)(\n\t\ticon\s*=\s*)(\S+)')
    m = pat.search(geo_text)
    assert m, '未找到国策: %s' % fid
    new_icon = 'GFX_GEO_' + suffix
    if m.group(3) != new_icon:
        changed.append((fid, m.group(3), new_icon))
    geo_text = geo_text[:m.start()] + m.group(1) + m.group(2) + new_icon + geo_text[m.end():]
open(GEO, 'wb').write((b'\xef\xbb\xbf' if bom_geo else b'') + geo_text.encode('utf-8'))

report = ['copied icons: %d' % len(MAP_ID), 'sprite pairs added: %d' % len(MAP_ID),
          'focus icons changed: %d' % len(changed)]
for fid, old, new in changed:
    report.append('%s: %s -> %s' % (fid, old, new))
open(os.path.join(DOCS, '_chance_apply.txt'), 'w', encoding='utf-8').write('\n'.join(report))
print('\n'.join(report[:3]))
