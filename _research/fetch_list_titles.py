import requests, re, sys, io, json
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

subjects = ['biologia', 'fisica', 'quimica', 'matematica', 'linguagens']
allslugs = {}
for subj in subjects:
    t = requests.get(f'https://www.enemwiki.com.br/listas/{subj}', timeout=40).text
    slugs = sorted(set(re.findall(r'/listas/[a-z0-9-]+', t)) - {'/listas/' + subj, '/listas'})
    allslugs[subj] = slugs

extra = ['/listas/tudo-de-biologia-para-o-enem-2026', '/listas/tudo-de-matematica-para-o-enem-2026', '/listas/tudo-de-quimica-para-o-enem-2026', '/listas/tudo-de-fisica-para-o-enem-2026', '/listas/tudo-de-geografia-para-o-enem-2026', '/listas/tudo-de-historia-geral-para-o-enem-2026', '/listas/tudo-de-filosofia-para-o-enem-2026', '/listas/tudo-de-linguagens-para-o-enem-2026']
targets = sorted(set(sum(allslugs.values(), []) + extra))

def get(slug):
    try:
        r = requests.get('https://www.enemwiki.com.br' + slug, timeout=40)
        soup = BeautifulSoup(r.text, 'html.parser')
        h1 = soup.find('h1')
        title = h1.get_text(' ', strip=True) if h1 else (soup.title.string if soup.title else '')
        og = soup.find('meta', property='og:title')
        desc = soup.find('meta', attrs={'name': 'description'})
        m = re.search(r'(\d[\d.]*)\s*(?:quest[õo]es|Quest[õo]es)', r.text)
        return {'path': slug, 'status': r.status_code, 'h1': title, 'og': og.get('content') if og else '', 'desc': (desc.get('content') if desc else '')[:160], 'questoes': m.group(0) if m else ''}
    except Exception as e:
        return {'path': slug, 'status': 0, 'error': str(e)}

with ThreadPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(get, targets))
json.dump(res, open('_research/lists_index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for r in res:
    print(r['status'], r['path'], '||', r['h1'], '||', r['og'], '||', r['desc'], '||', r.get('questoes', ''))
