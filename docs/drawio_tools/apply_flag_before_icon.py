# -*- coding: utf-8 -*-
"""补注册“经济旗帜在前，政治紧随其后”图标到 GEO_chance_flag_before。"""
import os, re, shutil
MOD = r"C:\Users\12737\Documents\Paradox Interactive\Hearts of Iron IV\mod\modmod"
SRC = r"C:\Users\12737\Downloads\经济旗帜在前，政治紧随其后.png"
GFX = os.path.join(MOD, 'interface', 'KXX_GEO_goals.gfx')
GEO = os.path.join(MOD, 'common', 'national_focus', 'georgia.txt')
ICON_DIR = os.path.join(MOD, 'gfx', 'interface', 'goals', 'KXX_GEO')
FID = 'GEO_chance_flag_before'
SUFFIX = 'chance_flag_before'
ICON = 'GFX_GEO_' + SUFFIX
assert os.path.isfile(SRC)
shutil.copy2(SRC, os.path.join(ICON_DIR, 'GEO_%s.png' % SUFFIX))

path = 'gfx/interface/goals/KXX_GEO/GEO_%s.png' % SUFFIX
L = []
L.append('\tSpriteType = {')
L.append('\t\tname = "%s"' % ICON)
L.append('\t\ttexturefile = "%s"' % path)
L.append('\t}')
L.append('\tSpriteType = {')
L.append('\t\tname = "%s_shine"' % ICON)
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
block = '\n'.join(L)

raw = open(GFX, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
gfx = raw.decode('utf-8-sig')
assert ('name = "%s"' % ICON) not in gfx, 'sprite 已存在'
stripped = gfx.rstrip()
assert stripped.endswith('}')
new_gfx = stripped[:-1].rstrip('\n') + '\n' + block + '\n}\n'
open(GFX, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + new_gfx.encode('utf-8'))

raw = open(GEO, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
geo = raw.decode('utf-8-sig')
pat = re.compile(r'(?s)(\tfocus\s*=\s*\{\s*id\s*=\s*' + re.escape(FID) + r'.*?)(\n\t\ticon\s*=\s*)(\S+)')
m = pat.search(geo)
assert m, '未找到国策'
old = m.group(3)
geo = geo[:m.start()] + m.group(1) + m.group(2) + ICON + geo[m.end():]
open(GEO, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + geo.encode('utf-8'))
print('done:', FID, old, '->', ICON)
