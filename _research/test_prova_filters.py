import requests, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
for area in ['matematica','linguagens','humanas','natureza']:
    u=f'https://www.enemwiki.com.br/provas?area={area}'
    t=requests.get(u,timeout=40).text
    # decode escaped RSC chunk to inspect active options
    m=re.findall(r'label\\":\\"([^"\\]+)\\",\\"href\\":\\"([^"\\]+)\\",\\"active\\":(true|false)', t)
    print('\n', u, 'len', len(t))
    for label,href,active in m[:16]:
        if active=='true': print('  ACTIVE:', label, href)
    # plain text snippets around "Todas as áreas"
    idx=t.find('Escolha sua')
    print('  title around:', re.sub(r'<[^>]+>',' ',t[idx:idx+300])[:120] if idx>=0 else '-')
