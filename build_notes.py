# Builds the Formbot notes overlay data for the two interactive manuals.
# Usage: python3 build_notes.py OUT_DIR FORMBOT_README LANG [I18N_JSON]
#   OUT_DIR        offline site (index.html = Trident, stealthburner/index.html = Stealthburner)
#   FORMBOT_README FORMBOT/Voron-Trident "Build Notes/README.md"
#   LANG           en | fr
#   I18N_JSON      translations + extra remarks (fr only)
import sys, re, json, html, hashlib

out, readme, lang = sys.argv[1], sys.argv[2], sys.argv[3]
i18n = json.load(open(sys.argv[4], encoding='utf-8')) if len(sys.argv) > 4 else {}
T = i18n.get('notes', {})
UI = i18n.get('ui', {})
md = open(readme, encoding='utf-8').read().replace('\r\n', '\n')

# ---------- Interactive manuals: step lists ----------
def load_steps(path):
    h = open(path, encoding='utf-8').read()
    i = h.find('"steps":[')
    if i < 0:
        sys.exit('ERROR: step list not found in ' + path + ' (the manual changed format)')
    steps, _ = json.JSONDecoder().raw_decode(h[i + 8:])
    return h, steps

MAN = {'tri': out + '/index.html', 'sb': out + '/stealthburner/index.html'}
SITE = {k: load_steps(p) for k, p in MAN.items()}
IDS = {k: [s['id'] for s in SITE[k][1]] for k in MAN}

def steps_on_pages(man, pages):
    r = []
    for s in SITE[man][1]:
        lo, hi = min(s['pages']), max(s['pages'])
        if any(lo <= p <= hi for p in pages):
            r.append(s['id'])
    return r

# ---------- Markdown (the small subset Formbot uses) ----------
def inline(t):
    t = t.replace('\\_', '\x00')
    parts = re.split(r'(\[[^\]]+\]\([^)]+\))', t)
    o = []
    for p in parts:
        m = re.fullmatch(r'\[([^\]]+)\]\(([^)]+)\)', p)
        if m:
            o.append('<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(m.group(2), True), fmt(m.group(1))))
        else:
            o.append(fmt(p))
    return ''.join(o).replace('\x00', '_')

def fmt(t):
    t = html.escape(t, False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'(?<![\w])_(.+?)_(?![\w])', r'<i>\1</i>', t)
    return t

def render(body):
    paras = [p.strip() for p in re.split(r'\n\s*\n', body) if p.strip()]
    o = []
    for p in paras:
        ls = p.split('\n')
        items = [l[2:] for l in ls if l.startswith('- ')]
        head = [l for l in ls if not l.startswith('- ')]
        if items and all(l.startswith('- ') for l in ls[len(head):]):
            if head: o.append('<p>%s</p>' % inline(' '.join(head)))
            o.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(i) for i in items))
        else:
            o.append('<p>%s</p>' % inline(' '.join(ls)))
    return ''.join(o)

def digest(s):
    return hashlib.sha1(' '.join(s.split()).encode()).hexdigest()[:10]

# ---------- Parse the Formbot notes ----------
lines = md.split('\n')
sections, intro, cur = [], [], None
for ln in lines:
    if ln.startswith('### '):
        cur = {'head': ln[4:].strip(), 'body': []}
        sections.append(cur)
    elif ln.startswith('#### '):
        sections.append({'head': '__final__', 'body': [ln[5:].strip()]})
        cur = None
    elif ln.startswith('## '):
        cur = None if sections else cur
    elif cur is not None:
        cur['body'].append(ln)
    elif not sections:
        intro.append(ln)

# Formbot's Stealthburner page numbers come from an older Stealthburner manual
# edition, so those notes are placed by content. Notes without page numbers too.
PLACE = {
    'P. 13 Stealthburner manual:': {'sb': ['cw-pcb-inserts']},
    'P. 14 Stealthburner manual:': {'sb': ['cw-anchor-inserts']},
    'P. 30 Stealthburner manual:': {'sb': ['cw-tension', 'cw-mesh']},
    'P. 31 Stealthburner manual:': {'sb': ['cw-anchor', 'cw-anchor-2']},
    'P. 34 Stealthburner manual:': {'sb': ['cw-cover-post', 'cw-cover']},
    'P. 36-43 Stealthburner manual:': {'sb': ['hm-markings', 'hm-hotend', 'hm-hotend-in', 'hm-rear', 'hm-hotend-screws']},
    'P. 46-51 Stealthburner manual:': {'sb': ['sh-led-wiring', 'sh-logo-led', 'sh-nozzle-leds', 'sh-carrier', 'sh-led-routing']},
    'P. 53 Stealthburner manual:': {'sb': ['sh-hotend-fan']},
    'P. 56 Stealthburner manual:': {'sb': ['sh-blower']},
    'P. 58 Stealthburner manual:': {'sb': ['cw-pcb', 'finale'], 'tri': ['sb-build']},
    'P. 02 SB2209 manual:': {'sb': ['sh-blower', 'finale'], 'tri': ['sb-build']},
    'P. 24 SB2209 manual:': {'sb': ['finale', 'mt-cw'], 'tri': ['sb-build', 'sb-mount']},
    'Cartographer:': {'sb': ['xc-probe', 'xc-probe-height'], 'tri': ['sb-mount']},
    'RGB LED strips:': {'tri': ['pn-tnuts']},
    'USB camera:': {'tri': ['pn-tnuts']},
    'Nevermore air filter:': {'tri': ['wr-bed-chain']},
    '__final__': {'tri': ['_general'], 'sb': ['_general']},
}
SB2209_DEFAULT = {'sb': ['cw-pcb', 'finale'], 'tri': ['sb-build']}

