# -*- coding: utf-8 -*-
import os, re
MOD = r'C:\Users\12737\Documents\Paradox Interactive\Hearts of Iron IV\mod\modmod'
gfx_path = os.path.join(MOD, 'interface', 'KXX_GEO_goals.gfx')
gfx = open(gfx_path, encoding='utf-8-sig').read()
geo = open(os.path.join(MOD, 'common', 'national_focus', 'georgia.txt'), encoding='utf-8-sig').read()
sprites = re.findall(r'name\s*=\s*"(GFX_GEO_eurasia_[A-Za-z0-9_]+)"', gfx)
base = sorted(set(s for s in sprites if not s.endswith('_shine')))
shine = sorted(set(s for s in sprites if s.endswith('_shine')))
missing_tex = []
for m in re.finditer(r'SpriteType\s*=\s*\{([^{}]*)\}', gfx):
    body = m.group(1)
    nm = re.search(r'name\s*=\s*"([^"]+)"', body)
    tx = re.search(r'texturefile\s*=\s*"([^"]+)"', body)
    if nm and tx and nm.group(1).startswith('GFX_GEO_eurasia_'):
        if not os.path.isfile(os.path.join(MOD, tx.group(1).replace('/', os.sep))):
            missing_tex.append(tx.group(1))
icons = re.findall(r'icon\s*=\s*(GFX_GEO_eurasia_[A-Za-z0-9_]+)', geo)
all_sprites = set(re.findall(r'name\s*=\s*"([^"]+)"', gfx))
bad_refs = [i for i in icons if i not in all_sprites]
res = [
    'sprite_types=%d' % len(re.findall(r'SpriteType\s*=', gfx)),
    'eurasia_base=%d shine=%d' % (len(base), len(shine)),
    'missing_textures=%d %s' % (len(missing_tex), missing_tex[:3]),
    'focus_eurasia_icon_refs=%d bad_refs=%d %s' % (len(icons), len(bad_refs), bad_refs[:3]),
    'gfx_braces=%d/%d' % (gfx.count('{'), gfx.count('}')),
    'geo_braces=%d/%d' % (geo.count('{'), geo.count('}')),
]
open(os.path.join(MOD, 'docs', '_eurasia_check.txt'), 'w', encoding='utf-8').write('\n'.join(res))
print('\n'.join(res))
