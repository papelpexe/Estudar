"""Gera data/checklist.json a partir do PDF extraído e do mapeamento de recursos.

Fontes (pasta _research):
  - checklist_raw.json : conteúdos, tópicos e links de videoaula extraídos do PDF.
  - articles.json      : índice de artigos do ENEM Wiki.
  - lists_index.json   : listas de exercícios do ENEM Wiki (título, questões).
  - qb_options.json    : opções de disciplina/conteúdo do banco de questões.

Execute na raiz do projeto:
  python -X utf8 tools/build_data.py
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent.parent
RESEARCH = ROOT / "_research"
OUT = ROOT / "data" / "checklist.json"
SITE = "https://www.enemwiki.com.br"

SUBJECTS = [
    {"slug": "matematica", "code": "mat", "name": "Matemática", "area": "Matemática e suas Tecnologias", "area_slug": "matematica", "area_name": "Matemática", "pages": "3-7"},
    {"slug": "fisica", "code": "fis", "name": "Física", "area": "Ciências da Natureza e suas Tecnologias", "area_slug": "natureza", "area_name": "Ciências da Natureza", "pages": "8-12"},
    {"slug": "quimica", "code": "qui", "name": "Química", "area": "Ciências da Natureza e suas Tecnologias", "area_slug": "natureza", "area_name": "Ciências da Natureza", "pages": "13-16"},
    {"slug": "biologia", "code": "bio", "name": "Biologia", "area": "Ciências da Natureza e suas Tecnologias", "area_slug": "natureza", "area_name": "Ciências da Natureza", "pages": "17-20"},
    {"slug": "historia", "code": "his", "name": "História", "area": "Ciências Humanas e suas Tecnologias", "area_slug": "humanas", "area_name": "Ciências Humanas", "pages": "21-24"},
    {"slug": "geografia", "code": "geo", "name": "Geografia", "area": "Ciências Humanas e suas Tecnologias", "area_slug": "humanas", "area_name": "Ciências Humanas", "pages": "25-28"},
    {"slug": "filosofia", "code": "fil", "name": "Filosofia", "area": "Ciências Humanas e suas Tecnologias", "area_slug": "humanas", "area_name": "Ciências Humanas", "pages": "29-31"},
    {"slug": "sociologia", "code": "soc", "name": "Sociologia", "area": "Ciências Humanas e suas Tecnologias", "area_slug": "humanas", "area_name": "Ciências Humanas", "pages": "32-34"},
    {"slug": "linguagens", "code": "lin", "name": "Linguagens", "area": "Linguagens, Códigos e suas Tecnologias", "area_slug": "linguagens", "area_name": "Linguagens", "pages": "35-37"},
    {"slug": "redacao", "code": "red", "name": "Redação", "area": "Redação", "area_slug": "linguagens", "area_name": "Linguagens", "pages": "38-39"},
]

SUBJECT_BY_SLUG = {s["slug"]: s for s in SUBJECTS}


def norm_text(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"\s+", " ", text).strip()


def slugify(text: str) -> str:
    text = norm_text(text)
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


raw = read_json(RESEARCH / "checklist_raw.json")
articles = read_json(RESEARCH / "articles.json")
lists_index = {item["path"]: item for item in read_json(RESEARCH / "lists_index.json")}
qb_options = read_json(RESEARCH / "qb_options.json")

ARTICLE_BY_SLUG = {a["slug"]: a for a in articles}
# artigo por (matéria, título normalizado)
ARTICLE_BY_TITLE = {(a["subject"], norm_text(a["title"])): a for a in articles}
# aliases de título (quando o título do artigo é uma variação do título do checklist)
TITLE_ALIASES = {
    ("filosofia", "filosofia medieval (patristica e escolastica)"): "filosofia-medieval",
    ("filosofia", "contratualistas (filosofia politica moderna)"): "contratualistas",
    ("historia", "periodo democratico (19451964)"): "periodo-democratico-1945-1964",
}
QB_DISCIPLINE_LABELS = {d["value"]: d["label"] for d in qb_options["disciplines"]}
QB_CONTENT_LABELS = {c["value"]: c["label"] for c in qb_options["contents"]}

LIST_COUNT_RE = re.compile(r"([\d.]+)\s+quest(?:ão|ões)", re.I)


def list_spec(slug: str) -> tuple[str, str]:
    return ("list", slug)


def bank_spec(discipline: str, content: str) -> tuple[str, str, str]:
    return ("bank", discipline, content)


# ---------------------------------------------------------------------------
# Material didático (artigos do ENEM Wiki)
# ---------------------------------------------------------------------------

LITERATURA_ARTICLES = [
    "trovadorismo-e-humanismo",
    "classicismo-e-camoes",
    "quinhentismo-e-barroco",
    "arcadismo",
    "romantismo",
    "realismo-e-naturalismo",
    "parnasianismo-e-simbolismo",
    "pre-modernismo",
    "modernismo",
]

# chave: (matéria, título exato do conteúdo)
MATERIAL_OVERRIDES = {
    ("matematica", "Geometria Espacial"): {
        "articles": ["geometria-espacial-parte-1", "geometria-espacial-parte-2"],
        "labels": ["Parte 1", "Parte 2"],
        "note": "O conteúdo está dividido em dois artigos no ENEM Wiki.",
    },
    ("matematica", "Geometria Plana"): {
        "articles": ["geometria-plana-parte-1", "geometria-plana-parte-2"],
        "labels": ["Parte 1", "Parte 2"],
        "note": "O conteúdo está dividido em dois artigos no ENEM Wiki.",
    },
    ("matematica", "Função do Segundo Grau"): {
        "articles": ["funcao-do-segundo-grau", "vertice-da-parabola"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Vértice da parábola"],
        "note": "Além do artigo principal, há um artigo complementar sobre o vértice da parábola.",
    },
    ("biologia", "Fisiologia Humana"): {
        "articles": ["fisiologia-humana-i", "fisiologia-humana-ii", "histologia-e-sistema-locomotor"],
        "labels": ["Parte 1", "Parte 2", "Extra: Histologia e Sistema Locomotor"],
        "note": "O conteúdo está dividido em duas partes, com um artigo complementar de histologia e sistema locomotor.",
    },
    ("biologia", "Biologia Molecular"): {
        "articles": ["biologia-molecular", "divisao-celular"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Divisão Celular"],
        "note": "Há um artigo complementar sobre divisão celular (mitose e meiose).",
    },
    ("biologia", "Genética"): {
        "articles": ["genetica", "genetica-mendeliana"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Genética Mendeliana"],
        "note": "Há um artigo complementar sobre as leis de Mendel.",
    },
    ("biologia", "Metabolismo Energético"): {
        "articles": ["metabolismo-energetico", "fotossintese", "respiracao-celular"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Fotossíntese", "Extra: Respiração Celular"],
        "note": "Há artigos complementares de fotossíntese e respiração celular.",
    },
    ("historia", "Brasil Colônia"): {
        "articles": ["brasil-colonia", "escravidao-trafico-resistencia-brasil-colonial"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Escravidão, tráfico e resistência"],
        "note": "Há um artigo complementar sobre escravidão, tráfico e resistência no Brasil colonial.",
    },
    ("historia", "Brasil Império"): {
        "articles": ["brasil-imperio", "movimento-abolicionista-abolicao-escravidao"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Movimento abolicionista"],
        "note": "Há um artigo complementar sobre o movimento abolicionista e a abolição.",
    },
    ("geografia", "Urbanização"): {
        "articles": ["urbanizacao", "urbanizacao-brasileira"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Urbanização brasileira"],
        "note": "Há um artigo complementar sobre a urbanização brasileira.",
    },
    ("geografia", "População e Demografia"): {
        "articles": ["populacao-e-demografia", "transicao-demografica"],
        "labels": ["Estudar no ENEM Wiki", "Extra: Transição demográfica"],
        "note": "Há um artigo complementar sobre a transição demográfica.",
    },
    ("linguagens", "Literatura"): {
        "articles": LITERATURA_ARTICLES,
        "labels": [ARTICLE_BY_SLUG[s]["title"] for s in LITERATURA_ARTICLES],
        "note": "O conteúdo de Literatura reúne 9 artigos no ENEM Wiki, organizados por período literário.",
    },
}

# Redação não tem artigos próprios no ENEM Wiki; usamos os materiais relacionados.
REDACAO_MATERIAL = {
    "Princípios Gerais da Redação ENEM": {
        "articles": ["tipologia-textual", "mecanismos-de-coesao-e-coerencia"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; estes são os materiais relacionados mais próximos (texto dissertativo-argumentativo e coesão/coerência).",
    },
    "Desenvolvimento Perfeito": {
        "articles": ["progressao-tematica-e-organizacao-textual"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; este é o material relacionado mais próximo (progressão temática e organização textual).",
    },
    "Conclusão Perfeita": {
        "articles": ["tipologia-textual"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; este é o material relacionado mais próximo (texto dissertativo-argumentativo).",
    },
    "Procedimentos Pré-Textuais": {
        "articles": ["tipologia-textual", "semantica-e-construcao-de-sentido"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; estes são os materiais relacionados mais próximos (texto dissertativo-argumentativo e construção de sentido).",
    },
    "Repertórios Socioculturais": {
        "articles": ["intertextualidade", "critica-social-cultural-e-artistica"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; estes são os materiais relacionados mais próximos (intertextualidade e crítica social, cultural e artística).",
    },
    "Introdução Perfeita": {
        "articles": ["progressao-tematica-e-organizacao-textual", "intertextualidade"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; estes são os materiais relacionados mais próximos (progressão textual e intertextualidade).",
    },
    "Processos Pós-Textuais": {
        "articles": ["mecanismos-de-coesao-e-coerencia"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; este é o material relacionado mais próximo (coesão e coerência).",
    },
    "Domínio da Norma Culta (Competência 1)": {
        "articles": ["variacao-linguistica"],
        "note": "O ENEM Wiki não tem artigo específico de Redação; este é o material relacionado mais próximo (variação linguística e norma culta).",
    },
}


def build_material(content: dict) -> dict:
    subject, title = content["subject"], content["title"]
    override = MATERIAL_OVERRIDES.get((subject, title))

    if subject == "redacao":
        cfg = REDACAO_MATERIAL.get(title)
        if not cfg:
            raise KeyError(f"Material de Redação sem mapeamento: {title}")
        slugs = cfg["articles"]
        links = [
            {
                "label": ARTICLE_BY_SLUG[s]["title"],
                "url": f"{SITE}/conteudos/linguagens/{s}",
                "title": f"Material relacionado: {ARTICLE_BY_SLUG[s]['title']} (ENEM Wiki)",
                "source": "artigo_relacionado",
            }
            for s in slugs
        ]
        sublabel = "ENEM Wiki · material relacionado"
        note = cfg["note"]
    elif override:
        slugs = override["articles"]
        links = []
        for slug, label in zip(slugs, override["labels"]):
            art = ARTICLE_BY_SLUG.get(slug)
            if not art:
                raise KeyError(f"Artigo inexistente: {slug}")
            links.append({
                "label": label,
                "url": f"{SITE}/conteudos/{art['subject']}/{slug}",
                "title": art["title"],
                "source": "artigo",
            })
        n = len(links)
        sublabel = "ENEM Wiki · artigo" if n == 1 else f"ENEM Wiki · {n} artigos"
        note = override.get("note")
    else:
        art = ARTICLE_BY_TITLE.get((subject, norm_text(title)))
        if not art:
            alias = TITLE_ALIASES.get((subject, norm_text(title)))
            art = ARTICLE_BY_SLUG.get(alias) if alias else None
        if not art:
            raise KeyError(f"Artigo não encontrado para {subject}: {title}")
        links = [{
            "label": "Estudar no ENEM Wiki",
            "url": f"{SITE}/conteudos/{art['subject']}/{art['slug']}",
            "title": art["title"],
            "source": "artigo",
        }]
        sublabel = "ENEM Wiki · artigo"
        note = None

    return {"links": links, "sublabel": sublabel, "note": note}


# ---------------------------------------------------------------------------
# Exercícios (listas do ENEM Wiki ou banco de questões filtrado)
# ---------------------------------------------------------------------------

EX: dict[str, dict[str, list]] = {s["slug"]: {} for s in SUBJECTS}

EX["matematica"].update({
    "Grandezas e Medidas": [list_spec("razao-proporcao-regra-de-3-porcentagem-e-escalas-5d00"), bank_spec("matematica", "mt-numeros-e-operacoes")],
    "Sistemas de Equações": [bank_spec("matematica", "mt-algebra-e-funcoes")],
    "Trigonometria": [bank_spec("matematica", "mt-algebra-e-funcoes")],
    "Probabilidade": [list_spec("analise-combinatoria-e-probabilidade-662c")],
    "Matemática Financeira Básica": [bank_spec("matematica", "mt-proporcionalidade")],
    "Função do Primeiro Grau": [list_spec("funcao-do-1-grau-e-do-2-grau-equacoes-do-1-e-2-grau-f0e7")],
    "Geometria Espacial": [
        list_spec("prismas-piramides-e-esfera-9f24"),
        list_spec("cilindro-e-cone-3214"),
        list_spec("projecao-ortogonal-cubo-e-paralelepipedo-1797"),
    ],
    "Função Exponencial": [list_spec("funcoes-exponencial-logaritmica-e-trigonometrica-9a7b")],
    "Fundamentos da Matemática": [bank_spec("matematica", "mt-numeros-e-operacoes")],
    "Estatística e Análise de Dados": [list_spec("graficos-tabelas-e-estatistica-fe1c")],
    "Função Trigonométrica": [list_spec("funcoes-exponencial-logaritmica-e-trigonometrica-9a7b")],
    "Sequências e Progressões": [bank_spec("matematica", "mt-algebra-e-funcoes")],
    "Geometria Analítica": [list_spec("geometria-analitica-3598")],
    "Conjuntos": [bank_spec("matematica", "mt-numeros-e-operacoes")],
    "Função Logarítmica": [list_spec("funcoes-exponencial-logaritmica-e-trigonometrica-9a7b")],
    "Razão, Proporção e Regra de Três": [list_spec("razao-proporcao-regra-de-3-porcentagem-e-escalas-5d00")],
    "Função do Segundo Grau": [list_spec("funcao-do-1-grau-e-do-2-grau-equacoes-do-1-e-2-grau-f0e7")],
    "Análise Combinatória": [list_spec("analise-combinatoria-e-probabilidade-662c")],
    "Fundamentos da Álgebra e Equações": [list_spec("funcao-do-1-grau-e-do-2-grau-equacoes-do-1-e-2-grau-f0e7"), bank_spec("matematica", "mt-algebra-e-funcoes")],
    "Matemática Financeira Avançada": [bank_spec("matematica", "mt-proporcionalidade")],
    "Porcentagem": [list_spec("razao-proporcao-regra-de-3-porcentagem-e-escalas-5d00")],
    "Geometria Plana": [list_spec("angulos-triangulos-quadrilateros-poligonos-circunferencia-e-8141"), list_spec("areas-de-figuras-planas-9afb")],
    "Matrizes": [bank_spec("matematica", "mt-algebra-e-funcoes")],
})

EX["fisica"].update({
    "Ondulatória I": [list_spec("ondulatoria-i-78ce"), list_spec("fenomenos-ondulatorios-e491")],
    "Potência e Eficiência": [list_spec("trabalho-e-potencia-5ae7")],
    "Estática": [bank_spec("fisica", "fis-mecanica")],
    "Ondulatória II": [list_spec("acustica-bab8"), list_spec("fenomenos-ondulatorios-e491")],
    "Dinâmica I": [list_spec("1-e-2-leis-de-newton-aplicacoes-em-elevadores-plano-inclinad-bf85")],
    "Cinemática II": [list_spec("queda-livre-lancamento-vertical-composicao-de-movimento-lanc-b85d"), list_spec("mcu-e-dinamica-do-mcu-6085")],
    "Hidrostática": [list_spec("hidrostatica-pressao-teorema-de-stevin-e-experiencia-de-arqu-a43b"), list_spec("hidrostatica-principio-de-arquimedes-e-de-pascal-aef2")],
    "Gravitação": [list_spec("gravitacao-lei-da-gravitacao-campo-gravitacional-0bf5")],
    "Energia e suas Transformações": [list_spec("energia-mecanica-e-suas-conservacoes-70c4")],
    "Termologia II": [list_spec("termologia-ii-c8cf")],
    "Vetores": [bank_spec("fisica", "fis-mecanica")],
    "Eletrodinâmica II": [list_spec("circuitos-associados-misto-e-geradores-reais-e-receptores-c2da")],
    "Física Moderna": [bank_spec("fisica", "fis-fisica-moderna")],
    "Termologia I": [list_spec("termologia-i-exceto-transmissao-de-calor-d2a0")],
    "Dinâmica II": [bank_spec("fisica", "fis-mecanica"), list_spec("mcu-e-dinamica-do-mcu-6085")],
    "Magnetismo e Eletromagnetismo": [list_spec("eletromagnetismo-70f9")],
    "Eletrostática": [list_spec("eletrostatica-5ea0")],
    "Cinemática I": [list_spec("cinematica-i-41f0")],
    "Dinâmica III": [list_spec("energia-mecanica-e-suas-conservacoes-70c4"), list_spec("quantidade-de-movimento-impulsos-e-colisoes-eb03")],
    "Óptica": [list_spec("fundamentos-da-optica-principio-da-propagacao-retilinea-comp-20c1"), bank_spec("fisica", "fis-ondas-e-optica")],
    "Eletrodinâmica I": [list_spec("circuitos-simples-e-leis-de-ohm-25ac"), list_spec("associacao-de-resistores-serie-e-paralelo-5ac9")],
})

EX["quimica"].update({
    "Ligações Químicas, Propriedades dos Compostos e Polaridade": [list_spec("atomistica-tabela-periodica-e-ligacoes-quimicas-9205")],
    "Soluções": [list_spec("solucoes-8798")],
    "Cinética Química": [list_spec("cinetica-quimica-e-equilibrio-quimico-87ee")],
    "Equilíbrio Químico": [list_spec("cinetica-quimica-e-equilibrio-quimico-87ee")],
    "Reações Químicas": [list_spec("estequiometria-4ac2")],
    "Química Orgânica I": [list_spec("quimica-organica-i-e-ii-50d5")],
    "Propriedades da Matéria": [bank_spec("quimica", "qui-materia-e-propriedades")],
    "Química Inorgânica": [list_spec("quimica-inorganica-c74a")],
    "Eletroquímica": [list_spec("eletroquimica-c17c")],
    "Termoquímica": [list_spec("termoquimica-f73e")],
    "Processos de Separação de Misturas": [bank_spec("quimica", "qui-materia-e-propriedades")],
    "Estequiometria": [list_spec("estequiometria-4ac2")],
    "Química Orgânica II": [list_spec("quimica-organica-i-e-ii-50d5")],
    "Atomística": [list_spec("atomistica-tabela-periodica-e-ligacoes-quimicas-9205")],
    "Gases": [bank_spec("quimica", "qui-materia-e-propriedades")],
    "Química Ambiental": [list_spec("quimica-ambiental-8cdf")],
    "Radioatividade": [list_spec("radioatividade-e-quimica-nuclear-0a84")],
    "Tabela Periódica e suas Propriedades": [list_spec("atomistica-tabela-periodica-e-ligacoes-quimicas-9205")],
    "Propriedades Coligativas": [list_spec("solucoes-8798")],
    "Polímeros": [list_spec("quimica-organica-i-e-ii-50d5")],
})

EX["biologia"].update({
    "Biotecnologia": [list_spec("biotecnologia-e-engenharia-genetica-a3e3")],
    "Genética": [list_spec("genetica-9932")],
    "Saúde e Patologias": [list_spec("doencas-e-seres-vivos-fdac")],
    "Evolução, Forma e Função dos Seres Vivos": [list_spec("evolucao-ffae")],
    "Fisiologia Humana": [list_spec("fisiologia-e-histologia-c661")],
    "Reprodução e Embriologia": [bank_spec("biologia", "bio-corpo-humano-e-saude")],
    "Fundamentos da Biologia": [bank_spec("biologia", "bio-celula-e-metabolismo")],
    "Ecologia": [list_spec("ecologia-0127")],
    "Classificação dos Seres Vivos e Taxonomia": [bank_spec("biologia", "bio-seres-vivos-e-fisiologia")],
    "Citologia e Moléculas da Vida": [list_spec("citologia-e575")],
    "Botânica": [list_spec("botanica-36ba")],
    "Impactos e Problemas Ambientais": [list_spec("problemas-ambientais-ef18")],
    "Metabolismo Energético": [list_spec("biologia-molecular-e-metabolismo-energetico-d739")],
    "Zoologia": [bank_spec("biologia", "bio-seres-vivos-e-fisiologia")],
    "Biologia Molecular": [list_spec("biologia-molecular-e-metabolismo-energetico-d739")],
})

HISTORIA_BANK = {
    "Expansão Marítima": "his-idade-moderna",
    "Era Vargas": "his-brasil-republicano",
    "Primeira Guerra Mundial": "his-mundo-contemporaneo",
    "Período Entre-Guerras": "his-mundo-contemporaneo",
    "Brasil Colônia": "his-brasil-colonial",
    "Período Democrático (1945–1964)": "his-brasil-republicano",
    "Antiguidade": "his-antiguidade",
    "Segunda Guerra Mundial": "his-mundo-contemporaneo",
    "Regime Militar": "his-brasil-republicano",
    "Idade Média": "his-idade-media",
    "Brasil Império": "his-brasil-imperio",
    "Guerra Fria": "his-mundo-contemporaneo",
    "Redemocratização e Nova República": "his-brasil-republicano",
    "Idade Moderna": "his-idade-moderna",
    "Globalização e Mundo Contemporâneo": "his-mundo-contemporaneo",
    "República Velha": "his-brasil-republicano",
    "Imperialismo": "his-mundo-contemporaneo",
    "África, Ásia e Oriente Médio": "his-mundo-contemporaneo",
}
EX["historia"].update({t: [bank_spec("historia", c)] for t, c in HISTORIA_BANK.items()})

GEOGRAFIA_BANK = {
    "Urbanização": "geo-espaco-urbano",
    "Desenvolvimento Humano": "geo-populacao-e-migracoes",
    "Clima": "geo-natureza-e-dinamicas-ambientais",
    "Energia e Transportes": "geo-economia-e-globalizacao",
    "Hidrografia": "geo-natureza-e-dinamicas-ambientais",
    "Geopolítica e Ordem Internacional": "geo-geopolitica-e-territorio",
    "Capitalismo e Sistemas Econômicos": "geo-economia-e-globalizacao",
    "Formação Territorial do Brasil": "geo-geopolitica-e-territorio",
    "Biomas": "geo-natureza-e-dinamicas-ambientais",
    "Cartografia": "geo-cartografia-e-geotecnologias",
    "Indústria e Industrialização": "geo-economia-e-globalizacao",
    "População e Demografia": "geo-populacao-e-migracoes",
    "Meio Ambiente e Fenômenos Climáticos": "geo-questoes-ambientais",
    "Geologia": "geo-natureza-e-dinamicas-ambientais",
    "Globalização": "geo-economia-e-globalizacao",
    "Geografia Agrária": "geo-espaco-agrario",
    "Relevo e Solos": "geo-natureza-e-dinamicas-ambientais",
}
EX["geografia"].update({t: [bank_spec("geografia", c)] for t, c in GEOGRAFIA_BANK.items()})

FILOSOFIA_BANK = {
    "Filosofia Helenística": "fil-filosofia-antiga",
    "Hegel e Positivismo": "fil-filosofia-contemporanea",
    "Filosofia Medieval (Patrística e Escolástica)": "fil-filosofia-medieval-e-moderna",
    "Marx": "fil-filosofia-contemporanea",
    "Introdução à Filosofia": "fil-conhecimento-e-ciencia",
    "Filosofia do Renascimento": "fil-filosofia-medieval-e-moderna",
    "Nietzsche": "fil-filosofia-contemporanea",
    "Pré-Socráticos": "fil-filosofia-antiga",
    "Racionalismo e Empirismo": "fil-conhecimento-e-ciencia",
    "Existencialismo": "fil-filosofia-contemporanea",
    "Sócrates e os Sofistas": "fil-filosofia-antiga",
    "Contratualistas (Filosofia Política Moderna)": "fil-politica-e-estado",
    "Escola de Frankfurt": "fil-filosofia-contemporanea",
    "Platão": "fil-filosofia-antiga",
    "Kant": "fil-conhecimento-e-ciencia",
    "Filosofia Contemporânea": "fil-filosofia-contemporanea",
    "Aristóteles": "fil-filosofia-antiga",
}
EX["filosofia"].update({t: [bank_spec("filosofia", c)] for t, c in FILOSOFIA_BANK.items()})

SOCIOLOGIA_BANK = {
    "Cultura e Identidade": "soc-cultura-e-identidade",
    "Movimentos Sociais e Cidadania": "soc-poder-estado-e-cidadania",
    "Sociologia Brasileira": "soc-teoria-sociologica",
    "Socialização e Instituições Sociais": "soc-vida-social-e-cotidiano",
    "Introdução à Sociologia": "soc-teoria-sociologica",
    "Sociologia Contemporânea": "soc-teoria-sociologica",
    "Estratificação e Desigualdade Social": "soc-trabalho-e-desigualdade",
    "Émile Durkheim": "soc-teoria-sociologica",
    "Temas Contemporâneos": "soc-cultura-e-identidade",
    "Trabalho e Sociedade": "soc-trabalho-e-desigualdade",
    "Max Weber": "soc-teoria-sociologica",
    "Poder, Estado e Democracia": "soc-poder-estado-e-cidadania",
    "Karl Marx": "soc-teoria-sociologica",
}
EX["sociologia"].update({t: [bank_spec("sociologia", c)] for t, c in SOCIOLOGIA_BANK.items()})

EX["linguagens"].update({
    "Gêneros Textuais": [list_spec("generos-textuais")],
    "Texto Poético, Expressividade e Lirismo": [list_spec("texto-poetico-expressividade-e-lirismo")],
    "Campanhas Publicitárias, Anúncios e Influência": [list_spec("campanhas-publicitarias-anuncio-e-influencia")],
    "Progressão Temática e Organização Textual": [list_spec("progressao-tematica-e-organizacao-textual")],
    "Funções da Linguagem": [list_spec("funcoes-da-linguagem")],
    "Crítica Social, Cultural e Artística": [list_spec("critica-cultural-social-e-artistica")],
    "Mecanismos de Coesão e Coerência": [list_spec("mecanismos-de-coesao-e-coerencia")],
    "Variação Linguística": [list_spec("variacao-linguistica")],
    "Intertextualidade": [list_spec("intertextualidade")],
    "Patrimônio Cultural e Memória": [list_spec("patrimonio-cultural-memoria-e-identidade")],
    "Linguagem Verbal e Não Verbal": [list_spec("linguagem-verbal-e-nao-verbal")],
    "Semântica e Construção de Sentido": [list_spec("semantica-e-construcao-de-sentido")],
    "Literatura": [bank_spec("literatura", "lit-movimentos-literarios")],
    "Tipologia Textual": [list_spec("tipologia-textual")],
    "Figuras de Linguagem": [list_spec("figuras-de-linguagem")],
})

EX["redacao"].update({
    "Desenvolvimento Perfeito": [bank_spec("portugues", "por-argumentacao")],
    "Conclusão Perfeita": [bank_spec("portugues", "por-argumentacao")],
    "Princípios Gerais da Redação ENEM": [bank_spec("portugues", "por-argumentacao")],
    "Procedimentos Pré-Textuais": [bank_spec("portugues", "por-leitura-e-interpretacao")],
    "Repertórios Socioculturais": [bank_spec("portugues", "por-argumentacao")],
    "Introdução Perfeita": [bank_spec("portugues", "por-argumentacao")],
    "Processos Pós-Textuais": [bank_spec("portugues", "por-coesao-coerencia-e-progressao")],
    "Domínio da Norma Culta (Competência 1)": [bank_spec("portugues", "por-variacao-linguistica")],
})


def qb_url(discipline: str, content: str) -> str:
    return f"{SITE}/questoes?discipline={discipline}&content={content}"


def build_exercises(content: dict) -> dict:
    subject, title = content["subject"], content["title"]
    specs = EX[subject].get(title)
    if not specs:
        raise KeyError(f"Exercícios sem mapeamento: {subject} / {title}")

    lists = [s for s in specs if s[0] == "list"]
    banks = [s for s in specs if s[0] == "bank"]
    links = []

    for _, slug in lists:
        info = lists_index.get("/listas/" + slug)
        if not info or info.get("status") != 200:
            raise KeyError(f"Lista inexistente: {slug}")
        title_list = info["h1"]
        links.append({
            "label": f"Lista: {title_list}",
            "url": f"{SITE}/listas/{slug}",
            "title": f"{title_list} — lista de exercícios do ENEM Wiki",
            "source": "lista",
        })

    for _, discipline, qb_content in banks:
        if discipline not in QB_DISCIPLINE_LABELS:
            raise KeyError(f"Disciplina inválida no banco: {discipline}")
        if qb_content not in QB_CONTENT_LABELS:
            raise KeyError(f"Conteúdo inválido no banco: {qb_content}")
        disc_label = QB_DISCIPLINE_LABELS[discipline]
        cont_label = QB_CONTENT_LABELS[qb_content]
        if lists:
            label = f"Banco: {cont_label}"
        elif subject == "redacao":
            label = "Abrir banco de questões"
        else:
            label = "Abrir banco de questões"
        links.append({
            "label": label,
            "url": qb_url(discipline, qb_content),
            "title": f"Banco de questões filtrado por {disc_label} › {cont_label} (ENEM Wiki)",
            "source": "banco",
        })

    if lists and banks:
        disc_label = QB_DISCIPLINE_LABELS[banks[0][1]]
        cont_label = QB_CONTENT_LABELS[banks[0][2]]
        sublabel = f"{len(lists)} lista + banco" if len(lists) == 1 else f"{len(lists)} listas + banco"
        note = f"A lista cobre parte dos tópicos; o banco complementa com o filtro {disc_label} › {cont_label}."
    elif lists:
        if len(lists) == 1:
            slug = lists[0][1]
            info = lists_index["/listas/" + slug]
            m = LIST_COUNT_RE.search(info.get("questoes", ""))
            count = f"{m.group(1)} questões" if m else "questões do ENEM"
            sublabel = f"Lista do ENEM Wiki · {count}"
        else:
            sublabel = f"{len(lists)} listas do ENEM Wiki"
        note = None
    else:
        disc_label = QB_DISCIPLINE_LABELS[banks[0][1]]
        cont_label = QB_CONTENT_LABELS[banks[0][2]]
        sublabel = "Banco de questões do ENEM Wiki"
        if subject == "redacao":
            note = f"Sem lista específica de Redação; o banco abre filtrado por {disc_label} › {cont_label}."
        else:
            note = f"Sem lista específica; o banco abre filtrado por {disc_label} › {cont_label}."

    return {"links": links, "sublabel": sublabel, "note": note}


# ---------------------------------------------------------------------------
# Videoaula e provas
# ---------------------------------------------------------------------------

def build_video(content: dict, subject_meta: dict) -> dict:
    yt = content.get("youtube")
    title = content["title"]
    if yt:
        if not re.match(r"^https://(www\.)?(youtube\.com|youtu\.be)/", yt):
            raise ValueError(f"Link de vídeo inesperado em {title}: {yt}")
        return {
            "links": [{
                "label": "Assistir aula",
                "url": yt,
                "title": "Assistir aula no YouTube (link indicado no checklist)",
                "source": "youtube_pdf",
            }],
            "sublabel": "YouTube · link do checklist",
            "note": None,
        }
    terms_plain = norm_text(title)
    extra = []
    if norm_text(subject_meta["name"]) not in terms_plain:
        extra.append(subject_meta["name"])
    if "enem" not in terms_plain:
        extra.append("ENEM")
    query = quote_plus(" ".join([title, *extra]))
    return {
        "links": [{
            "label": "Buscar videoaula no YouTube",
            "url": f"https://www.youtube.com/results?search_query={query}",
            "title": f"Buscar videoaula de {title} no YouTube",
            "source": "youtube_busca",
        }],
        "sublabel": "Busca no YouTube",
        "note": "O checklist não indica uma videoaula para este conteúdo; o botão abre uma busca no YouTube.",
    }


def build_provas(subject_meta: dict) -> dict:
    url = f"{SITE}/provas?area={subject_meta['area_slug']}"
    note = None
    if subject_meta["slug"] == "redacao":
        note = "A Redação integra a prova de Linguagens; o botão abre as provas dessa área no ENEM Wiki."
    return {
        "links": [{
            "label": f"Provas de {subject_meta['area_name']}",
            "url": url,
            "title": f"Provas do ENEM — {subject_meta['area_name']} (ENEM Wiki)",
            "source": "provas",
        }],
        "sublabel": "ENEM Wiki · provas por área",
        "note": note,
    }


# ---------------------------------------------------------------------------
# Montagem final
# ---------------------------------------------------------------------------

def main() -> None:
    subjects_used = [s["slug"] for s in SUBJECTS]
    contents_out = []
    seen_ids = set()
    stats = {"materials": {}, "exercises": {}, "videos_pdf": 0, "videos_search": 0}

    for subject_meta in SUBJECTS:
        subject = subject_meta["slug"]
        rows = [r for r in raw if r["subject"] == subject]
        if not rows:
            raise ValueError(f"Sem conteúdos para {subject}")
        pages = [r["page"] for r in rows]
        if pages != sorted(pages):
            raise ValueError(f"Conteúdos de {subject} fora da ordem do PDF: {pages}")
        for order, row in enumerate(rows, start=1):
            title = row["title"]
            cid = f"{subject_meta['code']}-{slugify(title)}"
            if cid in seen_ids:
                raise ValueError(f"ID duplicado: {cid}")
            seen_ids.add(cid)
            topics = [" ".join(group) for group in row["topics_groups"]]
            if len(topics) != row["declared_topics"]:
                raise ValueError(f"Tópicos divergentes em {title}")

            video = build_video(row, subject_meta)
            material = build_material({"subject": subject, "title": title})
            exercises = build_exercises({"subject": subject, "title": title})
            provas = build_provas(subject_meta)

            actions = [
                {"key": "videoaula", "label": "Videoaula", **video},
                {"key": "material", "label": "Material didático", **material},
                {"key": "exercicios", "label": "Exercícios", **exercises},
                {"key": "provas", "label": "Provas", **provas},
            ]

            # estatísticas / validações
            if row.get("youtube"):
                stats["videos_pdf"] += 1
            else:
                stats["videos_search"] += 1
            mat_sources = {l["source"] for l in material["links"]}
            key = "relacionado" if "artigo_relacionado" in mat_sources else ("multiplos" if len(material["links"]) > 1 else "unico")
            stats["materials"][key] = stats["materials"].get(key, 0) + 1
            kinds = sorted(set(s[0] for s in EX[subject][title]))
            for kind in kinds:
                stats["exercises"][kind] = stats["exercises"].get(kind, 0) + 1
            for action in actions:
                if not action["links"]:
                    raise ValueError(f"Ação sem links: {cid} / {action['key']}")
                for link in action["links"]:
                    if not link["url"].startswith("https://"):
                        raise ValueError(f"URL inválida: {link['url']}")
                    for field in ("label", "url", "title", "source"):
                        if not link.get(field):
                            raise ValueError(f"Campo {field} vazio em {cid} / {action['key']}")

            contents_out.append({
                "id": cid,
                "subject": subject,
                "order": order,
                "title": title,
                "pdf_page": row["page"],
                "topics": topics,
                "actions": actions,
            })

        # valida chaves de exercícios não usadas
        expected_titles = {r["title"] for r in rows}
        missing = expected_titles - set(EX[subject].keys())
        extra = set(EX[subject].keys()) - expected_titles
        if missing or extra:
            raise ValueError(f"Mapeamento de exercícios de {subject}: faltando={missing} sobrando={extra}")

    subjects_out = []
    for s in SUBJECTS:
        sc = [c for c in contents_out if c["subject"] == s["slug"]]
        subjects_out.append({
            "slug": s["slug"],
            "code": s["code"],
            "name": s["name"],
            "area": s["area"],
            "area_slug": s["area_slug"],
            "area_name": s["area_name"],
            "pages": s["pages"],
            "content_count": len(sc),
            "topic_count": sum(len(c["topics"]) for c in sc),
            "action_count": sum(len(c["actions"]) for c in sc),
        })

    total_topics = sum(len(c["topics"]) for c in contents_out)
    total_actions = sum(len(c["actions"]) for c in contents_out)
    expected_counts = {
        "matematica": 23, "fisica": 21, "quimica": 20, "biologia": 15, "historia": 18,
        "geografia": 17, "filosofia": 17, "sociologia": 13, "linguagens": 15, "redacao": 8,
    }
    got = {s["slug"]: s["content_count"] for s in subjects_out}
    assert got == expected_counts, (got, expected_counts)
    assert len(contents_out) == 167
    assert total_topics == 978
    assert total_actions == 668
    assert stats["videos_pdf"] == 121 and stats["videos_search"] == 46

    out = {
        "meta": {
            "version": 1,
            "title": "Checklist ENEM 2027",
            "subtitle": "Plataforma de Estudos · Assaad",
            "source_pdf": "Checklist-ENEM-2027-Plataforma-Assaad.pdf",
            "subjects": len(subjects_out),
            "contents": len(contents_out),
            "topics": total_topics,
            "actions": total_actions,
            "items": total_actions + total_topics,
            "videos_from_pdf": stats["videos_pdf"],
        },
        "action_order": ["videoaula", "material", "exercicios", "provas"],
        "subjects": subjects_out,
        "contents": contents_out,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    print("OK ->", OUT.relative_to(ROOT))
    print("conteúdos:", len(contents_out), "| tópicos:", total_topics, "| ações:", total_actions)
    print("vídeos do PDF:", stats["videos_pdf"], "| buscas no YouTube:", stats["videos_search"])
    print("materiais:", stats["materials"])
    print("exercícios (conteúdos por tipo):", stats["exercises"])
    for s in subjects_out:
        print(f"  {s['name']:<11} {s['content_count']:>2} conteúdos · {s['topic_count']:>3} tópicos · {s['action_count']:>3} ações")


if __name__ == "__main__":
    main()
