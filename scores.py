import json
import os

ARQUIVO_SCORE = "scores.json"


def _normalizar_nome(nome):
    """Remove espaços extras nas pontas e múltiplos espaços internos."""
    return " ".join(str(nome).split()).strip()


def _ler_arquivo_scores(caminho=ARQUIVO_SCORE):
    """Lê os registros existentes de scores.json com tratamento seguro."""
    if not os.path.exists(caminho):
        return []
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
        if isinstance(dados, list):
            return dados
    except (json.JSONDecodeError, OSError, ValueError):
        pass
    return []


def _consolidar_scores(dados):
    """Consolida entradas duplicadas mantendo apenas a maior pontuação por jogador."""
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

    return sorted(melhores.values(), key=lambda x: x["score"], reverse=True)[:10]


def salvar_score(nome, pontos):
    """Salva ou atualiza a melhor pontuação do jogador sem duplicar seu nome no ranking."""
    nome_limpo = _normalizar_nome(nome)
    if not nome_limpo:
        return

    try:
        pontos_int = int(pontos)
    except (TypeError, ValueError):
        pontos_int = 0

    dados = _ler_arquivo_scores(ARQUIVO_SCORE)
    dados.append({"nome": nome_limpo, "score": pontos_int})
    dados_consolidados = _consolidar_scores(dados)

    with open(ARQUIVO_SCORE, "w", encoding="utf-8") as f:
        json.dump(dados_consolidados, f, indent=4, ensure_ascii=False)


def carregar_scores():
    """Carrega o ranking consolidado (sem duplicatas), ordenado da maior para a menor pontuação."""
    dados = _ler_arquivo_scores(ARQUIVO_SCORE)
    return _consolidar_scores(dados)