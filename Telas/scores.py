import json
import os

_PASTA_SCORES = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_SCORE = os.path.join(_PASTA_SCORES, "scores.json")
NIVEIS_VALIDOS = ("1", "2", "3")


def _normalizar_nome(nome):
    """Remove espaços extras nas pontas e múltiplos espaços internos."""
    return " ".join(str(nome).split()).strip()


def _normalizar_nivel(nivel):
    """Valida e converte o identificador do nível para '1', '2' ou '3'."""
    chave = str(nivel).strip()
    if chave not in NIVEIS_VALIDOS:
        raise ValueError(f"Nível inválido para ranking: {nivel!r}. Use 1, 2 ou 3.")
    return chave


def _consolidar_scores(dados, limite=10):
    """Consolida entradas duplicadas mantendo apenas a maior pontuação por jogador."""
    if not isinstance(dados, list):
        return []

    melhores = {}
    for item in dados:
        if not isinstance(item, dict):
            continue
        nome_limpo = _normalizar_nome(item.get("nome", ""))
        if not nome_limpo:
            continue
        try:
            pontos = int(item.get("score", 0))
        except (TypeError, ValueError):
            pontos = 0

        chave = nome_limpo.casefold()
        if chave not in melhores or pontos > melhores[chave]["score"]:
            melhores[chave] = {"nome": nome_limpo, "score": pontos}

    ordenados = sorted(melhores.values(), key=lambda x: x["score"], reverse=True)
    return ordenados[:limite] if limite is not None else ordenados


def _estrutura_vazia():
    return {"1": [], "2": [], "3": [], "legado": []}


def _ler_estrutura_scores(caminho=None):
    """Lê os rankings por nível, preservando registros antigos no bloco 'legado'."""
    if caminho is None:
        caminho = ARQUIVO_SCORE
    if not os.path.exists(caminho):
        return _estrutura_vazia()
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
    except (json.JSONDecodeError, OSError, ValueError):
        return _estrutura_vazia()

    # Formato antigo (lista simples sem identificação de nível): preserva integralmente em 'legado'
    if isinstance(dados, list):
        estrutura = _estrutura_vazia()
        estrutura["legado"] = _consolidar_scores(dados, limite=None)
        return estrutura

    if isinstance(dados, dict):
        return {
            "1": _consolidar_scores(dados.get("1", [])),
            "2": _consolidar_scores(dados.get("2", [])),
            "3": _consolidar_scores(dados.get("3", [])),
            "legado": _consolidar_scores(dados.get("legado", []), limite=None),
        }

    return _estrutura_vazia()


def salvar_score(nome, pontos, nivel=1):
    """Salva ou atualiza a melhor pontuação do jogador exclusivamente no nível informado."""
    nome_limpo = _normalizar_nome(nome)
    if not nome_limpo:
        return

    chave_nivel = _normalizar_nivel(nivel)

    try:
        pontos_int = int(pontos)
    except (TypeError, ValueError):
        pontos_int = 0

    estrutura = _ler_estrutura_scores(ARQUIVO_SCORE)
    estrutura[chave_nivel].append({"nome": nome_limpo, "score": pontos_int})
    estrutura[chave_nivel] = _consolidar_scores(estrutura[chave_nivel])

    with open(ARQUIVO_SCORE, "w", encoding="utf-8") as f:
        json.dump(estrutura, f, indent=4, ensure_ascii=False)


def carregar_scores(nivel=None):
    """Carrega o ranking consolidado de um nível específico (1, 2 ou 3) ou geral se nivel=None."""
    estrutura = _ler_estrutura_scores(ARQUIVO_SCORE)
    if nivel is not None:
        chave_nivel = _normalizar_nivel(nivel)
        return list(estrutura[chave_nivel])

    todos = estrutura["1"] + estrutura["2"] + estrutura["3"] + estrutura["legado"]
    return _consolidar_scores(todos)