# -*- coding: utf-8 -*-
"""把 Downloads/欧亚 的 19 个 PNG 注册为 GFX_GEO_eurasia_* 并实装到格鲁吉亚国策树。"""
import os, re, shutil

MOD = r"C:\Users\12737\Documents\Paradox Interactive\Hearts of Iron IV\mod\modmod"
SRC = r"C:\Users\12737\Downloads\欧亚"
GFX = os.path.join(MOD, 'interface', 'KXX_GEO_goals.gfx')
GEO = os.path.join(MOD, 'common', 'national_focus', 'georgia.txt')
ICON_DIR = os.path.join(MOD, 'gfx', 'interface', 'goals', 'KXX_GEO')
DOCS = os.path.join(MOD, 'docs')

# 图标文件名 -> 国策 id 后缀
MAP = {
    '1917与1912同样伟大': 'eurasia_honor_1912_1917',
    'Alitalia的召唤': 'eurasia_new_identity',
    '一种新的共聚性': 'eurasia_against_communism',
    '万岁': 'eurasia_bolshevik_lessons',
    '为革命，为俄罗斯': 'eurasia_ancestors',
    '伊凡雷帝': 'eurasia_centralism',
    '和谐劳动之国': 'eurasia_slavic_unity',
    '彼得大帝': 'eurasia_silence_exploiters',
    '斯基泰欧亚思想': 'eurasia_heritage',
    '无产阶级创世纪': 'eurasia_ancient_call',
    '曲曲死亡射线': 'eurasia_against_nobility',
    '未来主义狂热的终结': 'eurasia_exploited_brothers',
    '欧亚主义试验场': 'eurasia_eurasian_experiment',
    '欧亚民族的布尔什维克主义': 'eurasia_avantgarde',
    '民族主义新方向': 'eurasia_radical_ideas',
    '社会主义帝国': 'eurasia_dual_identity',
    '红色伯爵': 'eurasia_echoes',
    '超越城乡之分': 'eurasia_strangle_enemy',
    '革命苦行': 'eurasia_heart',
}

missing = [k for k in MAP if not os.path.isfile(os.path.join(SRC, k + '.png'))]
assert not missing, '缺少图标文件: %s' % missing
assert os.path.isdir(ICON_DIR)

# 1) 复制图标
copied = []
for cn, suffix in MAP.items():
    dst_name = 'GEO_%s.png' % suffix
    dst = os.path.join(ICON_DIR, dst_name)
    shutil.copy2(os.path.join(SRC, cn + '.png'), dst)
    copied.append(dst_name)

# 2) 生成并追加 sprite 定义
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

gfx_text = open(GFX, encoding='utf-8-sig').read()
existing = set(re.findall(r'name\s*=\s*"(GFX_GEO_[A-Za-z0-9_]+)"', gfx_text))
new_sprites = ['GFX_GEO_%s' % s for s in MAP.values()]
clash = [n for n in new_sprites if n in existing or (n + '_shine') in existing]
assert not clash, 'sprite 名称冲突: %s' % clash

stripped = gfx_text.rstrip()
assert stripped.endswith('}')
body = stripped[:-1].rstrip('\n')
blocks = '\n\n'.join(sprite_pair(s) for s in MAP.values())
gfx_new = body + '\n' + blocks + '\n}\n'
open(GFX, 'w', encoding='utf-8', newline='\n').write(gfx_new)

# 3) 更新国策 icon 字段
geo_text = open(GEO, encoding='utf-8-sig').read()
changed = []
for cn, suffix in MAP.items():
    fid = 'GEO_' + suffix
    pat = re.compile(r'(?s)(\tfocus\s*=\s*\{\s*id\s*=\s*' + re.escape(fid) + r'.*?)(\n\t\ticon\s*=\s*)(\S+)')
    m = pat.search(geo_text)
    assert m, '焦点未找到: %s' % fid
    mew = m.group(1) + m.group(2) + 'GFX_GEO_' + suffix
    if m.group(3) != 'GFX_GEO_' + suffix:
        changed.append((fid, m.group(3), 'GFX_GEO_' + suffix))
    geo_text = geo_text[:m.start()] + mew + geo_text[m.end():]

open(GEO, 'w', encoding='utf-8-sig', newline='\n').write(geo_text)

report = ['copied icons: %d' % len(copied),
          'sprite pairs added: %d' % len(MAP),
          'focus icons changed: %d' % len(changed)]
for fid, old, new in changed:
    report.append('%s: %s -> %s' % (fid, old, new))
open(os.path.join(DOCS, '_eurasia_apply.txt'), 'w', encoding='utf-8').write('\n'.join(report))
print('\n'.join(report[:4]))
