"""Testes do backend: API, ordem do PDF, persistência em CSV via pandas,
calendário de atividade e cronograma semanal.
"""
import contextlib
import io
import json
import shutil
import socket
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pandas as pd

import app as app_module


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)
    print("  ok:", msg)


# ===========================================================================
# 1) Ordem do PDF no checklist.json
# ===========================================================================
print("== ordem do PDF")
checklist = app_module.load_checklist()
for subject in checklist["subjects"]:
    items = [c for c in checklist["contents"] if c["subject"] == subject["slug"]]
    check(
        [c["order"] for c in items] == list(range(1, len(items) + 1)),
        f"{subject['name']}: order sequencial 1..{len(items)}",
    )
    pages = [c["pdf_page"] for c in items]
    check(pages == sorted(pages), f"{subject['name']}: páginas não decrescentes (ordem de leitura do PDF)")

mat = [c for c in checklist["contents"] if c["subject"] == "matematica"]
check(
    [c["title"] for c in mat[:4]]
    == ["Fundamentos da Matemática", "Razão, Proporção e Regra de Três", "Porcentagem", "Grandezas e Medidas"],
    "Matemática segue a ordem visual do PDF (início da p. 3 → p. 4)",
)
check(
    [c["title"] for c in mat[8:13]]
    == ["Sistemas de Equações", "Função do Primeiro Grau", "Sequências e Progressões", "Função do Segundo Grau", "Geometria Plana"],
    "Matemática p. 5 na ordem do PDF",
)
check(mat[-1]["title"] == "Matrizes" and mat[-1]["pdf_page"] == 7, "Matemática termina com Matrizes (p. 7)")
fis = [c for c in checklist["contents"] if c["subject"] == "fisica"]
check(
    [c["pdf_page"] for c in fis[:3]] == [8, 8, 8] and fis[0]["title"] == "Energia e suas Transformações" and fis[-1]["title"] == "Física Moderna",
    "Física começa na p. 8 e termina na p. 12",
)
red = [c for c in checklist["contents"] if c["subject"] == "redacao"]
check([c["title"] for c in red[:2]] == ["Princípios Gerais da Redação ENEM", "Procedimentos Pré-Textuais"], "Redação na ordem do PDF")


