import json
import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

BASE_DIR = Path(__file__).resolve().parents[2]  # .../SmartCredit/backend
DB_PATH = BASE_DIR / "database" / "smartcredit.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha_hash TEXT NOT NULL,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS solicitantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cpf TEXT NOT NULL UNIQUE,
                idade INTEGER NOT NULL,
                renda_mensal REAL NOT NULL,
                divida_atual REAL NOT NULL DEFAULT 0.0,
                tempo_emprego_meses INTEGER NOT NULL DEFAULT 0,
                historico_inadimplencia INTEGER NOT NULL DEFAULT 0,
                atributos_german_json TEXT,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS analises_credito (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                solicitante_id INTEGER NOT NULL,
                valor_solicitado REAL NOT NULL,
                prazo_meses INTEGER NOT NULL,
                probabilidade_risco REAL NOT NULL,
                score_estimado INTEGER NOT NULL,
                classificacao_risco TEXT NOT NULL,
                parecer_revisao_humana TEXT NOT NULL,
                justificativa_tecnica TEXT NOT NULL,
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (solicitante_id) REFERENCES solicitantes (id) ON DELETE CASCADE
            );
            """
        )

        email_admin = "admin@smartcredit.com"
        existente = cursor.execute(
            "SELECT id FROM usuarios WHERE email = ?", (email_admin,)
        ).fetchone()

        if not existente:
            cursor.execute(
                "INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)",
                (
                    "Administrador SmartCredit",
                    email_admin,
                    generate_password_hash("123456"),
                ),
            )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def parse_german_attrs(raw_json: str | None) -> dict:
    if not raw_json:
        return {}
    try:
        data = json.loads(raw_json)
        return data if isinstance(data, dict) else {}
    except (TypeError, ValueError):
        return {}