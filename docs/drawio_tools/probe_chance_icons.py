# -*- coding: utf-8 -*-
import os, re
MOD = r'C:\Users\12737\Documents\Paradox Interactive\Hearts of Iron IV\mod\modmod'
SRC = r'C:\Users\12737\Downloads\技官'
icons = sorted(os.path.splitext(f)[0] for f in os.listdir(SRC) if f.lower().endswith('.png'))
loc = open(os.path.join(MOD, 'localisation', 'KR_Georgia_l_simp_chinese.yml'), encoding='utf-8-sig').read()
pat = re.compile(r'(?m)^\s*([A-Za-z0-9_.\-]+):\s*"(.*)"\s*$')
names = {}
for m in pat.finditer(loc):
    k, v = m.group(1), m.group(2).strip().strip('"')
    if not k.endswith('_desc'):
        names[k] = v
g = open(os.path.join(MOD, 'common', 'national_focus', 'georgia.txt'), encoding='utf-8-sig').read()
cur = {}
for m in re.finditer(r'(?s)\tfocus\s*=\s*\{.*?\n\t\}', g):
    b = m.group(0)
    f = re.search(r'\bid\s*=\s*([A-Za-z0-9_]+)', b)
    ic = re.search(r'(?m)^\t\ticon\s*=\s*(\S+)', b)
    if f:
        cur[f.group(1)] = ic.group(1) if ic else '-'
out = []
for ic in icons:
    hits = [k for k, v in names.items() if v == ic]
    out.append('%s -> %s' % (ic, hits if hits else 'NO EXACT MATCH'))
    for h in hits:
        out.append('    focus=%s current=%s' % (h, cur.get(h, '?')))
open(os.path.join(MOD, 'docs', '_chance_map2.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('matched', sum(1 for l in out if '->' in l and 'NO EXACT' not in l), 'of', len(icons))