# ===========================================================================
# 2) Backend original: dados, progresso, validação, reset, corrupção
# ===========================================================================
with tempfile.TemporaryDirectory() as tmp:
    app_module.PROGRESS_FILE = Path(tmp) / "progress.csv"
    flask_app = app_module.create_app(checklist)
    client = flask_app.test_client()

    print("== páginas e dados")
    r = client.get("/")
    check(r.status_code == 200 and b"Checklist ENEM 2027" in r.data, "GET / serve index.html")
    r = client.get("/static/app.js")
    check(r.status_code == 200 and len(r.data) > 1000, "GET /static/app.js servido")
    r = client.get("/api/health")
    check(r.get_json().get("ok") is True, "GET /api/health")
    data = client.get("/api/data").get_json()
    check(len(data["contents"]) == 167, "167 conteúdos em /api/data")
    check(len(data["subjects"]) == 10, "10 matérias em /api/data")
    total_items = sum(len(c["actions"]) + len(c["topics"]) for c in data["contents"])
    check(total_items == 1646, "1646 itens no total (668 ações + 978 tópicos)")
    mat_orders = [c["order"] for c in data["contents"] if c["subject"] == "matematica"]
    check(mat_orders == list(range(1, 24)), "/api/data preserva a ordem do PDF")

    print("== progresso inicial e CSV")
    snap = client.get("/api/progress").get_json()
    check(snap["done"] == {}, "progresso inicial vazio")
    csv_path = app_module.PROGRESS_FILE
    check(csv_path.exists(), "progress.csv criado na inicialização")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    check(list(df.columns) == ["content_id", "part", "done", "updated_at"], "colunas do CSV corretas")
    check(len(df) == 1646, "CSV tem uma linha por item (1646)")
    check((df["done"] == "False").all(), "todos os itens começam como False")

    print("== marcar item individual")
    cid = "mat-grandezas-e-medidas"
    total = len(df[df["content_id"] == cid])
    check(total == 8, "conteúdo de teste tem 8 itens (4 ações + 4 tópicos)")
    r = client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": True})
    check(r.status_code == 200, "POST part -> 200")
    snap = r.get_json()
    check(snap["done"].get(cid) == ["action:videoaula"], "snapshot reflete item marcado")
    check(snap.get("saved_at"), "snapshot traz saved_at")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    row = df[(df["content_id"] == cid) & (df["part"] == "action:videoaula")].iloc[0]
    check(row["done"] == "True" and row["updated_at"], "CSV atualizado com done=True e updated_at")
    check(client.get("/api/progress").get_json()["done"] == snap["done"], "GET reflete o estado salvo")

    print("== marcar conteúdo inteiro")
    r = client.post("/api/progress", json={"content_id": cid, "all": True})
    snap = r.get_json()
    check(len(snap["done"][cid]) == 8, "POST all=True marca os 8 itens")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    part = df[df["content_id"] == cid]
    check((part["done"] == "True").all(), "CSV tem todos os 8 itens como True")
    check((part["updated_at"] != "").all(), "todos os 8 itens têm updated_at")

    print("== desmarcar uma parte invalida a conclusão")
    r = client.post("/api/progress", json={"content_id": cid, "part": "topic:3", "done": False})
    snap = r.get_json()
    check(len(snap["done"][cid]) == 7 and "topic:3" not in snap["done"][cid], "item desmarcado sai do snapshot")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    row = df[(df["content_id"] == cid) & (df["part"] == "topic:3")].iloc[0]
    check(row["done"] == "False" and row["updated_at"] == "", "item desmarcado fica False no CSV, sem timestamp")

    print("== desmarcar conteúdo inteiro")
    r = client.post("/api/progress", json={"content_id": cid, "all": False})
    check(cid not in r.get_json()["done"], "POST all=False limpa o conteúdo")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    check((df[df["content_id"] == cid]["done"] == "False").all(), "CSV zerado para o conteúdo")

    print("== persistência entre reinícios do servidor")
    client.post("/api/progress", json={"content_id": "fis-vetores", "part": "topic:0", "done": True})
    client.post("/api/progress", json={"content_id": "red-introducao-perfeita", "all": True})
    flask_app2 = app_module.create_app(checklist)
    client2 = flask_app2.test_client()
    snap2 = client2.get("/api/progress").get_json()
    check("fis-vetores" in snap2["done"], "marcação sobrevive ao reinício (física)")
    red_content = next(c for c in checklist["contents"] if c["title"] == "Introdução Perfeita")
    check(
        len(snap2["done"].get(red_content["id"], [])) == len(red_content["actions"]) + len(red_content["topics"]),
        "conteúdo inteiro de redação sobrevive ao reinício",
    )

    print("== validação de erros")
    cases = [
        ({"content_id": "nao-existe", "part": "action:videoaula", "done": True}, "conteúdo inválido"),
        ({"content_id": cid, "part": "action:invalida", "done": True}, "parte inválida"),
        ({"content_id": cid, "part": "topic:99", "done": True}, "tópico fora do intervalo"),
        ({"content_id": cid, "part": "action:videoaula", "done": "sim"}, "done não booleano"),
        ({"content_id": cid, "all": "sim"}, "all não booleano"),
        ({"content_id": cid}, "sem part nem all"),
        ({}, "sem content_id"),
    ]
    for payload, label in cases:
        r = client.post("/api/progress", json=payload)
        check(r.status_code == 400 and "error" in r.get_json(), f"400 para {label}")
    r = client.post("/api/progress", data="não é json", content_type="text/plain")
    check(r.status_code == 400, "400 para corpo não-JSON")
    r = client.get("/api/progress")
    check(
        "nao-existe" not in r.get_json()["done"] and len(r.get_json()["done"].get(cid, [])) == 0,
        "requisições inválidas não alteram o estado",
    )
    r = client.post("/api/reset", json={})
    check(r.status_code == 400, "reset exige confirm=true")
    check(client.get("/api/progress").get_json()["done"], "reset inválido não apaga o progresso")

    print("== reset")
    r = client.post("/api/reset", json={"confirm": True})
    check(r.status_code == 200 and r.get_json()["done"] == {}, "POST /api/reset zera o progresso")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    check((df["done"] == "False").all(), "CSV zerado após reset")

    print("== CSV corrompido é isolado")
    csv_path.write_text("lixo,qualquer\n1,2\n", encoding="utf-8")
    flask_app3 = app_module.create_app(checklist)
    client3 = flask_app3.test_client()
    check(client3.get("/api/progress").get_json()["done"] == {}, "servidor inicia com progresso vazio após CSV inválido")
    check((Path(tmp) / "progress.csv.corrompido").exists(), "CSV inválido moveu-se para backup .corrompido")
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    check(len(df) == 1646, "novo CSV íntegro foi criado")


