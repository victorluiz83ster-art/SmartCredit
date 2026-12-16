import sqlite3
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from app.core.database import get_connection

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def registrar_analista():
    dados = request.get_json(silent=True) or {}

    nome = str(dados.get("nome", "")).strip()
    email = str(dados.get("email", "")).strip().lower()
    senha = str(dados.get("senha", ""))

    if not nome or not email or len(senha) < 6:
        return (
            jsonify(
                {
                    "erro": "Informe nome, e-mail válido e senha com no mínimo 6 caracteres."
                }
            ),
            400,
        )

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)",
            (nome, email, generate_password_hash(senha)),
        )
        novo_id = cursor.lastrowid
        conn.commit()

        usuario = cursor.execute(
            "SELECT id, nome, email, criado_em FROM usuarios WHERE id = ?",
            (novo_id,),
        ).fetchone()

        return (
            jsonify(
                {
                    "mensagem": "Analista cadastrado com sucesso.",
                    "usuario": dict(usuario),
                }
            ),
            201,
        )
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({"erro": "Já existe uma conta cadastrada com este e-mail."}), 409
    finally:
        conn.close()


@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True) or {}
    email = str(dados.get("email", "")).strip().lower()
    senha = str(dados.get("senha", ""))

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, nome, email, senha_hash, criado_em FROM usuarios WHERE email = ?",
            (email,),
        ).fetchone()

        if not row or not check_password_hash(row["senha_hash"], senha):
            return jsonify({"erro": "E-mail ou senha inválidos."}), 401

        usuario_dict = {
            "id": row["id"],
            "nome": row["nome"],
            "email": row["email"],
            "criado_em": row["criado_em"],
        }
        return jsonify(
            {
                "token": f"token-demo-{row['id']}",
                "usuario": usuario_dict,
            }
        )
    finally:
        conn.close()