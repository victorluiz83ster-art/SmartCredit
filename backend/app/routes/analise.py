from flask import Blueprint, request, jsonify
from app.core.database import get_connection, parse_german_attrs

analise_bp = Blueprint("analise", __name__, url_prefix="/api/analise")

AVISO_GOVERNANCA = (
    "Finalidade acadêmica e demonstrativa: estimativa de apoio à análise de risco, "
    "não substitui o julgamento humano nem constitui decisão automatizada isolada. "
    "Toda avaliação requer revisão humana, atenção a vieses algorítmicos e "
    "observância à LGPD e à privacidade de dados."
)


def _classificar_risco(probabilidade: float) -> tuple[str, str]:
    prob_limitada = min(max(float(probabilidade), 0.0), 1.0)
    if prob_limitada < 0.35:
        return (
            "Baixo Risco",
            "Estimativa de menor risco — encaminhar para revisão humana padrão.",
        )
    if prob_limitada < 0.65:
        return (
            "Risco Moderado",
            "Estimativa intermediária — requer revisão humana detalhada de renda e obrigações.",
        )
    return (
        "Alto Risco",
        "Sinalização de risco elevado — requer revisão humana criteriosa antes de qualquer conclusão.",
    )


def _estimar_risco(
    solicitante: dict,
    valor_solicitado: float,
    prazo_meses: int,
    atributos_combinados: dict,
) -> dict:
    # 1. Tenta usar o pipeline treinado (.joblib do German Credit Data), se disponível
    try:
        from app.services.model_service import ModelService

        servico = ModelService()
        if hasattr(servico, "avaliar"):
            resultado_modelo = servico.avaliar(
                solicitante, valor_solicitado, prazo_meses, atributos_combinados
            )
            if isinstance(resultado_modelo, dict) and "probabilidade_risco" in resultado_modelo:
                prob = min(max(float(resultado_modelo["probabilidade_risco"]), 0.0), 1.0)
                score = int(
                    resultado_modelo.get("score_estimado", round((1.0 - prob) * 1000))
                )
                classificacao, parecer_padrao = _classificar_risco(prob)
                return {
                    "probabilidade_risco": round(prob, 4),
                    "score_estimado": max(0, min(1000, score)),
                    "classificacao_risco": resultado_modelo.get(
                        "classificacao_risco", classificacao
                    ),
                    "parecer_revisao_humana": resultado_modelo.get(
                        "parecer_revisao_humana", parecer_padrao
                    ),
                    "justificativa_tecnica": resultado_modelo.get(
                        "justificativa_tecnica",
                        "Estimativa gerada pelo pipeline de ML treinado no German Credit Data (apoio à análise).",
                    ),
                }
    except Exception:
        # Cai no fallback demonstrativo caso o .joblib ainda não exista ou não seja compatível
        pass

    # 2. Fallback demonstrativo determinístico para apoio acadêmico
    renda = max(float(solicitante.get("renda_mensal") or 1.0), 1.0)
    divida = max(float(solicitante.get("divida_atual") or 0.0), 0.0)
    parcela_estimada = valor_solicitado / max(int(prazo_meses), 1)
    comprometimento = (divida + parcela_estimada) / renda
    historico = 1 if int(solicitante.get("historico_inadimplencia") or 0) else 0

    prob = min(
        max(0.12 + (comprometimento * 0.55) + (0.25 if historico else 0.0), 0.05),
        0.95,
    )
    score = int(round((1.0 - prob) * 1000))
    classificacao, parecer = _classificar_risco(prob)

    justificativa = (
        f"Comprometimento mensal estimado: {comprometimento * 100:.1f}%; "
        f"histórico anterior registrado: {'sim' if historico else 'não'}; "
        f"atributos adicionais mapeados: {len(atributos_combinados)}. "
        f"Origem: Estimativa Demonstrativa (apoio à análise com revisão humana)."
    )

    return {
        "probabilidade_risco": round(prob, 4),
        "score_estimado": score,
        "classificacao_risco": classificacao,
        "parecer_revisao_humana": parecer,
        "justificativa_tecnica": justificativa,
    }