# ===========================================================================
# 3) Calendário de atividade + cronograma semanal
# ===========================================================================
today = date.today().isoformat()
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    app_module.PROGRESS_FILE = base / "progress.csv"
    flask_app = app_module.create_app(checklist)
    client = flask_app.test_client()

    cid = "mat-grandezas-e-medidas"
    act_path = base / "activity.csv"
    sched_path = base / "schedule.csv"

    print("== calendário: estado inicial e arquivos")
    check((act_path).exists() and (sched_path).exists(), "activity.csv e schedule.csv criados na inicialização")
    r = client.get("/api/activity")
    check(r.status_code == 200 and r.get_json()["activity"] == [], "atividade inicial vazia")
    df = pd.read_csv(act_path, dtype=str, keep_default_na=False)
    check(list(df.columns) == ["date", "subject", "content_id", "part", "at"], "colunas de activity.csv corretas")

    print("== calendário: cada conclusão registra um evento do dia")
    r = client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": True})
    added = r.get_json()["added"]
    check(
        added == [{"date": today, "subject": "matematica", "content_id": cid, "part": "action:videoaula"}],
        "marcar item registra evento de hoje com matéria e item",
    )
    r = client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": True})
    check(r.get_json()["added"] == [], "marcar item já concluído não duplica atividade")
    r = client.post("/api/progress", json={"content_id": cid, "all": True})
    check(len(r.get_json()["added"]) == 7, "marcar conteúdo inteiro adiciona só os 7 itens restantes")
    act = client.get("/api/activity").get_json()
    check(len(act["activity"]) == 8 and all(e["date"] == today and e["subject"] == "matematica" for e in act["activity"]), "8 eventos de hoje em Matemática")
    check(act.get("saved_at"), "activity retorna saved_at")
    df = pd.read_csv(act_path, dtype=str, keep_default_na=False)
    check(len(df) == 8 and set(df["date"]) == {today} and (df["at"] != "").all(), "activity.csv persiste 8 eventos de hoje")

    print("== calendário: desmarcar não apaga o histórico")
    client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": False})
    check(len(client.get("/api/activity").get_json()["activity"]) == 8, "desmarcar um item mantém o evento do dia")
    client.post("/api/progress", json={"content_id": cid, "all": False})
    check(len(client.get("/api/activity").get_json()["activity"]) == 8, "desmarcar conteúdo inteiro mantém o histórico")
    r = client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": True})
    check(r.get_json()["added"] == [], "remarcar no mesmo dia não duplica evento")
    client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": False})

    print("== calendário: matérias diferentes no mesmo dia")
    qui = next(c for c in checklist["contents"] if c["subject"] == "quimica")
    r = client.post("/api/progress", json={"content_id": qui["id"], "part": "topic:0", "done": True})
    check(r.get_json()["added"][0]["subject"] == "quimica", "evento de Química registrado com a matéria certa")
    act = client.get("/api/activity").get_json()["activity"]
    check(len(act) == 9 and {e["subject"] for e in act if e["date"] == today} == {"matematica", "quimica"}, "eventos de Matemática e Química no mesmo dia")

    print("== calendário: persistência e datas antigas")
    act_df = pd.read_csv(act_path, dtype=str, keep_default_na=False)
    old_day = "2026-12-01"
    past = pd.DataFrame(
        [
            {"date": old_day, "subject": "matematica", "content_id": cid, "part": "topic:0", "at": f"{old_day}T09:00:00-03:00"},
            {"date": old_day, "subject": "quimica", "content_id": qui["id"], "part": "topic:1", "at": f"{old_day}T10:00:00-03:00"},
        ],
        columns=["date", "subject", "content_id", "part", "at"],
    )
    pd.concat([act_df, past], ignore_index=True).to_csv(act_path, index=False)
    client_reload = app_module.create_app(checklist).test_client()
    act = client_reload.get("/api/activity").get_json()["activity"]
    check(len(act) == 11 and sum(1 for e in act if e["date"] == old_day) == 2, "atividade sobrevive ao reinício e mantém datas antigas")
    check([e["subject"] for e in act if e["date"] == old_day] == ["matematica", "quimica"], "matérias do dia antigo preservadas na ordem canônica")
    # linhas inválidas/repetidas no CSV são ignoradas
    bad = pd.DataFrame(
        [
            {"date": "data-ruim", "subject": "matematica", "content_id": cid, "part": "topic:0", "at": ""},
            {"date": old_day, "subject": "matematica", "content_id": cid, "part": "topic:0", "at": ""},
            {"date": old_day, "subject": "matematica", "content_id": "nao-existe", "part": "topic:0", "at": ""},
        ],
        columns=["date", "subject", "content_id", "part", "at"],
    )
    pd.concat([pd.read_csv(act_path, dtype=str, keep_default_na=False), bad], ignore_index=True).to_csv(act_path, index=False)
    client_bad = app_module.create_app(checklist).test_client()
    check(len(client_bad.get("/api/activity").get_json()["activity"]) == 11, "linhas inválidas/repetidas de activity.csv são ignoradas")

    print("== cronograma semanal: estado inicial")
    sched = client.get("/api/schedule").get_json()
    check(set(sched["days"].keys()) == {"seg", "ter", "qua", "qui", "sex", "sab", "dom"}, "7 dias da semana")
    check(all(v == [] for v in sched["days"].values()), "cronograma inicial vazio")

    print("== cronograma semanal: planejar e desplanejar")
    r = client.post("/api/schedule", json={"weekday": "seg", "subject": "matematica", "planned": True})
    check(r.status_code == 200 and r.get_json()["days"]["seg"] == ["matematica"], "planejar Matemática na segunda")
    r = client.post("/api/schedule", json={"weekday": "seg", "subject": "quimica", "planned": True})
    check(r.get_json()["days"]["seg"] == ["matematica", "quimica"], "planejar Química na segunda (ordem canônica)")
    r = client.post("/api/schedule", json={"weekday": "qua", "subject": "matematica", "planned": True})
    check(r.get_json()["days"]["qua"] == ["matematica"], "planejar Matemática na quarta")
    check(r.get_json().get("saved_at"), "schedule retorna saved_at")
    df = pd.read_csv(sched_path, dtype=str, keep_default_na=False)
    check(list(df.columns) == ["weekday", "subject"] and len(df) == 3, "schedule.csv salvo com 3 linhas")
    r = client.post("/api/schedule", json={"weekday": "seg", "subject": "matematica", "planned": False})
    check(r.get_json()["days"]["seg"] == ["quimica"], "desplanejar Matemática na segunda")
    r = client.post("/api/schedule", json={"weekday": "seg", "subject": "quimica", "planned": False})
    check(r.get_json()["days"]["seg"] == [], "dia pode ficar sem matérias")
    r = client.post("/api/schedule", json={"weekday": "dom", "subject": "redacao", "planned": True})
    check(r.get_json()["days"]["dom"] == ["redacao"], "planejar Redação no domingo")

    print("== cronograma semanal: validação de erros")
    bad_cases = [
        ({"weekday": "xyz", "subject": "matematica", "planned": True}, "dia inválido"),
        ({"weekday": "seg", "subject": "nao-existe", "planned": True}, "matéria inválida"),
        ({"weekday": "seg", "subject": "matematica", "planned": "sim"}, "planned não booleano"),
        ({"weekday": "seg", "subject": "matematica"}, "sem planned"),
        ({"weekday": "seg"}, "sem subject"),
        ({"clear": "sim"}, "clear não booleano"),
        ({}, "sem weekday/clear"),
    ]
    for payload, label in bad_cases:
        r = client.post("/api/schedule", json=payload)
        check(r.status_code == 400 and "error" in r.get_json(), f"400 para {label}")
    r = client.post("/api/schedule", data="não é json", content_type="text/plain")
    check(r.status_code == 400, "400 para corpo não-JSON")
    check(client.get("/api/schedule").get_json()["days"]["dom"] == ["redacao"], "erros não alteram o cronograma")

    print("== cronograma semanal: persistência entre reinícios")
    client.post("/api/schedule", json={"weekday": "ter", "subject": "fisica", "planned": True})
    client.post("/api/schedule", json={"weekday": "ter", "subject": "biologia", "planned": True})
    client2 = app_module.create_app(checklist).test_client()
    sched2 = client2.get("/api/schedule").get_json()["days"]
    check(sched2["ter"] == ["fisica", "biologia"] and sched2["dom"] == ["redacao"] and sched2["qua"] == ["matematica"], "cronograma sobrevive ao reinício")

    print("== reset: limpa progresso e calendário, preserva cronograma")
    client2.post("/api/progress", json={"content_id": "fis-vetores", "part": "topic:0", "done": True})
    check(len(client2.get("/api/activity").get_json()["activity"]) > 0, "há atividade antes do reset")
    r = client2.post("/api/reset", json={"confirm": True})
    body = r.get_json()
    check(r.status_code == 200 and body["done"] == {} and body.get("added") == [], "reset zera progresso")
    check(client2.get("/api/activity").get_json()["activity"] == [], "reset zera histórico do calendário")
    df = pd.read_csv(act_path, dtype=str, keep_default_na=False)
    check(len(df) == 0 and list(df.columns) == ["date", "subject", "content_id", "part", "at"], "activity.csv fica vazio com cabeçalho")
    check(client2.get("/api/schedule").get_json()["days"]["ter"] == ["fisica", "biologia"], "reset preserva o cronograma semanal")

    print("== cronograma: limpar e corromper CSV")
    r = client2.post("/api/schedule", json={"clear": True})
    check(all(v == [] for v in r.get_json()["days"].values()), "POST clear limpa o cronograma")
    df = pd.read_csv(sched_path, dtype=str, keep_default_na=False)
    check(len(df) == 0 and list(df.columns) == ["weekday", "subject"], "schedule.csv vazio com cabeçalho")

    client2.post("/api/schedule", json={"weekday": "sex", "subject": "geografia", "planned": True})
    sched_path.write_text("lixo,qualquer\n1,2\n", encoding="utf-8")
    client3 = app_module.create_app(checklist).test_client()
    check(client3.get("/api/schedule").get_json()["days"]["sex"] == [], "cronograma inválido inicia vazio")
    check((base / "schedule.csv.corrompido").exists(), "schedule.csv inválido vai para backup .corrompido")
    check(pd.read_csv(sched_path, dtype=str, keep_default_na=False).empty, "novo schedule.csv íntegro criado")

    act_path.write_text("lixo,qualquer\n1,2\n", encoding="utf-8")
    client4 = app_module.create_app(checklist).test_client()
    check(client4.get("/api/activity").get_json()["activity"] == [], "activity.csv inválido inicia vazio")
    check((base / "activity.csv.corrompido").exists(), "activity.csv inválido vai para backup .corrompido")

