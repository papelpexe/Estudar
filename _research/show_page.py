import json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
d = json.load(open('_research/pdf_raw.json', encoding='utf-8'))
pages = [int(x) for x in sys.argv[1:]] or [3]
for pn in pages:
    p = d[pn-1]
    print(f"\n===== PAGE {pn} ({p['width']:.0f}x{p['height']:.0f}) =====")
    for l in p['lines']:
        x0,y0,x1,y1 = l['bbox']
        print(f"{y0:6.1f} x{x0:5.1f}-{x1:5.1f} s{l['sizes']} | {l['text']}")
    print('LINKS:')
    for l in p['links']:
        print(l['rect'], l['uri'])
