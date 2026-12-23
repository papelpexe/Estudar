import json, re, sys, io, unicodedata
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
raw = json.load(open('_research/checklist_raw.json', encoding='utf-8'))
arts = json.load(open('_research/articles.json', encoding='utf-8'))

def norm(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode('ascii').lower()
    return re.sub(r'\s+', ' ', t).strip()

arts_norm = {(a['subject'], norm(a['title'])): a for a in arts}
# also dump all article titles per subject for manual matching
for subj in ['matematica','fisica','quimica','biologia','historia','geografia','filosofia','sociologia','linguagens','redacao']:
    rows = [r for r in raw if r['subject'] == subj]
    missing = []
    for r in rows:
        if (subj, norm(r['title'])) not in arts_norm:
            missing.append(r['title'])
    print('\n==', subj, 'faltando:', len(missing))
    for t in missing:
        print('  CHECK:', repr(t), '->', norm(t))
    if subj in ('historia', 'geografia', 'biologia', 'matematica', 'linguagens'):
        print('  -- artigos disponiveis:')
        for a in arts:
            if a['subject'] == subj:
                print('    ', repr(a['slug']), '|', a['title'])
