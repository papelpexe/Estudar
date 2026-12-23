import json, re, sys, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
d = json.load(open('_research/pdf_raw.json', encoding='utf-8'))
text = '\n'.join(l['text'] for p in d for l in p['lines'])
toks = sorted(set(re.findall(r'\S*\ufffd\S*', text)))
print('unique damaged tokens:', len(toks))
print('\n'.join(toks))
