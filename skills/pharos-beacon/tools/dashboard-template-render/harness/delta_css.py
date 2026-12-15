import json, glob, re, tinycss2, sys
S = sys.argv[1]
exo = open(S).read()
exo = exo.split('\n\n/* ====== 2. web-dashboard-template')[0]  # bandingkan dengan snapshot Exodus saja
EXO_CLASSES = set(re.findall(r'\.(-?[_a-zA-Z][\w-]*)', exo))
EXO_VARS = set(re.findall(r'(--[\w-]+)\s*:', exo))
EXO_KF = set(re.findall(r'@keyframes\s+([\w-]+)', exo))
sheets = {}
for f in sorted(glob.glob('cap/*.json')):
    for sid, txt in json.load(open(f)).get('css', []):
        sheets.setdefault(txt, sid)
print('sheets', len(sheets), file=sys.stderr)
out, newvars = [], {}
def sel_classes(prelude):
    return set(re.findall(r'\.(-?[_a-zA-Z][\w-]*)', tinycss2.serialize(prelude)))
def walk(rules):
    kept = []
    for r in rules:
        if r.type == 'qualified-rule':
            cls = sel_classes(r.prelude)
            sel = tinycss2.serialize(r.prelude).strip()
            body = tinycss2.serialize(r.content)
            if sel in (':root', ':host', ':root, :host', ':root,:host') or sel.startswith(':root[data-mantine-color-scheme'):
                for m in re.finditer(r'(--[\w-]+)\s*:\s*([^;]+);', body):
                    if m.group(1) not in EXO_VARS: newvars.setdefault(sel, {})[m.group(1)] = m.group(2).strip()
                continue
            if cls - EXO_CLASSES:
                kept.append(r.serialize())
        elif r.type == 'at-rule':
            kw = r.at_keyword.lower()
            if kw in ('media', 'layer', 'supports', 'container') and r.content is not None:
                inner = walk(tinycss2.parse_rule_list(r.content, skip_whitespace=True, skip_comments=True))
                if inner:
                    kept.append('@' + r.at_keyword + tinycss2.serialize(r.prelude) + '{' + '\n'.join(inner) + '}')
            elif kw == 'keyframes':
                name = tinycss2.serialize(r.prelude).strip()
                if name not in EXO_KF: kept.append(r.serialize())
            elif kw == 'layer' and r.content is None:
                pass
    return kept
for txt, sid in sheets.items():
    if sid == "inline": continue
    rules = tinycss2.parse_stylesheet(txt, skip_whitespace=True, skip_comments=True)
    k = walk(rules)
    if k: out.append(f'/* {sid.split("/node_modules/")[-1].split("/src/")[-1][:80]} */\n' + '\n'.join(k))
vb = ''.join(f'{sel}{{' + ''.join(f'{k}:{v};' for k, v in d.items()) + '}\n' for sel, d in newvars.items())
css = vb + '\n'.join(out)
open('delta.css', 'w').write(css)
print(len(css), 'bytes;', sum(len(d) for d in newvars.values()), 'new vars', file=sys.stderr)
