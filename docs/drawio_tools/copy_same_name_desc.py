# -*- coding: utf-8 -*-
"""把同名国策的既有描述复制到新增国策的 _desc 中。"""
import os, re

MOD = r"C:\Users\12737\Documents\Paradox Interactive\Hearts of Iron IV\mod\modmod"
LOC = os.path.join(MOD, 'localisation', 'KR_Georgia_l_simp_chinese.yml')
GEO = os.path.join(MOD, 'common', 'national_focus', 'georgia.txt')
DOCS = os.path.join(MOD, 'docs')

PREFIXES = ('DF', 'SR', 'SD', 'SF', 'NL', 'ND', 'KM', 'OCC', 'PG', 'ANR', 'SLA')

raw = open(LOC, 'rb').read()
bom = raw.startswith(b'\xef\xbb\xbf')
text = raw.decode('utf-8-sig')
nl = '\r\n' if '\r\n' in text else '\n'
lines = text.split(nl)

pat = re.compile(r'^(\s*)([A-Za-z0-9_.\-]+):\s*"(.*)"\s*$')
entries = []  # (line_index, key, value, indent)
for i, line in enumerate(lines):
    m = pat.match(line)
    if m:
        entries.append((i, m.group(2), m.group(3), m.group(1)))

names = {}   # key -> value（非 _desc）
descs = {}   # key -> value
for i, k, v, ind in entries:
    if k.endswith('_desc'):
        descs[k[:-5]] = v
    else:
        names[k] = v

# 我们的国策 id
t = open(GEO, encoding='utf-8-sig').read()
our_ids = set()
for m in re.finditer(r'(?s)focus\s*=\s*\{\s*id\s*=\s*(GEO_[A-Za-z0-9_]+)', t):
    fid = m.group(1)
    if any(fid.startswith('GEO_%s_' % p) for p in PREFIXES):
        our_ids.add(fid)

PLACEHOLDER = '待补充'
# 建立 名称 -> 可用描述（排除自己、排除占位）
by_name = {}
for k, v in names.items():
    if k in our_ids:
        continue
    d = descs.get(k, '')
    if not d or PLACEHOLDER in d:
        continue
    by_name.setdefault(v, []).append((k, d))

copied = {}
missing = []
for fid in sorted(our_ids):
    if fid not in descs:
        missing.append(fid)
        continue
    name = names.get(fid)
    cands = by_name.get(name, [])
    if cands:
        copied[fid] = cands[0]

# 重写行
by_line = {i: (k, v) for i, k, v, ind in entries}
for i, k, v, ind in entries:
    if k.endswith('_desc') and k[:-5] in copied:
        newv = copied[k[:-5]][1]
        lines[i] = '%s%s: "%s"' % (ind, k, newv)

out = nl.join(lines)
open(LOC, 'w', encoding='utf-8-sig' if bom else 'utf-8', newline='').write(out)

report = []
report.append('新国策数: %d' % len(our_ids))
report.append('复制了描述: %d' % len(copied))
report.append('未复制（仍是占位）: %d' % (len(our_ids) - len(copied)))
report.append('缺失描述键: %d %s' % (len(missing), missing[:5]))
report.append('')
for fid, (src, d) in sorted(copied.items()):
    report.append('%s <- %s : %s' % (fid, src, d[:40].replace('\n', ' ')))
open(os.path.join(DOCS, '_desc_copy.txt'), 'w', encoding='utf-8').write('\n'.join(report))
print('\n'.join(report[:5]))
