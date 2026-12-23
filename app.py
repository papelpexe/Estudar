"""Servidor local da plataforma Checklist ENEM 2027.

Uso, na raiz do projeto:
    python -X utf8 app.py            # inicia em http://127.0.0.1:5050
    python -X utf8 app.py --open     # inicia e abre o navegador
    python -X utf8 app.py --port 5080
    python -X utf8 app.py --lan      # libera acesso para celular na mesma rede/Wi-Fi
    python -X utf8 app.py --host 0.0.0.0   # equivalente a --lan

Persistência (pandas, arquivos CSV na pasta data/):
    progress.csv : progresso atual (uma linha por ação/tópico do checklist)
    activity.csv : histórico de conclusões por dia (alimenta o calendário)
    schedule.csv : cronograma semanal (matérias planejadas por dia da semana)
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import socket
import sys
import threading
import time
import urllib.request
import webbrowser
from datetime import datetime
from pathlib import Path

try:
    import pandas as pd
except ImportError:  # pragma: no cover
    sys.exit(
        "pandas não encontrado. Instale as dependências com:\n"
        "  python -m pip install -r requirements.txt"
    )

try:
    from flask import Flask, jsonify, request, send_from_directory
except ImportError:  # pragma: no cover
    sys.exit(
        "Flask não encontrado. Instale as dependências com:\n"
        "  python -m pip install -r requirements.txt"
    )

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"
CHECKLIST_FILE = DATA_DIR / "checklist.json"
PROGRESS_FILE = DATA_DIR / "progress.csv"

APP_ID = "checklist-enem-2027"
DEFAULT_PORT = 5050
HOST = "127.0.0.1"
LAN_HOST = "0.0.0.0"

WEEKDAYS = ("seg", "ter", "qua", "qui", "sex", "sab", "dom")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")

# Verificação de atualizações no GitHub (repositório público, sem autenticação).
UPDATE_REPO = "papelpexe/Estudar"
UPDATE_BRANCH = "main"
UPDATE_REPO_URL = f"https://github.com/{UPDATE_REPO}"
UPDATE_API_URL = f"https://api.github.com/repos/{UPDATE_REPO}"
UPDATE_CHECK_TTL = 15 * 60
UPDATE_ERROR_TTL = 3 * 60
UPDATE_TIMEOUT = 4.0


def load_checklist() -> dict:
    if not CHECKLIST_FILE.exists():
        raise SystemExit(
            "Arquivo data/checklist.json não encontrado.\n"
            "Gere os dados primeiro com: python -X utf8 tools/build_data.py"
        )
    with CHECKLIST_FILE.open(encoding="utf-8") as fh:
        return json.load(fh)


class ProgressError(ValueError):
    """Erro de validação ao atualizar o progresso, histórico ou cronograma."""


class ProgressStore:
    """Estado salvo em CSV via pandas.

    - progress.csv: content_id, part, done, updated_at
    - activity.csv: date, subject, content_id, part, at
    - schedule.csv: weekday, subject
    """

    COLUMNS = ["content_id", "part", "done", "updated_at"]
    ACTIVITY_COLUMNS = ["date", "subject", "content_id", "part", "at"]
    SCHEDULE_COLUMNS = ["weekday", "subject"]

    def __init__(self, checklist: dict, path: Path):
        self.path = path
        self.activity_path = path.with_name("activity.csv")
        self.schedule_path = path.with_name("schedule.csv")
        self.lock = threading.RLock()
        self.content_parts: dict[str, list[str]] = {}
        self.subjects: dict[str, str] = {}
        self.subject_order = [s["slug"] for s in checklist["subjects"]]
        self.valid_subjects = set(self.subject_order)
        for content in checklist["contents"]:
            parts = [f"action:{action['key']}" for action in content["actions"]]
            parts += [f"topic:{index}" for index in range(len(content["topics"]))]
            self.content_parts[content["id"]] = parts
            self.subjects[content["id"]] = content["subject"]
        self.valid_parts = {cid: set(parts) for cid, parts in self.content_parts.items()}
        self.done: set[tuple[str, str]] = set()
        self.updated_at: dict[tuple[str, str], str] = {}
        self.saved_at: str | None = None
        self.activity: list[dict[str, str]] = []
        self._activity_keys: set[tuple[str, str, str]] = set()
        self.activity_saved_at: str | None = None
        self.schedule: dict[str, set[str]] = {day: set() for day in WEEKDAYS}
        self.schedule_saved_at: str | None = None
        self.warnings: list[str] = []
        self._load()
        self._load_activity()
        self._load_schedule()

    # ------------------------------------------------------------------ utils
    @staticmethod
    def _now() -> str:
        return datetime.now().astimezone().isoformat(timespec="seconds")

    @staticmethod
    def _mtime_iso(path: Path) -> str | None:
        try:
            return datetime.fromtimestamp(path.stat().st_mtime).astimezone().isoformat(timespec="seconds")
        except OSError:
            return None

    def _quarantine(self, path: Path, reason: str) -> None:
        backup = path.with_name(path.name + ".corrompido")
        try:
            os.replace(path, backup)
            self.warnings.append(
                f"{path.name} inválido ({reason}); backup salvo em {backup.name}."
            )
        except OSError:
            self.warnings.append(
                f"{path.name} inválido ({reason}); não foi possível criar backup."
            )

    @staticmethod
    def _write_csv(path: Path, df: pd.DataFrame) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        df.to_csv(tmp, index=False, encoding="utf-8")
        os.replace(tmp, path)

    # ------------------------------------------------------- progress (checklist)
    def _load(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._save()
            self.saved_at = None
            return

        try:
            df = pd.read_csv(self.path, dtype=str, keep_default_na=False)
        except Exception as exc:  # CSV corrompido / vazio / binário
            self._quarantine(self.path, f"falha ao ler: {exc}")
            self._save()
            return

        required = {"content_id", "part", "done"}
        if not required.issubset(df.columns):
            self._quarantine(self.path, "colunas obrigatórias ausentes")
            self._save()
            return

        ignored = 0
        updated_col = (
            df["updated_at"].astype(str)
            if "updated_at" in df.columns
            else pd.Series([""] * len(df), index=df.index)
        )
        done_col = df["done"].astype(str).str.strip().str.lower()

        for cid, part, done_value, updated in zip(
            df["content_id"], df["part"], done_col, updated_col
        ):
            cid = str(cid).strip()
            part = str(part).strip()
            if part not in self.valid_parts.get(cid, set()):
                ignored += 1
                continue
            if done_value in ("true", "1", "yes", "sim"):
                key = (cid, part)
                self.done.add(key)
                stamp = str(updated).strip()
                if stamp and stamp.lower() != "nan":
                    self.updated_at[key] = stamp

        if ignored:
            self.warnings.append(
                f"{ignored} linha(s) desconhecida(s) ignorada(s) em {self.path.name}."
            )
        self.saved_at = self._mtime_iso(self.path)

    def _save(self) -> None:
        rows = []
        for cid, parts in self.content_parts.items():
            for part in parts:
                key = (cid, part)
                is_done = key in self.done
                rows.append(
                    {
                        "content_id": cid,
                        "part": part,
                        "done": is_done,
                        "updated_at": self.updated_at.get(key, "") if is_done else "",
                    }
                )
        df = pd.DataFrame(rows, columns=self.COLUMNS)
        self._write_csv(self.path, df)
        self.saved_at = self._now()

    # ----------------------------------------------------- activity (calendar)
    def _load_activity(self) -> None:
        self.activity = []
        self._activity_keys = set()
        self.activity_saved_at = None
        if not self.activity_path.exists():
            self._seed_activity()
            self._save_activity()
            return

        try:
            df = pd.read_csv(self.activity_path, dtype=str, keep_default_na=False)
        except Exception as exc:
            self._quarantine(self.activity_path, f"falha ao ler: {exc}")
            self._save_activity()
            return

        required = {"date", "content_id", "part"}
        if not required.issubset(df.columns):
            self._quarantine(self.activity_path, "colunas obrigatórias ausentes")
            self._save_activity()
            return

        at_col = (
            df["at"].astype(str)
            if "at" in df.columns
            else pd.Series([""] * len(df), index=df.index)
        )
        ignored = 0
        for date, cid, part, at in zip(df["date"], df["content_id"], df["part"], at_col):
            date = str(date).strip()
            cid = str(cid).strip()
            part = str(part).strip()
            if not DATE_RE.match(date) or part not in self.valid_parts.get(cid, set()):
                ignored += 1
                continue
            key = (date, cid, part)
            if key in self._activity_keys:
                continue
            self._activity_keys.add(key)
            stamp = str(at).strip()
            self.activity.append(
                {
                    "date": date,
                    "subject": self.subjects[cid],
                    "content_id": cid,
                    "part": part,
                    "at": "" if stamp.lower() == "nan" else stamp,
                }
            )
        self._sort_activity()
        if ignored:
            self.warnings.append(
                f"{ignored} linha(s) desconhecida(s) ignorada(s) em {self.activity_path.name}."
            )
        self.activity_saved_at = self._mtime_iso(self.activity_path)

    def _seed_activity(self) -> None:
        """Migra o histórico quando activity.csv ainda não existe: usa o updated_at do progresso."""
        for cid, parts in self.content_parts.items():
            for part in parts:
                key = (cid, part)
                if key not in self.done:
                    continue
                stamp = self.updated_at.get(key, "")
                day = stamp[:10]
                if len(stamp) < 10 or not DATE_RE.match(day):
                    continue
                akey = (day, cid, part)
                if akey in self._activity_keys:
                    continue
                self._activity_keys.add(akey)
                self.activity.append(
                    {
                        "date": day,
                        "subject": self.subjects[cid],
                        "content_id": cid,
                        "part": part,
                        "at": stamp,
                    }
                )
        self._sort_activity()

    def _sort_activity(self) -> None:
        order = {slug: i for i, slug in enumerate(self.subject_order)}
        self.activity.sort(
            key=lambda a: (a["date"], a["at"], order.get(a["subject"], 99), a["content_id"], a["part"])
        )

    def _save_activity(self) -> None:
        rows = [
            {
                "date": a["date"],
                "subject": a["subject"],
                "content_id": a["content_id"],
                "part": a["part"],
                "at": a["at"],
            }
            for a in self.activity
        ]
        df = pd.DataFrame(rows, columns=self.ACTIVITY_COLUMNS)
        self._write_csv(self.activity_path, df)
        self.activity_saved_at = self._now()

    def _log_activity(self, cid: str, part: str, stamp: str) -> dict[str, str] | None:
        """Registra a conclusão do item no dia (sem duplicar no mesmo dia)."""
        day = stamp[:10]
        key = (day, cid, part)
        if key in self._activity_keys:
            return None
        self._activity_keys.add(key)
        event = {
            "date": day,
            "subject": self.subjects[cid],
            "content_id": cid,
            "part": part,
        }
        self.activity.append({**event, "at": stamp})
        self._sort_activity()
        return self._public_event(event)

    @staticmethod
    def _public_event(event: dict[str, str]) -> dict[str, str]:
        return {
            "date": event["date"],
            "subject": event["subject"],
            "content_id": event["content_id"],
            "part": event["part"],
        }

    def activity_snapshot(self) -> dict:
        with self.lock:
            return {
                "activity": [self._public_event(a) for a in self.activity],
                "saved_at": self.activity_saved_at,
            }

    # ------------------------------------------------------ schedule (planner)
    def _load_schedule(self) -> None:
        self.schedule = {day: set() for day in WEEKDAYS}
        self.schedule_saved_at = None
        if not self.schedule_path.exists():
            self._save_schedule()
            return

        try:
            df = pd.read_csv(self.schedule_path, dtype=str, keep_default_na=False)
        except Exception as exc:
            self._quarantine(self.schedule_path, f"falha ao ler: {exc}")
            self._save_schedule()
            return

        if not {"weekday", "subject"}.issubset(df.columns):
            self._quarantine(self.schedule_path, "colunas obrigatórias ausentes")
            self._save_schedule()
            return

        ignored = 0
        for weekday, subject in zip(df["weekday"], df["subject"]):
            weekday = str(weekday).strip().lower()
            subject = str(subject).strip()
            if weekday not in self.schedule or subject not in self.valid_subjects:
                ignored += 1
                continue
            self.schedule[weekday].add(subject)
        if ignored:
            self.warnings.append(
                f"{ignored} linha(s) desconhecida(s) ignorada(s) em {self.schedule_path.name}."
            )
        self.schedule_saved_at = self._mtime_iso(self.schedule_path)

    def _save_schedule(self) -> None:
        rows = []
        for weekday in WEEKDAYS:
            for subject in self.subject_order:
                if subject in self.schedule[weekday]:
                    rows.append({"weekday": weekday, "subject": subject})
        df = pd.DataFrame(rows, columns=self.SCHEDULE_COLUMNS)
        self._write_csv(self.schedule_path, df)
        self.schedule_saved_at = self._now()

    def schedule_snapshot(self) -> dict:
        with self.lock:
            return {
                "days": {
                    day: [s for s in self.subject_order if s in self.schedule[day]]
                    for day in WEEKDAYS
                },
                "saved_at": self.schedule_saved_at,
            }

    # ---------------------------------------------------------------- queries
    def snapshot(self) -> dict:
        with self.lock:
            done: dict[str, list[str]] = {}
            for cid, parts in self.content_parts.items():
                arr = [part for part in parts if (cid, part) in self.done]
                if arr:
                    done[cid] = arr
            return {"done": done, "saved_at": self.saved_at}

    # -------------------------------------------------------------- mutations
    def set_part(self, cid: str, part: str, done: bool) -> dict:
        with self.lock:
            if cid not in self.valid_parts:
                raise ProgressError(f"Conteúdo desconhecido: {cid}")
            if part not in self.valid_parts[cid]:
                raise ProgressError(f"Item desconhecido para {cid}: {part}")
            key = (cid, part)
            added: list[dict[str, str]] = []
            if done:
                if key not in self.done:
                    stamp = self._now()
                    self.done.add(key)
                    self.updated_at[key] = stamp
                    event = self._log_activity(cid, part, stamp)
                    if event:
                        added.append(event)
            else:
                self.done.discard(key)
                self.updated_at.pop(key, None)
            self._save()
            if added:
                self._save_activity()
            return {**self.snapshot(), "added": added}

    def set_all(self, cid: str, done: bool) -> dict:
        with self.lock:
            if cid not in self.valid_parts:
                raise ProgressError(f"Conteúdo desconhecido: {cid}")
            stamp = self._now()
            added: list[dict[str, str]] = []
            for part in self.content_parts[cid]:
                key = (cid, part)
                if done:
                    if key not in self.done:
                        self.done.add(key)
                        self.updated_at[key] = stamp
                        event = self._log_activity(cid, part, stamp)
                        if event:
                            added.append(event)
                else:
                    self.done.discard(key)
                    self.updated_at.pop(key, None)
            self._save()
            if added:
                self._save_activity()
            return {**self.snapshot(), "added": added}

    def set_plan(self, weekday: str, subject: str, planned: bool) -> dict:
        with self.lock:
            if weekday not in self.schedule:
                raise ProgressError(f"Dia da semana inválido: {weekday}")
            if subject not in self.valid_subjects:
                raise ProgressError(f"Matéria inválida: {subject}")
            if planned:
                self.schedule[weekday].add(subject)
            else:
                self.schedule[weekday].discard(subject)
            self._save_schedule()
            return self.schedule_snapshot()

    def clear_schedule(self) -> dict:
        with self.lock:
            for day in WEEKDAYS:
                self.schedule[day].clear()
            self._save_schedule()
            return self.schedule_snapshot()

    def reset(self) -> dict:
        with self.lock:
            self.done.clear()
            self.updated_at.clear()
            self._save()
            self.activity.clear()
            self._activity_keys.clear()
            self._save_activity()
            return {**self.snapshot(), "added": []}


# ------------------------------------------------------- update check (GitHub)
_update_cache: dict[str, object] = {"at": 0.0, "data": None, "ttl": 0.0}
_update_lock = threading.Lock()


def _resolve_git_dir(base_dir: Path | None = None) -> Path | None:
    base_dir = base_dir or BASE_DIR
    git_path = base_dir / ".git"
    try:
        if git_path.is_dir():
            return git_path
        if git_path.is_file():
            text = git_path.read_text(encoding="utf-8", errors="replace").strip()
            if text.lower().startswith("gitdir:"):
                target = Path(text.split(":", 1)[1].strip())
                return target if target.is_absolute() else (base_dir / target).resolve()
    except OSError:
        return None
    return None


def _git_head(base_dir: Path | None = None) -> str | None:
    """Lê o commit atual do clone sem executar o Git."""
    git_dir = _resolve_git_dir(base_dir)
    if git_dir is None:
        return None
    try:
        head = (git_dir / "HEAD").read_text(encoding="utf-8", errors="replace").strip()
        if not head.startswith("ref:"):
            head = head.lower()
            return head if SHA_RE.match(head) else None
        ref = head.split(":", 1)[1].strip()
        ref_file = git_dir / ref
        if ref_file.is_file():
            sha = ref_file.read_text(encoding="utf-8", errors="replace").strip().lower()
            return sha if SHA_RE.match(sha) else None
        packed = git_dir / "packed-refs"
        if packed.is_file():
            for line in packed.read_text(encoding="utf-8", errors="replace").splitlines():
                parts = line.strip().split()
                if len(parts) == 2 and parts[1] == ref:
                    sha = parts[0].lower()
                    return sha if SHA_RE.match(sha) else None
    except OSError:
        return None
    return None


def _github_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{APP_ID}-update-check",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(req, timeout=UPDATE_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_latest_commit() -> dict[str, str]:
    data = _github_json(f"{UPDATE_API_URL}/commits/{UPDATE_BRANCH}")
    sha = str(data.get("sha", "")).lower() if isinstance(data, dict) else ""
    if not SHA_RE.match(sha):
        raise ValueError("resposta inválida do GitHub")
    commit = data.get("commit") if isinstance(data.get("commit"), dict) else {}
    message = str(commit.get("message") or "").splitlines()
    committer = commit.get("committer") if isinstance(commit.get("committer"), dict) else {}
    return {
        "sha": sha,
        "message": (message[0].strip()[:160] if message else ""),
        "date": str(committer.get("date") or ""),
    }


def _fetch_ahead_by(local: str, remote: str) -> int | None:
    """Quantos commits o remoto tem a mais que o local (None se não der para saber)."""
    try:
        data = _github_json(f"{UPDATE_API_URL}/compare/{local}...{remote}")
    except Exception:
        return None
    ahead = data.get("ahead_by") if isinstance(data, dict) else None
    return ahead if isinstance(ahead, int) else None


def _collect_update_status() -> tuple[dict, float]:
    local = _git_head()
    status: dict[str, object] = {
        "enabled": True,
        "repo_url": UPDATE_REPO_URL,
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "current": local[:7] if local else None,
        "latest": None,
        "latest_message": "",
        "latest_date": "",
        "latest_url": UPDATE_REPO_URL,
        "compare_url": UPDATE_REPO_URL,
        "update_available": False,
    }
    try:
        remote = _fetch_latest_commit()
    except Exception as exc:  # sem internet, limite da API, timeout etc.
        return {**status, "status": "unavailable", "detail": str(exc)[:160]}, UPDATE_ERROR_TTL

    latest = remote["sha"]
    status.update(
        {
            "latest": latest[:7],
            "latest_message": remote["message"],
            "latest_date": remote["date"],
            "latest_url": f"{UPDATE_REPO_URL}/commit/{latest}",
            "compare_url": f"{UPDATE_REPO_URL}/commit/{latest}",
        }
    )
    if not local:
        return {**status, "status": "not_git"}, UPDATE_CHECK_TTL
    if local == latest:
        return {**status, "status": "up_to_date"}, UPDATE_CHECK_TTL

    status["compare_url"] = f"{UPDATE_REPO_URL}/compare/{local}...{latest}"
    ahead_by = _fetch_ahead_by(local, latest)
    if ahead_by is not None and ahead_by <= 0:
        return {**status, "status": "local_ahead"}, UPDATE_CHECK_TTL
    return {**status, "status": "update_available", "update_available": True}, UPDATE_CHECK_TTL


def check_for_update(force: bool = False) -> dict:
    now = time.time()
    with _update_lock:
        cached = _update_cache.get("data")
        if (
            cached is not None
            and not force
            and now - float(_update_cache.get("at", 0.0)) < float(_update_cache.get("ttl", 0.0))
        ):
            return dict(cached)  # type: ignore[arg-type]
    data, ttl = _collect_update_status()
    with _update_lock:
        _update_cache.update({"at": time.time(), "data": data, "ttl": ttl})
    return dict(data)


# --------------------------------------------------------------------------- app
def create_app(checklist: dict | None = None) -> Flask:
    checklist = checklist if checklist is not None else load_checklist()
    store = ProgressStore(checklist, PROGRESS_FILE)

    for warning in store.warnings:
        print(f"[aviso] {warning}")

    app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="/static")
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
    app.json.ensure_ascii = False
    app.config["STORE"] = store

    @app.after_request
    def no_cache_api(response):
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def index():
        return send_from_directory(STATIC_DIR, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "ok": True,
                "app": APP_ID,
                "version": checklist["meta"].get("version", 1),
                "host": app.config.get("BIND_HOST", HOST),
            }
        )

    @app.get("/api/update")
    def api_update():
        try:
            return jsonify(check_for_update())
        except Exception as exc:
            return jsonify(
                {
                    "enabled": True,
                    "status": "unavailable",
                    "update_available": False,
                    "repo_url": UPDATE_REPO_URL,
                    "detail": str(exc)[:160],
                    "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                }
            )

    @app.get("/api/data")
    def api_data():
        return jsonify(checklist)

    @app.get("/api/progress")
    def api_progress():
        return jsonify(store.snapshot())

    @app.post("/api/progress")
    def api_progress_update():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Envie um objeto JSON no corpo da requisição."}), 400

        cid = payload.get("content_id")
        if not isinstance(cid, str) or not cid.strip():
            return jsonify({"error": "Informe 'content_id'."}), 400
        cid = cid.strip()

        try:
            if "all" in payload:
                if not isinstance(payload["all"], bool):
                    return jsonify({"error": "'all' deve ser booleano."}), 400
                snapshot = store.set_all(cid, payload["all"])
            else:
                part = payload.get("part")
                done = payload.get("done")
                if not isinstance(part, str) or not part.strip():
                    return jsonify({"error": "Informe 'part' ou 'all'."}), 400
                if not isinstance(done, bool):
                    return jsonify({"error": "'done' deve ser booleano."}), 400
                snapshot = store.set_part(cid, part.strip(), done)
        except ProgressError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify(snapshot)

    @app.get("/api/activity")
    def api_activity():
        return jsonify(store.activity_snapshot())

    @app.get("/api/schedule")
    def api_schedule():
        return jsonify(store.schedule_snapshot())

    @app.post("/api/schedule")
    def api_schedule_update():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"error": "Envie um objeto JSON no corpo da requisição."}), 400

        try:
            if "clear" in payload:
                if payload["clear"] is not True:
                    return jsonify({"error": "'clear' deve ser true para limpar o cronograma."}), 400
                snapshot = store.clear_schedule()
            else:
                weekday = payload.get("weekday")
                subject = payload.get("subject")
                planned = payload.get("planned")
                if not isinstance(weekday, str) or weekday not in store.schedule:
                    return jsonify({"error": "Informe um 'weekday' válido (seg, ter, qua, qui, sex, sab, dom)."}), 400
                if not isinstance(subject, str) or subject not in store.valid_subjects:
                    return jsonify({"error": "Informe uma matéria válida em 'subject'."}), 400
                if not isinstance(planned, bool):
                    return jsonify({"error": "'planned' deve ser booleano."}), 400
                snapshot = store.set_plan(weekday, subject, planned)
        except ProgressError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify(snapshot)

    @app.post("/api/reset")
    def api_reset():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or payload.get("confirm") is not True:
            return jsonify({"error": "Envie {\"confirm\": true} para zerar o progresso."}), 400
        return jsonify(store.reset())

    return app


# ------------------------------------------------------------------------ runner
def _probe_host(bind_host: str) -> str:
    """Endereço usado para falar com o próprio servidor (0.0.0.0 não é um destino)."""
    host = (bind_host or HOST).strip()
    return "127.0.0.1" if host in ("0.0.0.0", "::", "") else host


def port_in_use(port: int, host: str = HOST) -> bool:
    probe = _probe_host(host)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.25)
        if sock.connect_ex((probe, port)) == 0:
            return True
    if probe != host:
        # Em bind amplo (0.0.0.0), confirma se a porta ainda pode ser reservada.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((host, port))
            except OSError:
                return True
    return False


def _health_info(port: int, host: str = HOST) -> dict | None:
    probe = _probe_host(host)
    try:
        with urllib.request.urlopen(f"http://{probe}:{port}/api/health", timeout=0.7) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if isinstance(data, dict) and data.get("app") == APP_ID:
            return data
    except Exception:
        pass
    return None


def is_our_server(port: int, host: str = HOST) -> bool:
    return _health_info(port, host) is not None


def resolve_port(preferred: int, host: str = HOST) -> tuple[int, bool]:
    """Retorna (porta, ja_rodando)."""
    for offset in range(0, 20):
        port = preferred + offset
        if port_in_use(port, host):
            if is_our_server(port, host):
                return port, True
            continue
        return port, False
    raise SystemExit(
        f"Nenhuma porta livre entre {preferred} e {preferred + 19}. "
        "Use --port para escolher outra porta."
    )


def lan_ips() -> list[str]:
    """IPs IPv4 deste computador visíveis na rede local (Wi-Fi/Ethernet/VPN)."""
    candidates: list[str] = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(0.2)
            # UDP connect não envia pacote; serve apenas para descobrir a interface de saída.
            sock.connect(("8.8.8.8", 80))
            candidates.append(sock.getsockname()[0])
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            candidates.append(info[4][0])
    except OSError:
        pass
    ips: list[str] = []
    for ip in candidates:
        if not ip or ip in ips or ip.startswith("127.") or ip.startswith("169.254.") or ip == "0.0.0.0":
            continue
        ips.append(ip)
    return ips


def _print_lan_urls(port: int) -> list[str]:
    urls = [f"http://{ip}:{port}/" for ip in lan_ips()]
    if urls:
        print("  No celular (conecte no mesmo Wi-Fi/rede):")
        for url in urls:
            print(f"    {url}")
        print("  Se não conectar, permita o Python no Firewall do Windows (redes privadas).")
    else:
        print("  Não foi possível descobrir o IP deste computador na rede local.")
        print("  Verifique se o Wi-Fi está conectado e tente novamente.")
    return urls


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor local do Checklist ENEM 2027")
    parser.add_argument("--open", action="store_true", help="abre o navegador ao iniciar")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("PORT", DEFAULT_PORT)),
        help=f"porta HTTP (padrão: {DEFAULT_PORT} ou variável de ambiente PORT)",
    )
    host_group = parser.add_mutually_exclusive_group()
    host_group.add_argument(
        "--lan",
        action="store_true",
        help="libera o acesso pelo celular na mesma rede Wi-Fi (equivale a --host 0.0.0.0)",
    )
    host_group.add_argument(
        "--host",
        default=os.environ.get("APP_HOST", HOST),
        help=f"endereço de escuta (padrão: {HOST}; use 0.0.0.0 ou --lan para a rede local)",
    )
    args = parser.parse_args()

    bind_host = (LAN_HOST if args.lan else args.host or HOST).strip()
    lan_mode = bind_host not in ("127.0.0.1", "localhost", "")
    checklist = load_checklist()
    port, running = resolve_port(args.port, bind_host)
    local_url = f"http://{_probe_host(bind_host)}:{port}/"

    if running:
        info = _health_info(port, bind_host) or {}
        existing_host = str(info.get("host") or HOST)
        existing_lan = existing_host not in ("127.0.0.1", "localhost", "")
        if lan_mode and not existing_lan:
            print(f"O Checklist ENEM 2027 já está rodando, mas só neste computador ({local_url}).")
            print("Feche o terminal onde ele está aberto (Ctrl+C) e execute este comando novamente")
            print("para liberar o acesso pelo celular.")
            raise SystemExit(1)
        print(f"O Checklist ENEM 2027 já está rodando em {local_url}")
        if lan_mode:
            _print_lan_urls(port)
        if args.open:
            webbrowser.open(local_url)
        return

    app = create_app(checklist)
    app.config["BIND_HOST"] = bind_host
    if port != args.port:
        print(f"A porta {args.port} está em uso; usando a porta {port}.")

    print("=" * 64)
    print("  Checklist ENEM 2027 · Plataforma de Estudos")
    if lan_mode:
        print(f"  Neste computador: {local_url}")
        print("  Modo celular ativado (aceita conexões da rede local).")
        _print_lan_urls(port)
        print("  Atenção: sem senha — use apenas em redes confiáveis.")
    else:
        print(f"  Abra no navegador: {local_url}")
    print("  Progresso salvo em: data\\progress.csv")
    print("  Calendário em: data\\activity.csv | Cronograma em: data\\schedule.csv")
    print("  Pressione Ctrl+C para encerrar.")
    print("=" * 64)
    sys.stdout.flush()

    if args.open:
        threading.Timer(0.8, lambda: webbrowser.open(local_url)).start()

    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    try:
        app.run(host=bind_host, port=port, debug=False, threaded=True, use_reloader=False)
    except OSError as exc:
        raise SystemExit(f"Não foi possível iniciar o servidor em {bind_host}:{port}: {exc}")


if __name__ == "__main__":
    main()
