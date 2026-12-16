from pathlib import Path
import joblib
import numpy as np
import pandas as pd

BACKEND_DIR = Path(__file__).resolve().parents[2]

# Aceita tanto 'ml' quanto 'aprendizado_maquina' caso a pasta tenha sido renomeada
CAMINHOS_MODELO = [
    BACKEND_DIR / "ml" / "modelo_credito.joblib",
    BACKEND_DIR / "aprendizado_maquina" / "modelo_credito.joblib",
]

# Mapeamento bidirecional entre nomes descritivos e nomes do German Credit / CSV
ALIAS_COLUNAS = {
    "status_conta_corrente": "status_conta",
    "status_conta": "status_conta_corrente",
    "finalidade_credito": "proposito",
    "proposito": "finalidade_credito",
    "poupanca_reservas": "poupanca_investimentos",
    "poupanca_investimentos": "poupanca_reservas",
    "taxa_parcelamento_renda": "taxa_parcelamento",
    "taxa_parcelamento": "taxa_parcelamento_renda",
    "residencia_atual_anos": "tempo_residencia_atual",
    "tempo_residencia_atual": "residencia_atual_anos",
    "patrimonio_bens": "patrimonio",
    "patrimonio": "patrimonio_bens",
    "outros_parcelamentos": "outros_planos_parcelamento",
    "outros_planos_parcelamento": "outros_parcelamentos",
    "tipo_moradia": "moradia",
    "moradia": "tipo_moradia",
    "tipo_emprego_profissao": "profissao",
    "profissao": "tipo_emprego_profissao",
    "numero_dependentes": "qtd_dependentes",
    "qtd_dependentes": "numero_dependentes",
    "telefone_registrado": "telefone",
    "telefone": "telefone_registrado",
}

# 20 atributos do German Credit Data (UCI Machine Learning Repository)
ATRIBUTOS_GERMAN_20 = [
    "status_conta_corrente",      # A1
    "duracao_meses",              # A2
    "historico_credito",          # A3
    "finalidade_credito",         # A4
    "valor_credito",              # A5
    "poupanca_reservas",          # A6
    "tempo_emprego_atual",        # A7
    "taxa_parcelamento_renda",    # A8
    "estado_civil_sexo",          # A9
    "outros_devedores_fiadores",  # A10
    "residencia_atual_anos",      # A11
    "patrimonio_bens",            # A12
    "idade_anos",                 # A13
    "outros_parcelamentos",       # A14
    "tipo_moradia",               # A15
    "qtd_creditos_existentes",    # A16
    "tipo_emprego_profissao",     # A17
    "numero_dependentes",         # A18
    "telefone_registrado",        # A19
    "trabalhador_estrangeiro",    # A20
]

VALORES_PADRAO_GERMAN = {
    "status_conta": "A14",
    "status_conta_corrente": "A14",
    "duracao_meses": 12,
    "historico_credito": "A32",
    "proposito": "A43",
    "finalidade_credito": "A43",
    "valor_credito": 5000.0,
    "poupanca_investimentos": "A61",
    "poupanca_reservas": "A61",
    "tempo_emprego_atual": "A73",
    "taxa_parcelamento": 2,
    "taxa_parcelamento_renda": 2,
    "estado_civil_sexo": "A93",
    "outros_devedores_fiadores": "A101",
    "tempo_residencia_atual": 2,
    "residencia_atual_anos": 2,
    "patrimonio": "A121",
    "patrimonio_bens": "A121",
    "idade_anos": 30,
    "outros_planos_parcelamento": "A143",
    "outros_parcelamentos": "A143",
    "moradia": "A152",
    "tipo_moradia": "A152",
    "qtd_creditos_existentes": 1,
    "profissao": "A173",
    "tipo_emprego_profissao": "A173",
    "qtd_dependentes": 1,
    "numero_dependentes": 1,
    "telefone": "A191",
    "telefone_registrado": "A191",
    "trabalhador_estrangeiro": "A201",
}


class ModelService:
    _modelo = None
    _modelo_nome: str | None = None
    _colunas_entrada: list[str] = []
    _caminho_ativo: Path | None = None

    @classmethod
    def localizar_arquivo_modelo(cls) -> Path | None:
        for caminho in CAMINHOS_MODELO:
            if caminho.exists():
                return caminho
        return None

    @classmethod
    def carregar_modelo(cls, forcar_recarga: bool = False):
        if forcar_recarga:
            cls._modelo = None
            cls._modelo_nome = None
            cls._colunas_entrada = []
            cls._caminho_ativo = None

        arquivo = cls.localizar_arquivo_modelo()
        if cls._modelo is None and arquivo is not None:
            artefato = joblib.load(arquivo)
            if isinstance(artefato, dict) and "pipeline" in artefato:
                cls._modelo = artefato["pipeline"]
                cls._modelo_nome = artefato.get("modelo_nome")
                cls._colunas_entrada = list(artefato.get("colunas_entrada") or [])
            else:
                cls._modelo = artefato
                cls._modelo_nome = type(artefato).__name__
                cls._colunas_entrada = []
            cls._caminho_ativo = arquivo
        return cls._modelo

    @classmethod
    def status_modelo(cls) -> dict:
        modelo = cls.carregar_modelo()
        colunas = cls._colunas_entrada or ATRIBUTOS_GERMAN_20
        return {
            "carregado": modelo is not None,
            "caminho_arquivo": str(cls._caminho_ativo) if cls._caminho_ativo else None,
            "modelo_nome": cls._modelo_nome,
            "estimador": type(modelo).__name__ if modelo is not None else None,
            "qtd_atributos_esperados": len(colunas),
        }

    @classmethod
    def estimar_probabilidade_risco(cls, features_german: dict | None) -> tuple[float, str]:
        """
        Recebe atributos do German Credit / simulação e retorna:
        (probabilidade_risco_estimada, origem_estimativa).
        Finalidade acadêmica e demonstrativa de apoio à revisão humana,
        com atenção a vieses algorítmicos e observância à LGPD.
        """
        linha = {**VALORES_PADRAO_GERMAN}
        for chave, valor in (features_german or {}).items():
            if valor is not None:
                linha[chave] = valor
                if chave in ALIAS_COLUNAS:
                    linha[ALIAS_COLUNAS[chave]] = valor

        modelo = cls.carregar_modelo()
        if modelo is not None and hasattr(modelo, "predict_proba"):
            colunas = cls._colunas_entrada or ATRIBUTOS_GERMAN_20
            df_entrada = pd.DataFrame([{col: linha.get(col) for col in colunas}])
            prob = float(modelo.predict_proba(df_entrada)[0][1])
            return round(float(np.clip(prob, 0.01, 0.99)), 4), "modelo_joblib_german"

        # Estimativa demonstrativa quando o arquivo .joblib não está disponível
        risco = 0.25
        status_conta = str(linha.get("status_conta") or linha.get("status_conta_corrente") or "")
        duracao = int(linha.get("duracao_meses") or 0)
        valor = float(linha.get("valor_credito") or 0.0)

        if status_conta in ("A11", "A12"):
            risco += 0.22
        if str(linha.get("historico_credito")) == "A34":
            risco += 0.20
        if valor > 10000:
            risco += 0.12
        if duracao > 24:
            risco += 0.10

        return round(float(np.clip(risco, 0.05, 0.95)), 4), "estimativa_demonstrativa"