@analise_bp.get("/modelo-status")
def modelo_status():
    modelo_carregado = False
    detalhe = "Usando estimativa demonstrativa (pipeline .joblib ainda não treinado ou não encontrado)."

    try:
        from app.services.model_service import ModelService

        servico = ModelService()
        if getattr(servico, "modelo_carregado", False) or hasattr(servico, "avaliar"):
            modelo_carregado = bool(getattr(servico, "modelo", None) is not None)
            if modelo_carregado:
                detalhe = "Pipeline de ML carregado para estimativa demonstrativa de apoio à análise."
    except Exception:
        pass

    return jsonify(
        {
            "modelo_joblib_ativo": modelo_carregado,
            "detalhe": detalhe,
            "aviso_governanca": AVISO_GOVERNANCA,
        }
    )


@analise_bp.post("/avaliar")
def avaliar_credito():
    dados = request.get_json(silent=True) or {}
    solicitante_id = dados.get("solicitante_id")

    if not solicitante_id:
        return jsonify({"erro": "Informe o solicitante_id para realizar a análise."}), 400

    try:
        solicitante_id_int = int(solicitante_id)
        valor_solicitado = float(dados.get("valor_solicitado", 0))
        prazo_meses = int(dados.get("prazo_meses", 12))
    except (TypeError, ValueError):
        return (
            jsonify(
                {
                    "erro": "ID do solicitante, valor solicitado ou prazo contêm valores inválidos."
                }
            ),
            400,
        )

    if solicitante_id_int <= 0 or valor_solicitado <= 0 or prazo_meses <= 0:
        return (
            jsonify(
                {
                    "erro": "ID do solicitante, valor solicitado e prazo devem ser maiores que zero."
                }
            ),
            400,
        )

    overrides = dados.get("atributos_german")
    if overrides is not None and not isinstance(overrides, dict):
        return jsonify({"erro": "atributos_german deve ser um objeto JSON."}), 400
    overrides = overrides or {}

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM solicitantes WHERE id = ?", (solicitante_id_int,)
        ).fetchone()
        if not row:
            return jsonify({"erro": "Solicitante não encontrado."}), 404

        solicitante = dict(row)
        atributos_base = parse_german_attrs(solicitante.get("atributos_german_json"))
        atributos_combinados = {**atributos_base, **overrides}

        resultado = _estimar_risco(
            solicitante, valor_solicitado, prazo_meses, atributos_combinados
        )

        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO analises_credito (
                solicitante_id,
                valor_solicitado,
                prazo_meses,
                probabilidade_risco,
                score_estimado,
                classificacao_risco,
                parecer_revisao_humana,
                justificativa_tecnica
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                solicitante_id_int,
                valor_solicitado,
                prazo_meses,
                resultado["probabilidade_risco"],
                resultado["score_estimado"],
                resultado["classificacao_risco"],
                resultado["parecer_revisao_humana"],
                resultado["justificativa_tecnica"],
            ),
        )
        analise_id = cursor.lastrowid
        conn.commit()

        salva = cursor.execute(
            """
            SELECT a.*, s.nome AS solicitante_nome, s.cpf AS solicitante_cpf
              FROM analises_credito a
              JOIN solicitantes s ON s.id = a.solicitante_id
             WHERE a.id = ?
            """,
            (analise_id,),
        ).fetchone()

        resposta = dict(salva)
        resposta["aviso_governanca"] = AVISO_GOVERNANCA
        return jsonify(resposta), 201
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


@analise_bp.get("/historico")
def historico_analises():
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT a.*, s.nome AS solicitante_nome, s.cpf AS solicitante_cpf
              FROM analises_credito a
              JOIN solicitantes s ON s.id = a.solicitante_id
             ORDER BY a.id DESC
            """
        ).fetchall()
        return jsonify([dict(r) for r in rows])
    finally:
        conn.close()