# ===========================================================================
# 4) Migração: activity.csv ausente é reconstruído a partir de progress.csv
# ===========================================================================
print("== migração: activity.csv ausente")
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    app_module.PROGRESS_FILE = base / "progress.csv"
    client = app_module.create_app(checklist).test_client()
    cid = "mat-porcentagem"
    r = client.post("/api/progress", json={"content_id": cid, "part": "action:videoaula", "done": True})
    check(r.status_code == 200, "progresso marcado para testar migração")
    act_path = base / "activity.csv"
    act_path.unlink()
    reloaded = app_module.create_app(checklist).test_client()
    act = reloaded.get("/api/activity").get_json()["activity"]
    check(len(act) == 1 and act[0]["date"] == today and act[0]["subject"] == "matematica", "histórico é reconstruído de updated_at quando activity.csv não existe")
    check(act_path.exists() and len(pd.read_csv(act_path, dtype=str, keep_default_na=False)) == 1, "activity.csv é regravado com o evento migrado")

# ===========================================================================
# 5) Verificação de atualizações no GitHub (/api/update)
# ===========================================================================
print("== atualização: leitura do commit local sem Git")
SHA_A = "a" * 40
SHA_B = "b" * 40
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    git_dir = base / ".git"
    git_dir.mkdir()
    (git_dir / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    check(app_module._git_head(base) is None, "ref ausente ainda não tem commit")
    (git_dir / "refs" / "heads").mkdir(parents=True)
    (git_dir / "refs" / "heads" / "main").write_text(SHA_A + "\n", encoding="utf-8")
    check(app_module._git_head(base) == SHA_A, "commit lido de .git/refs/heads/main")
    (git_dir / "refs" / "heads" / "main").unlink()
    (git_dir / "packed-refs").write_text(f"# pack-refs\n{SHA_B} refs/heads/main\n", encoding="utf-8")
    check(app_module._git_head(base) == SHA_B, "commit lido de packed-refs")
    (git_dir / "HEAD").write_text(SHA_A + "\n", encoding="utf-8")
    check(app_module._git_head(base) == SHA_A, "HEAD destacado (detached) lido")
    (git_dir / "HEAD").write_text("lixo\n", encoding="utf-8")
    check(app_module._git_head(base) is None, "HEAD inválido retorna None")
    shutil.rmtree(git_dir)
    check(app_module._git_head(base) is None, "pasta sem .git retorna None")
    other = base / "outro"
    other.mkdir()
    (other / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (other / "refs" / "heads").mkdir(parents=True)
    (other / "refs" / "heads" / "main").write_text(SHA_A + "\n", encoding="utf-8")
    (base / ".git").write_text(f"gitdir: {other.as_posix()}\n", encoding="utf-8")
    check(app_module._git_head(base) == SHA_A, ".git em arquivo (worktree) aponta para o gitdir")

if (app_module.BASE_DIR / ".git").exists():
    check(app_module._git_head() is not None, "projeto local está em um clone Git")

print("== atualização: estados da checagem")
real_git_head = app_module._git_head
real_latest = app_module._fetch_latest_commit
real_ahead = app_module._fetch_ahead_by
calls = {"latest": 0, "ahead": 0}


def reset_update_cache():
    app_module._update_cache.update({"at": 0.0, "data": None, "ttl": 0.0})


try:
    app_module._git_head = lambda base_dir=None: SHA_A
    app_module._fetch_latest_commit = lambda: {"sha": SHA_A, "message": "Atualização", "date": "2026-12-22T12:00:00Z"}
    reset_update_cache()
    res = app_module.check_for_update()
    check(res["status"] == "up_to_date" and res["update_available"] is False, "commit igual ao remoto => up_to_date")
    check(res["current"] == SHA_A[:7] and res["latest"] == SHA_A[:7], "SHAs curtos no retorno")
    check(res["repo_url"] == "https://github.com/papelpexe/Estudar", "repo_url do projeto")

    def fake_latest():
        calls["latest"] += 1
        return {"sha": SHA_B, "message": "Nova versão", "date": "2026-12-22T12:00:00Z"}

    def fake_ahead(local, remote):
        calls["ahead"] += 1
        return 2

    app_module._fetch_latest_commit = fake_latest
    app_module._fetch_ahead_by = fake_ahead
    reset_update_cache()
    res = app_module.check_for_update()
    check(res["status"] == "update_available" and res["update_available"] is True, "remoto à frente => update_available")
    check(res["latest_message"] == "Nova versão" and res["latest_date"].endswith("Z"), "mensagem e data do commit remoto")
    check(res["compare_url"] == f"https://github.com/papelpexe/Estudar/compare/{SHA_A}...{SHA_B}", "link de comparação no GitHub")
    check(calls == {"latest": 1, "ahead": 1}, "consulta remota feita uma vez")
    res_cached = app_module.check_for_update()
    check(res_cached == res and calls == {"latest": 1, "ahead": 1}, "segunda chamada usa cache")
    app_module.check_for_update(force=True)
    check(calls["latest"] == 2, "force=True ignora o cache")

    app_module._git_head = lambda base_dir=None: SHA_A
    app_module._fetch_latest_commit = lambda: {"sha": SHA_B, "message": "Nova versão", "date": ""}
    app_module._fetch_ahead_by = lambda local, remote: 0
    reset_update_cache()
    res = app_module.check_for_update()
    check(res["status"] == "local_ahead" and res["update_available"] is False, "remoto atrás do local => local_ahead (sem aviso)")

    app_module._fetch_ahead_by = lambda local, remote: None
    reset_update_cache()
    res = app_module.check_for_update()
    check(res["status"] == "update_available", "se a comparação falhar, SHAs diferentes indicam atualização")

    def broken_latest():
        raise OSError("sem internet")

    app_module._fetch_latest_commit = broken_latest
    reset_update_cache()
    res = app_module.check_for_update()
    check(res["status"] == "unavailable" and res["update_available"] is False and "sem internet" in res["detail"], "falha de rede => unavailable sem erro")
    check(app_module._update_cache["ttl"] == app_module.UPDATE_ERROR_TTL, "falha fica em cache por menos tempo")

    app_module._git_head = lambda base_dir=None: None
    app_module._fetch_latest_commit = lambda: {"sha": SHA_B, "message": "Nova versão", "date": ""}
    reset_update_cache()
    res = app_module.check_for_update()
    check(res["status"] == "not_git" and res["update_available"] is False, "pasta sem Git => not_git")

    print("== atualização: rota /api/update")
    with tempfile.TemporaryDirectory() as tmp:
        app_module.PROGRESS_FILE = Path(tmp) / "progress.csv"
        client = app_module.create_app(checklist).test_client()
        fake_payload = {"status": "update_available", "update_available": True, "latest": "b" * 7, "current": "a" * 7}
        original_check = app_module.check_for_update
        app_module.check_for_update = lambda force=False: dict(fake_payload)
        try:
            r = client.get("/api/update")
            check(r.status_code == 200 and r.get_json() == fake_payload, "GET /api/update usa o verificador")
        finally:
            app_module.check_for_update = original_check

        def raising_check(force=False):
            raise RuntimeError("falha inesperada")

        app_module.check_for_update = raising_check
        try:
            r = client.get("/api/update")
            body = r.get_json()
            check(r.status_code == 200 and body["status"] == "unavailable" and body["update_available"] is False, "erro inesperado em /api/update não derruba a rota")
        finally:
            app_module.check_for_update = original_check
finally:
    app_module._git_head = real_git_head
    app_module._fetch_latest_commit = real_latest
    app_module._fetch_ahead_by = real_ahead
    reset_update_cache()

# ===========================================================================
# 6) Acesso pelo celular (modo rede local)
# ===========================================================================
print("== celular: modo rede local")
check(app_module._probe_host("0.0.0.0") == "127.0.0.1", "0.0.0.0 é sondado via 127.0.0.1")
check(app_module._probe_host("::") == "127.0.0.1", "endereço IPv6 amplo é sondado via 127.0.0.1")
check(app_module._probe_host("192.168.1.42") == "192.168.1.42", "IP específico é mantido")
check(app_module._probe_host("") == "127.0.0.1", "host vazio cai para 127.0.0.1")

ips = app_module.lan_ips()
check(isinstance(ips, list), "lan_ips retorna lista")
check(all(not ip.startswith("127.") and not ip.startswith("169.254.") for ip in ips), "lan_ips ignora loopback e link-local")

real_lan_ips = app_module.lan_ips
try:
    app_module.lan_ips = lambda: ["192.168.1.42"]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        urls = app_module._print_lan_urls(5050)
    text_out = out.getvalue()
    check(urls == ["http://192.168.1.42:5050/"], "URL do celular montada com IP e porta")
    check("http://192.168.1.42:5050/" in text_out and "Firewall" in text_out, "instruções de celular e firewall exibidas")

    app_module.lan_ips = lambda: []
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        urls = app_module._print_lan_urls(5050)
    check(urls == [] and "Não foi possível descobrir o IP" in out.getvalue(), "sem rede local, avisa sem quebrar")
finally:
    app_module.lan_ips = real_lan_ips

with tempfile.TemporaryDirectory() as tmp:
    app_module.PROGRESS_FILE = Path(tmp) / "progress.csv"
    lan_app = app_module.create_app(checklist)
    client = lan_app.test_client()
    check(client.get("/api/health").get_json().get("host") == "127.0.0.1", "health informa host local por padrão")
    lan_app.config["BIND_HOST"] = "0.0.0.0"
    check(client.get("/api/health").get_json().get("host") == "0.0.0.0", "health informa host de escuta do modo LAN")
    r = client.get("/api/data")
    check(r.status_code == 200, "App continua respondendo no modo LAN")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    busy_port = srv.getsockname()[1]
    check(app_module.port_in_use(busy_port, "0.0.0.0") is True, "porta ocupada é detectada no modo LAN")
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.bind(("127.0.0.1", 0))
    free_port = sock.getsockname()[1]
check(app_module.port_in_use(free_port, "0.0.0.0") is False, "porta livre é aceita no bind 0.0.0.0")

print("\nTodos os testes passaram.")
