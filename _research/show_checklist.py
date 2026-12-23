import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
d = json.load(open('_research/checklist_raw.json', encoding='utf-8'))
cur = None
for c in d:
    if c['subject'] != cur:
        cur = c['subject']
        print(f"\n===== {cur} =====")
    print(f"p{c['page']} {c['title']} ({c['actual_topics']}/{c['declared_topics']}) link={'Y' if c['youtube'] else '-'}")
    for g in c['topics_groups']:
        print('   - ' + ' '.join(g))