def pages_of(spec):
    r = []
    for part in re.split(r'[&,/]', spec):
        n = [int(x) for x in re.findall(r'\d+', part)]
        if len(n) == 2: r += range(n[0], n[1] + 1)
        elif n: r.append(n[0])
    return r

def kind_of(body):
    b = body.strip().lower()
    if b.startswith('skip'): return 'skip'
    if any(w in b for w in ('magic smoke', 'destroys', 'not safe', '100%', 'be very careful', 'be sure that your fan')): return 'warn'
    return 'change'

notes, report = [], []
order = 0
for s in sections:
    body = '\n'.join(s['body']).strip()
    if not body: continue
    head = s['head']
    m = re.match(r'P\.\s*([\d\s&,/-]+?)\s+(Trident|Stealthburner|SB2209) manual', head)
    where = {}
    if head in PLACE:
        where = PLACE[head]
    elif m and m.group(2) == 'Trident':
        where = {'tri': steps_on_pages('tri', pages_of(m.group(1)))}
    elif m and m.group(2) == 'SB2209':
        where = SB2209_DEFAULT
    if not any(where.values()):
        where = {'tri': ['_unplaced'], 'sb': ['_unplaced']}
        report.append('not placed: ' + head)
    src = 'Formbot · ' + (head.rstrip(':') if head != '__final__' else 'Build Notes')
    if m: src = 'Formbot · ' + m.group(2) + ' p.' + m.group(1).strip()
    n = {'src': src, 'kind': 'warn' if head == '__final__' else kind_of(body), 'where': where, 'o': order}
    order += 1
    en_html = render(body)
    if lang == 'en':
        n['html'] = en_html
    else:
        tr = T.get(head)
        if tr and tr.get('hash') == digest(body):
            n['html'] = render(tr['text'])
            n['orig'] = en_html
        else:
            n['html'] = en_html
            n['stale'] = bool(tr)
            n['untranslated'] = True
            report.append(('translation out of date: ' if tr else 'not translated: ') + head)
    notes.append(n)

# Intro paragraphs become general notes
intro_txt = '\n'.join(l for l in intro if not l.startswith('#')).strip()
if intro_txt:
    if lang == 'en':
        g = {'src': 'Formbot · Build Notes', 'kind': 'info', 'html': render(intro_txt)}
    else:
        tr = T.get('__intro__')
        ok = tr and tr.get('hash') == digest(intro_txt)
        g = {'src': 'Formbot · Build Notes', 'kind': 'info', 'html': render(tr['text']) if ok else render(intro_txt)}
        if ok: g['orig'] = render(intro_txt)
        else: report.append('intro not translated')
    g['where'] = {'tri': ['_general'], 'sb': ['_general']}
    g['o'] = -1
    notes.insert(0, g)

# Remarks that are not Formbot's (mapping notes, builder remarks)
for r in i18n.get('remarks', []):
    notes.append({'src': r.get('src', ''), 'kind': r.get('kind', 'info'), 'remark': render(r['text']),
                  'where': r['where'], 'o': 1000 + len(notes)})

# Check version of the Trident manual Formbot refers to
mv = re.search(r'version (\d{4}-\d{2}-\d{2})', md)
import os
fv, iv = (mv.group(1) if mv else '?'), os.environ.get('TRI_VERSION', '?')
check = 'Trident manual version: Formbot notes %s, interactive manual %s' % (fv, iv)
if fv != iv:
    check += '  <-- WARNING: versions differ, Trident page numbers may point to the wrong steps'

# ---------- Write per-manual data ----------
for man in MAN:
    data, missing = [], set()
    for n in notes:
        ids = n['where'].get(man, [])
        if not ids: continue
        for i in ids:
            if not i.startswith('_') and i not in IDS[man]: missing.add(i)
        d = {k: v for k, v in n.items() if k != 'where'}
        d['steps'] = ids
        data.append(d)
    titles = {s['id']: s.get('title', '') for s in SITE[man][1]}
    js = ('window.FB_LANG = %s;\nwindow.FB_UI = %s;\nwindow.FB_STEPS = %s;\nwindow.FB_TITLES = %s;\nwindow.FB_NOTES = %s;\n' %
          (json.dumps(lang), json.dumps(UI, ensure_ascii=False), json.dumps(IDS[man]),
           json.dumps(titles, ensure_ascii=False), json.dumps(data, ensure_ascii=False)))
    base = out + ('/formbot/' if man == 'tri' else '/stealthburner/formbot/')
    open(base + 'data.js', 'w', encoding='utf-8').write(js)
    placed = {i for d in data for i in d['steps'] if not i.startswith('_')}
    print('%-13s: %d Formbot notes on %d steps; steps not found: %s' %
          ('Trident' if man == 'tri' else 'Stealthburner', len(data), len(placed), ', '.join(sorted(missing)) or 'none'))
print(check)
for r in report: print('  ' + r)
