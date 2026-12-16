from app.core.database import db, Solicitante, AnaliseCredito
from app.services.model_service import ModelService, VALORES_PADRAO_GERMAN

AVISO_ACADEMICO_LGPD = (
    "Finalidade acadêmica e demonstrativa: estimativa para apoio à análise "
    "com revisão humana obrigatória. Não constitui decisão automática isolada "
    "nem substitui validação independente, cuidados de LGPD/privacidade e "
    "avaliação de vieses (base educacional German Credit Data)."
)


class CreditService:
    @staticmethod
    def montar_features_german(
        solicitante: Solicitante,
        valor_solicitado: float,
        prazo_meses: int,
        overrides_german: dict | None = None,
    ) -> dict:
        features = {**VALORES_PADRAO_GERMAN}
        features.update(solicitante.get_atributos_german())
        features["idade_anos"] = int(solicitante.idade)
        features["valor_credito"] = float(valor_solicitado)
        features["duracao_meses"] = int(prazo_meses)

        if solicitante.historico_inadimplencia == 1:
            features["historico_credito"] = "A34"

        if overrides_german:
            features.update(overrides_german)

        return features

    @staticmethod
    def avaliar_risco_apoio(
        solicitante: Solicitante,
        valor_solicitado: float,
        prazo_meses: int,
        overrides_german: dict | None = None,
    ) -> dict:
        if valor_solicitado <= 0 or prazo_meses <= 0:
            raise ValueError("Valor solicitado e prazo em meses devem ser positivos.")

        features_german = CreditService.montar_features_german(
            solicitante=solicitante,
            valor_solicitado=valor_solicitado,
            prazo_meses=prazo_meses,
            overrides_german=overrides_german,
        )

        prob_risco, origem = ModelService.estimar_probabilidade_risco(features_german)
        score_estimado = int(round((1.0 - prob_risco) * 1000))

        if prob_risco < 0.35:
            classificacao_risco = "Baixo Risco"
            parecer_revisao = (
                "Indicativo de baixo risco estimado; submeter à conferência cadastral "
                "e revisão humana antes de qualquer encaminhamento."
            )
            justificativa = (
                "Perfil com menor probabilidade estimada de risco segundo o modelo; "
                "requer validação humana do contexto da operação."
            )
        elif prob_risco < 0.65:
            classificacao_risco = "Risco Moderado"
            parecer_revisao = (
                "Indicativo de risco moderado; recomenda-se análise detalhada pelo "
                "analista e verificação documental complementar."
            )
            justificativa = (
                "Sinais intermediários entre atributos financeiros e histórico; "
                "revisão humana indicada para avaliar capacidade de pagamento."
            )
        else:
            classificacao_risco = "Alto Risco"
            parecer_revisao = (
                "Indicativo de alto risco estimado; exige revisão humana criteriosa, "
                "avaliação de condições da operação e atenção a possíveis vieses."
            )
            justificativa = (
                "Maior probabilidade estimada de risco segundo o modelo avaliado; "
                "registro estritamente demonstrativo e de apoio à análise."
            )

        analise = AnaliseCredito(
            solicitante_id=solicitante.id,
            valor_solicitado=valor_solicitado,
            prazo_meses=prazo_meses,
            probabilidade_risco=prob_risco,
            score_estimado=score_estimado,
            classificacao_risco=classificacao_risco,
            parecer_revisao_humana=parecer_revisao,
            justificativa_tecnica=justificativa,
        )

        db.session.add(analise)
        db.session.commit()

        resposta = analise.to_dict()
        resposta["origem_estimativa"] = origem
        resposta["revisao_humana_obrigatoria"] = True
        resposta["aviso_academico_lgpd"] = AVISO_ACADEMICO_LGPD
        return resposta