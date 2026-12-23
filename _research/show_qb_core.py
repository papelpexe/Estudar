import re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
t = open('_research/js/0fmtp5s2fg_-p.js', encoding='utf-8').read()
i = t.find('parseCatalogSearch')
# print the module segment from 'var t=e.i(875299)' to end of module maybe
j = t.find('(globalThis.TURBOPACK', 100)
print('len', len(t), 'idx', i)
print(t[4200:9000])
