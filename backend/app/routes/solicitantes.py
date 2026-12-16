import json
import sqlite3
from flask import Blueprint, request, jsonify
from app.core.database import get_connection, parse_german_attrs

solicitantes_bp = Blueprint("solicitantes", __name__, url_prefix="/api/solicitantes")


def _row_to_solicitante(row: sqlite3.Row) -> dict:
    item = dict(row)
    item["atributos_german"] = parse_german_attrs(item.pop("atributos_german_json", None))
    return item


def _parse_float_seguro(valor, padrao: float = 0.0) -> float:
    if valor is None:
        return padrao
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip()
    if not texto:
        return padrao
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return float(texto)


@solicitantes_bp.get("")
def listar_solicitantes():
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM solicitantes ORDER BY id DESC"
        ).fetchall()
        return jsonify([_row_to_solicitante(r) for r in rows])
    finally:
        conn.close()


@solicitantes_bp.get("/<int:solicitante_id>")
def obter_solicitante(solicitante_id: int):
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM solicitantes WHERE id = ?", (solicitante_id,)
        ).fetchone()
        if not row:
            return jsonify({"erro": "Solicitante não encontrado."}), 404
        return jsonify(_row_to_solicitante(row))
    finally:
        conn.close()


@solicitantes_bp.route("", methods=["POST", "PUT", "PATCH"])
def criar_ou_atualizar_na_raiz():
    dados = request.get_json(silent=True) or {}

    # Se o front-end enviar o 'id' dentro do JSON na rota raiz /api/solicitantes
    id_payload = dados.get("id") or dados.get("solicitante_id")
    if id_payload is not None and str(id_payload).strip().isdigit():
        return atualizar_solicitante(int(id_payload))

    if request.method in ("PUT", "PATCH"):
        return jsonify({"erro": "ID do solicitante não informado para edição."}), 400

    nome = str(dados.get("nome", "")).strip()
    cpf = str(dados.get("cpf", "")).strip()
    if not nome or not cpf:
        return jsonify({"erro": "Nome e CPF são obrigatórios."}), 400

    try:
        idade = int(dados.get("idade", 30))
        renda_mensal = _parse_float_seguro(dados.get("renda_mensal", 0))
        divida_atual = _parse_float_seguro(dados.get("divida_atual", 0))
        tempo_emprego_meses = int(dados.get("tempo_emprego_meses", 0))
        historico_inadimplencia = int(dados.get("historico_inadimplencia", 0))
    except (TypeError, ValueError):
        return jsonify({"erro": "Valores numéricos inválidos no cadastro."}), 400

    atributos_german = dados.get("atributos_german") or {}
    atributos_json = json.dumps(atributos_german, ensure_ascii=False)

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO solicitantes (
                nome, cpf, idade, renda_mensal, divida_atual,
                tempo_emprego_meses, historico_inadimplencia, atributos_german_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nome,
                cpf,
                idade,
                renda_mensal,
                divida_atual,
                tempo_emprego_meses,
                historico_inadimplencia,
                atributos_json,
            ),
        )
        novo_id = cursor.lastrowid
        conn.commit()

        row = cursor.execute(
            "SELECT * FROM solicitantes WHERE id = ?", (novo_id,)
        ).fetchone()
        return jsonify(_row_to_solicitante(row)), 201
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({"erro": "Já existe um solicitante cadastrado com este CPF."}), 409
    finally:
        conn.close()


@solicitantes_bp.route("/<int:solicitante_id>", methods=["PUT", "PATCH", "POST"])
def atualizar_solicitante(solicitante_id: int):
    dados = request.get_json(silent=True) or {}

    conn = get_connection()
    try:
        atual = conn.execute(
            "SELECT * FROM solicitantes WHERE id = ?", (solicitante_id,)
        ).fetchone()
        if not atual:
            return jsonify({"erro": "Solicitante não encontrado."}), 404

        nome = str(dados.get("nome", atual["nome"])).strip()
        cpf = str(dados.get("cpf", atual["cpf"])).strip()
        idade = int(dados.get("idade", atual["idade"]))
        renda_mensal = _parse_float_seguro(dados.get("renda_mensal", atual["renda_mensal"]))
        divida_atual = _parse_float_seguro(dados.get("divida_atual", atual["divida_atual"]))
        tempo_emprego_meses = int(
            dados.get("tempo_emprego_meses", atual["tempo_emprego_meses"])
        )
        historico_inadimplencia = int(
            dados.get("historico_inadimplencia", atual["historico_inadimplencia"])
        )

        atributos_german = dados.get("atributos_german")
        atributos_json = (
            json.dumps(atributos_german, ensure_ascii=False)
            if isinstance(atributos_german, dict)
            else atual["atributos_german_json"]
        )

        conn.execute(
            """
            UPDATE solicitantes
               SET nome = ?,
                   cpf = ?,
                   idade = ?,
                   renda_mensal = ?,
                   divida_atual = ?,
                   tempo_emprego_meses = ?,
                   historico_inadimplencia = ?,
                   atributos_german_json = ?
             WHERE id = ?
            """,
            (
                nome,
                cpf,
                idade,
                renda_mensal,
                divida_atual,
                tempo_emprego_meses,
                historico_inadimplencia,
                atributos_json,
                solicitante_id,
            ),
        )
        conn.commit()

        atualizado = conn.execute(
            "SELECT * FROM solicitantes WHERE id = ?", (solicitante_id,)
        ).fetchone()
        return jsonify(_row_to_solicitante(atualizado))
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({"erro": "CPF já vinculado a outro solicitante."}), 409
    finally:
        conn.close()


@solicitantes_bp.delete("/<int:solicitante_id>")
def excluir_solicitante(solicitante_id: int):
    conn = get_connection()
    try:
        existente = conn.execute(
            "SELECT id FROM solicitantes WHERE id = ?", (solicitante_id,)
        ).fetchone()
        if not existente:
            return jsonify({"erro": "Solicitante não encontrado."}), 404

        conn.execute("DELETE FROM solicitantes WHERE id = ?", (solicitante_id,))
        conn.commit()
        return jsonify({"mensagem": "Solicitante removido com sucesso."})
    finally:
        conn.close()