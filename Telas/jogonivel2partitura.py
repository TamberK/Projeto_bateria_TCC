import pygame
import sys
import math
import random
import os
import atexit
from menu import menu
from desempenho import tela_desempenho
from scores import salvar_score, carregar_scores

try:
    import serial
    SERIAL_DISPONIVEL = True
    SERIAL_ERROS = (serial.SerialException, OSError, ValueError)
except ImportError:
    serial = None
    SERIAL_DISPONIVEL = False
    SERIAL_ERROS = (OSError, ValueError)

# Inicializa o mixer com baixa latência ANTES de pygame.init()
pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

# MENU E MODO DE ENTRADA: obtidos via argumento (main.py) ou solicitados se executado diretamente
if len(sys.argv) > 2:
    nome_jogador = sys.argv[1]
    modo_entrada = sys.argv[2]
elif len(sys.argv) > 1:
    nome_jogador = sys.argv[1]
    modo_entrada = None
else:
    nome_jogador = menu()
    modo_entrada = None

# Configuração serial (inicializada apenas se o modo for Arduino)
serial_port = None
arduino_conectado = False
erro_serial = False
mensagem_serial = ""

def fechar_serial():
    """Fecha com segurança a conexão serial do Módulo 2."""
    global serial_port, arduino_conectado
    if serial_port is not None:
        try:
            if serial_port.is_open:
                serial_port.close()
        except Exception:
            pass
        finally:
            serial_port = None
            arduino_conectado = False

atexit.register(fechar_serial)

def encerrar_modulo():
    """Libera conexão serial e encerra o Pygame com segurança."""
    fechar_serial()
    pygame.quit()
    sys.exit()

def abrir_serial():
    """Abre a porta serial COM3 com timeout=0.01 e tratamento de falhas."""
    global serial_port, arduino_conectado, erro_serial, mensagem_serial
    fechar_serial()
    if not SERIAL_DISPONIVEL:
        erro_serial = True
        mensagem_serial = "Biblioteca pyserial não instalada"
        return
    try:
        serial_port = serial.Serial('COM3', 9600, timeout=0.01)
        arduino_conectado = True
        erro_serial = False
        mensagem_serial = ""
    except SERIAL_ERROS as exc:
        serial_port = None
        arduino_conectado = False
        erro_serial = True
        mensagem_serial = "Falha na conexão com o Arduino (COM3)"
        print(f"Erro ao abrir serial COM3: {exc}")

if modo_entrada == "arduino":
    abrir_serial()

LARGURA, ALTURA = 1100, 650
tela = pygame.display.set_mode((LARGURA,ALTURA))
pygame.display.set_caption("MR Pauxis Music Groove")

clock = pygame.time.Clock()

# FONTES
fonte = pygame.font.SysFont("arial", 26, bold=True)
fonte_titulo = pygame.font.SysFont("arial", 70, bold=True)
fonte_menu_titulo = pygame.font.SysFont("arial", 42, bold=True)
fonte_menu_opcao = pygame.font.SysFont("arial", 22, bold=True)
fonte_menu_sub = pygame.font.SysFont("arial", 18, bold=True)
fonte_pad = pygame.font.SysFont("arial", 14, bold=True)

# DESEMPENHO
desempenho = []

acertos_perfeitos = 0
cedo = 0
tarde = 0
erros_tempo = 0

# DADOS TEMPORAIS DOS INSTRUMENTOS
dados_tempo = {
    "A": [],
    "D": [],
    "G": [],
    "K": []
}

# FREQUENCIA DE ACERTOS E ERROS POR INSTRUMENTO
dados_frequencia = {
    inst: {"acerto": 0, "fora_tempo": 0, "passou_direto": 0}
    for inst in ["D", "G", "A", "K"]
}

def avaliar_tempo(diferenca):
    if abs(diferenca) <= 15:
        return "PERFEITO"
    elif diferenca < -15:
        return "CEDO"
    else:
        return "TARDE"

# NOMES VISUAIS DOS INSTRUMENTOS (atualizados)
NOMES_INST = {
    "A": "CAIXA",
    "D": "CHIMBAL",
    "G": "TOM 1",
    "K": "SURDO"
}

# ── CARREGAMENTO DE SONS ──────────────────────────────────────────────────────
_SONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sons")
_MAPA_SONS = {
    "A": "caixa.wav",
    "D": "chimbal.wav",
    "G": "tom1.wav",
    "K": "surdo.wav",
}
sons = {}
for _codigo, _arq in _MAPA_SONS.items():
    _caminho = os.path.join(_SONS_DIR, _arq)
    if os.path.exists(_caminho):
        sons[_codigo] = pygame.mixer.Sound(_caminho)
        sons[_codigo].set_volume(0.85)

def tocar_som(codigo):
    """Reproduz o som do instrumento indicado (sem bloquear)."""
    if codigo in sons:
        sons[codigo].play()

# HELPER: texto com sombra e borda dupla (padrão visual do sistema)
def _texto_est(txt, f, cor, borda, sombra, x, y):
    tela.blit(f.render(txt, True, sombra), (x + 4, y + 4))
    tela.blit(f.render(txt, True, borda), (x + 2, y + 2))
    tela.blit(f.render(txt, True, cor), (x, y))

# ESCOLHER MODO — tela padronizada com o visual do sistema
def escolher_modo():
    tempo = 0
    AMARELO = (255, 220, 0)
    AZUL    = (0, 170, 255)
    VERDE   = (0, 255, 120)
    CINZA   = (20, 20, 35)
    BRANCO_L = (255, 255, 255)
    PRETO_L  = (0, 0, 0)

    while True:
        clock.tick(60)
        tempo += 0.05

        # fundo gradiente
        for y in range(ALTURA):
            cor = (5, 5 + y // 20, 15 + y // 18)
            pygame.draw.line(tela, cor, (0, y), (LARGURA, y))

        # barra superior
        barra = pygame.Surface((LARGURA, 90), pygame.SRCALPHA)
        barra.fill((15, 15, 25, 220))
        tela.blit(barra, (0, 0))
        pygame.draw.line(tela, (60, 60, 90), (0, 90), (LARGURA, 90), 2)

        # título animado
        deslocamento_y = int(math.sin(tempo) * 6)
        titulo_txt = "ESCOLHA O MODO DE CONTROLE"
        largura_t = fonte_menu_titulo.size(titulo_txt)[0]
        _texto_est(titulo_txt, fonte_menu_titulo, AMARELO, PRETO_L, BRANCO_L,
                   (LARGURA - largura_t) // 2, 18 + deslocamento_y)

        # subtítulo com nome do jogador
        sub_txt = f"Bem-vindo(a), {nome_jogador}!"
        largura_s = fonte_menu_sub.size(sub_txt)[0]
        _texto_est(sub_txt, fonte_menu_sub, AZUL, PRETO_L, PRETO_L,
                   (LARGURA - largura_s) // 2, 105)

        x_box = (LARGURA - 520) // 2

        # ─── Botão 1 — TECLADO ───
        rect_tec = pygame.Rect(x_box, 170, 520, 110)
        pygame.draw.rect(tela, (15, 30, 20), rect_tec, border_radius=16)
        pygame.draw.rect(tela, VERDE, rect_tec, 2, border_radius=16)

        _texto_est("1 - TECLADO", fonte_menu_titulo, VERDE, PRETO_L, PRETO_L,
                   x_box + 30, 190)

        detalhes_tec = "Teclas:  S = Chimbal  |  F = Tom 1  |  H = Caixa  |  K = Surdo"
        _texto_est(detalhes_tec, fonte_menu_sub, BRANCO_L, PRETO_L, PRETO_L,
                   x_box + 20, 240)

        # ─── Botão 2 — BATERIA / ARDUINO ───
        cor_arduino = AZUL if arduino_conectado else (100, 100, 120)
        rect_ard = pygame.Rect(x_box, 310, 520, 110)
        pygame.draw.rect(tela, (10, 20, 35) if arduino_conectado else (20, 20, 30), rect_ard, border_radius=16)
        pygame.draw.rect(tela, cor_arduino, rect_ard, 2, border_radius=16)

        _texto_est("2 - BATERIA (ARDUINO)", fonte_menu_titulo, cor_arduino, PRETO_L, PRETO_L,
                   x_box + 30, 328)

        if arduino_conectado:
            status_txt = "Arduino conectado  ✓"
            _texto_est(status_txt, fonte_menu_sub, VERDE, PRETO_L, PRETO_L, x_box + 20, 378)
        else:
            # aviso de aviso com fundo destacado
            pygame.draw.rect(tela, (40, 10, 10), (x_box + 15, 372, 490, 30), border_radius=8)
            aviso_txt = "Arduino não conectado — opção indisponível"
            _texto_est(aviso_txt, fonte_menu_sub, (255, 80, 80), PRETO_L, PRETO_L, x_box + 20, 378)

        # ─── Botão ESC — Sair ───
        rect_esc = pygame.Rect(x_box, 450, 520, 55)
        pygame.draw.rect(tela, (25, 15, 15), rect_esc, border_radius=12)
        pygame.draw.rect(tela, (180, 60, 60), rect_esc, 2, border_radius=12)
        txt_esc = "ESC - Sair"
        larg_esc = fonte_menu_opcao.size(txt_esc)[0]
        _texto_est(txt_esc, fonte_menu_opcao, (255, 80, 80), PRETO_L, PRETO_L,
                   (LARGURA - larg_esc) // 2, 465)

        pygame.display.flip()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_modulo()

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_1:
                    return "teclado"
                if evento.key == pygame.K_2:
                    if arduino_conectado:
                        return "arduino"
                if evento.key == pygame.K_ESCAPE:
                    encerrar_modulo()

if modo_entrada is None:
    if SERIAL_DISPONIVEL:
        s_test = None
        try:
            s_test = serial.Serial('COM3', 9600, timeout=0.01)
            arduino_conectado = True
        except SERIAL_ERROS:
            arduino_conectado = False
        finally:
            if s_test is not None:
                try:
                    s_test.close()
                except Exception:
                    pass
    else:
        arduino_conectado = False

    modo_entrada = escolher_modo()

    if modo_entrada == "arduino":
        abrir_serial()

# CORES
CORES = {
    "A": (0,170,255),
    "D": (255,220,0),
    "G": (170,0,255),
    "K": (255,120,0)
}

BRANCO = (255,255,255)
PRETO = (0,0,0)
VERMELHO = (255,70,70)

feedback_texto = ""
feedback_timer = 0
erros_consecutivos = 0
score_salvo = False

# FUNDO
def fundo():
    for y in range(ALTURA):
        cor = (5, 5 + y//20, 15 + y//18)
        pygame.draw.line(tela, cor, (0,y), (LARGURA,y))

# PARTITURA
BASE = 200
ESPACO = 34
linhas = [BASE+i*ESPACO for i in range(5)]

Y_POS = {
    "D": linhas[0],                       # Chimbal: primeira linha superior
    "G": (linhas[0] + linhas[1]) // 2,    # Tom 1: primeiro espaço
    "A": (linhas[1] + linhas[2]) // 2,    # Caixa: segundo espaço
    "K": (linhas[2] + linhas[3]) // 2     # Surdo: terceiro espaço
}

LINHA_EXEC = 400

# PADS
pads = {
    "D": {"x":420, "y":580, "anim":0},
    "G": {"x":570, "y":580, "anim":0},
    "A": {"x":720, "y":580, "anim":0},
    "K": {"x":870, "y":580, "anim":0}
}

# VARIÁVEIS
notas = []
score = 0
combo = 0
erros = 0
max_erros = 10

# CONFIGURAÇÕES DE DIFICULDADE
CONFIG_DIFICULDADE = {
    1: {"nome": "Fácil",   "vel_base": 4,   "vel_max": None, "vel_inc": 0.3, "spawn": 60, "spawn_min": 30},
    2: {"nome": "Médio",   "vel_base": 4.8, "vel_max": 7.5,  "vel_inc": 0.3, "spawn": 52, "spawn_min": 28},
    3: {"nome": "Difícil", "vel_base": 5.2, "vel_max": 7.8,  "vel_inc": 0.25, "spawn": 44, "spawn_min": 26},
}

# JANELA DE TOLERÂNCIA PARA TOQUES SIMULTÂNEOS (ms) — AJUSTÁVEL PARA TECLADO E ARDUINO
JANELA_SIMULTANEA_MS = 50

# PADRÕES RÍTMICOS DO MÓDULO 2
# D = Chimbal | A = Caixa | G = Tom 1 | K = Surdo
PADROES_MEDIO = [
    ["D", "D", "A", "D", "D", "D", "A", "D"],
    ["D", "A", "D", "K", "D", "A", "D", "K"],
    ["D", "D", "A", "D", "D", "G", "K", "D"],
    ["D", "A", "D", "A", "D", "G", "K", "A"],
    ["D", "D", "A", "K", "D", "D", "A", "G"],
    ["D", "A", "G", "K", "D", "A", "D", "K"],
]

# NÍVEL DIFÍCIL: tuplas por posição (1 instrumento simples ou 2 simultâneos; D e K nunca simultâneos)
PADROES_DIFICIL_PRINCIPAL = [
    # Base principal: Chimbal + Caixa e Chimbal + Tom 1, com acento isolado no Surdo
    [("D", "A"), ("D",), ("D", "G"), ("D",), ("D", "A"), ("D",), ("K",), ("D",)],
    # Variação com Caixa+Surdo mantendo Chimbal predominante nos demais tempos
    [("D", "A"), ("D",), ("D", "A"), ("D", "G"), ("D", "A"), ("D",), ("A", "K"), ("D",)],
    # Variação alternada entre D+A, D+G e Surdo isolado (sem D+K)
    [("D", "A"), ("D", "G"), ("D",), ("D", "A"), ("K",), ("D",), ("D", "A"), ("D",)],
    # Contratempo mantendo Chimbal contínuo com D+A, D+G e fechamento A+K
    [("D",), ("D", "A"), ("D",), ("D", "G"), ("D",), ("D", "A"), ("A", "K"), ("D",)],
]

# Viradas de bateria sem Chimbal
PADROES_DIFICIL_VIRADAS = [
    # Virada 1: Caixa (3x), Tom 1 (3x), Surdo (1x)
    [("A",), ("A",), ("A",), ("G",), ("G",), ("G",), ("K",)],
    # Virada 2 (variação complementar sem Chimbal)
    [("A",), ("A",), ("G",), ("G",), ("K",), ("K",), ("A",), ("K",)],
]

# Sequência de Caixa + Surdo simultâneos (3 ou 4 repetições consecutivas)
PADROES_DIFICIL_CAIXA_SURDO = [
    [("A", "K"), ("A", "K"), ("A", "K")],
    [("A", "K"), ("A", "K"), ("A", "K"), ("A", "K")],
]

dificuldade = 1
padrao_atual = []
padrao_index = 0
ultimo_padrao_idx = -1
dificil_fase = 0
ultimo_virada_idx = -1

historico_toques = []
grupos_notas = {}
proximo_grupo_id = 1

velocidade = CONFIG_DIFICULDADE[dificuldade]["vel_base"]
spawn = CONFIG_DIFICULDADE[dificuldade]["spawn"]
contador = 0

game_over_flag = False

def reiniciar_partida():
    """Reinicia os dados da partida atual conforme a dificuldade selecionada, preservando os scores."""
    global score, combo, erros, contador, velocidade, spawn
    global game_over_flag, score_salvo, erros_consecutivos
    global feedback_texto, feedback_timer
    global acertos_perfeitos, cedo, tarde, erros_tempo
    global dados_tempo, dados_frequencia, padrao_atual, padrao_index, ultimo_padrao_idx
    global dificil_fase, ultimo_virada_idx, historico_toques, grupos_notas, proximo_grupo_id

    cfg = CONFIG_DIFICULDADE[dificuldade]

    notas.clear()
    score = 0
    combo = 0
    erros = 0
    contador = 0

    velocidade = cfg["vel_base"]
    spawn = cfg["spawn"]

    game_over_flag = False
    score_salvo = False
    erros_consecutivos = 0
    feedback_texto = ""
    feedback_timer = 0

    desempenho.clear()
    acertos_perfeitos = 0
    cedo = 0
    tarde = 0
    erros_tempo = 0

    dados_tempo = {
        "A": [],
        "D": [],
        "G": [],
        "K": []
    }
    dados_frequencia = {
        inst: {"acerto": 0, "fora_tempo": 0, "passou_direto": 0}
        for inst in ["D", "G", "A", "K"]
    }

    padrao_atual = []
    padrao_index = 0
    ultimo_padrao_idx = -1
    dificil_fase = 0
    ultimo_virada_idx = -1
    historico_toques.clear()
    grupos_notas.clear()
    proximo_grupo_id = 1

NIVEIS_RANKING = (1, 2, 3)
COMBO_RANKING_RECT = pygame.Rect(780, 222, 270, 36)
COMBO_RANKING_INICIAL_RECT = pygame.Rect(690, 212, 280, 36)


def _rect_opcao_ranking(idx, combo_rect=COMBO_RANKING_RECT):
    """Retorna o retângulo de uma opção aberta na caixa de seleção de ranking."""
    return pygame.Rect(
        combo_rect.x,
        combo_rect.bottom + idx * 34,
        combo_rect.width,
        34,
    )


def _processar_clique_combo_ranking(pos, ranking_nivel, dropdown_aberto, combo_rect=COMBO_RANKING_RECT):
    """Trata cliques na caixa de seleção de ranking sem alterar a dificuldade da partida."""
    if dropdown_aberto:
        for idx, niv in enumerate(NIVEIS_RANKING):
            if _rect_opcao_ranking(idx, combo_rect).collidepoint(pos):
                return niv, False, (niv != ranking_nivel)
        return ranking_nivel, False, False

    if combo_rect.collidepoint(pos):
        return ranking_nivel, True, False
    return ranking_nivel, False, False


def _desenhar_combo_ranking(ranking_nivel, dropdown_aberto, pos_mouse, combo_rect=COMBO_RANKING_RECT):
    """Desenha a caixa de seleção de nível do ranking."""
    hover_header = combo_rect.collidepoint(pos_mouse)
    cor_borda = (0, 210, 255) if (dropdown_aberto or hover_header) else (0, 140, 220)
    pygame.draw.rect(tela, (22, 26, 48), combo_rect, border_radius=8)
    pygame.draw.rect(tela, cor_borda, combo_rect, 2, border_radius=8)

    label = f"Ranking do Nível {ranking_nivel}"
    txt_surf = fonte_menu_sub.render(label, True, BRANCO)
    tela.blit(
        txt_surf,
        (combo_rect.x + 12, combo_rect.y + (combo_rect.height - txt_surf.get_height()) // 2),
    )

    cx = combo_rect.right - 20
    cy = combo_rect.centery
    if dropdown_aberto:
        pontos_seta = [(cx - 6, cy + 3), (cx + 6, cy + 3), (cx, cy - 4)]
    else:
        pontos_seta = [(cx - 6, cy - 3), (cx + 6, cy - 3), (cx, cy + 4)]
    pygame.draw.polygon(tela, (0, 210, 255), pontos_seta)

    if dropdown_aberto:
        for idx, niv in enumerate(NIVEIS_RANKING):
            item_rect = _rect_opcao_ranking(idx, combo_rect)
            hover = item_rect.collidepoint(pos_mouse)
            selecionado = (niv == ranking_nivel)
            if hover:
                cor_fundo = (40, 62, 105)
            elif selecionado:
                cor_fundo = (25, 42, 72)
            else:
                cor_fundo = (16, 20, 38)

            pygame.draw.rect(tela, cor_fundo, item_rect, border_radius=6)
            pygame.draw.rect(tela, (0, 170, 255), item_rect, 1, border_radius=6)

            cor_txt = (0, 255, 120) if selecionado else BRANCO
            item_surf = fonte_menu_sub.render(f"Ranking do Nível {niv}", True, cor_txt)
            tela.blit(
                item_surf,
                (item_rect.x + 12, item_rect.y + (item_rect.height - item_surf.get_height()) // 2),
            )


def _desenhar_painel_ranking(
    x_base,
    y_base,
    ranking_nivel,
    scores_lista,
    dropdown_aberto,
    pos_mouse,
    anim_tempo=None,
    combo_rect=COMBO_RANKING_RECT,
):
    """Renderiza título dinâmico, lista dos 5 primeiros colocados e caixa de seleção de nível."""
    _texto_est(
        f"RANKING – NÍVEL {ranking_nivel}",
        fonte,
        (0, 170, 255),
        BRANCO,
        PRETO,
        x_base,
        y_base,
    )

    if not scores_lista:
        aviso_vazio = fonte_menu_sub.render("Sem pontuações neste nível", True, (180, 190, 215))
        tela.blit(aviso_vazio, (x_base, y_base + 96))

    for i, s in enumerate(scores_lista[:5]):
        if anim_tempo is None:
            x = x_base
        else:
            delay = i * 12
            progresso = max(0, min(1, (anim_tempo - delay) / 20))
            x_inicial = LARGURA + 100
            x = x_inicial + (x_base - x_inicial) * progresso

        y = y_base + 94 + i * 30

        if i == 0:
            cor = (255, 215, 0)
            texto = f"👑 1. {s['nome']} - {s['score']}"
        elif i == 1:
            cor = (192, 192, 192)
            texto = f"2. {s['nome']} - {s['score']}"
        elif i == 2:
            cor = (205, 127, 50)
            texto = f"3. {s['nome']} - {s['score']}"
        else:
            cor = BRANCO
            texto = f"{i+1}. {s['nome']} - {s['score']}"

        _texto_est(texto, fonte_menu_opcao, cor, PRETO, PRETO, int(x), y)

    _desenhar_combo_ranking(ranking_nivel, dropdown_aberto, pos_mouse, combo_rect=combo_rect)


def tela_dificuldade(pode_voltar_final=False):
    """Tela de seleção de dificuldade do Módulo 2 (1100x650), com consulta aos rankings por nível."""
    global dificuldade
    tempo = 0
    ranking_nivel = 1
    dropdown_aberto = False
    scores_ranking = carregar_scores(ranking_nivel)

    AZUL_DIF       = (0, 170, 255)
    AZUL_CLARO_DIF = (80, 180, 255)
    VERDE_DIF      = (0, 255, 120)
    AMARELO_DIF    = (255, 220, 0)
    VERMELHO_DIF   = (255, 70, 70)

    opcoes = [
        (1, "1 - Fácil (Notas Aleatórias / Lento)",   VERDE_DIF,    (20, 35, 25), 170),
        (2, "2 - Médio (Padrões Básicos / Moderado)", AMARELO_DIF,  (35, 35, 20), 255),
        (3, "3 - Difícil (Padrões Complexos)",        VERMELHO_DIF, (40, 20, 20), 340),
    ]

    while True:
        clock.tick(60)
        tempo += 0.05
        pos_mouse = pygame.mouse.get_pos()
        fundo()

        # BARRA SUPERIOR
        barra = pygame.Surface((LARGURA, 90), pygame.SRCALPHA)
        barra.fill((15, 15, 25, 220))
        tela.blit(barra, (0, 0))
        pygame.draw.line(tela, (60, 60, 90), (0, 90), (LARGURA, 90), 2)

        # TÍTULO ANIMADO
        deslocamento_y = int(math.sin(tempo) * 6)
        titulo_txt = "SELEÇÃO DE DIFICULDADE"
        largura_t = fonte_menu_titulo.size(titulo_txt)[0]
        _texto_est(
            titulo_txt, fonte_menu_titulo, AZUL_DIF, PRETO, BRANCO,
            (LARGURA - largura_t) // 2, 18 + deslocamento_y
        )

        # IDENTIFICAÇÃO DO JOGADOR E MODO DE ENTRADA
        modo_label = "BATERIA (ARDUINO)" if modo_entrada == "arduino" else "TECLADO"
        sub_txt = f"Jogador: {nome_jogador}  |  Modo: {modo_label}"
        largura_s = fonte_menu_sub.size(sub_txt)[0]
        _texto_est(
            sub_txt, fonte_menu_sub, AZUL_CLARO_DIF, PRETO, PRETO,
            (LARGURA - largura_s) // 2, 110
        )

        # CARTÕES DAS 3 DIFICULDADES (À ESQUERDA)
        x_box = 70
        largura_box = 540
        centro_esq = x_box + largura_box // 2
        for nivel, rotulo, cor_texto, cor_fundo_sel, y_box in opcoes:
            selecionado = (dificuldade == nivel)
            cor_borda = cor_texto if selecionado else (60, 60, 90)
            cor_fundo = cor_fundo_sel if selecionado else (20, 20, 35)
            cor_lbl = cor_texto if selecionado else BRANCO

            pygame.draw.rect(tela, cor_fundo, (x_box, y_box, largura_box, 65), border_radius=14)
            pygame.draw.rect(tela, cor_borda, (x_box, y_box, largura_box, 65), 2, border_radius=14)
            _texto_est(rotulo, fonte_menu_opcao, cor_lbl, PRETO, PRETO, x_box + 30, y_box + 19)

        # INSTRUÇÕES E VOLTAR (ALINHADAS AO BLOCO ESQUERDO)
        txt_info = "Pressione 1, 2 ou 3 para selecionar a dificuldade"
        largura_i = fonte_menu_sub.size(txt_info)[0]
        _texto_est(txt_info, fonte_menu_sub, AZUL_CLARO_DIF, PRETO, PRETO, centro_esq - largura_i // 2, 435)

        txt_esc = "ESC - Voltar à Tela Final" if pode_voltar_final else "ESC - Voltar ao Menu"
        largura_esc = fonte_menu_sub.size(txt_esc)[0]
        _texto_est(txt_esc, fonte_menu_sub, BRANCO, PRETO, PRETO, centro_esq - largura_esc // 2, 472)

        if modo_entrada == "arduino" and erro_serial:
            pygame.draw.rect(tela, (60, 15, 15), (x_box, 515, largura_box, 36), border_radius=10)
            pygame.draw.rect(tela, VERMELHO, (x_box, 515, largura_box, 36), 2, border_radius=10)
            aviso_s = mensagem_serial or "Falha na conexão com o Arduino (COM3)"
            aviso_render = fonte_menu_sub.render(aviso_s, True, VERMELHO)
            tela.blit(aviso_render, (x_box + (largura_box - aviso_render.get_width()) // 2, 523))

        # PAINEL DE RANKING POR NÍVEL (À DIREITA)
        _desenhar_painel_ranking(
            690,
            170,
            ranking_nivel,
            scores_ranking,
            dropdown_aberto,
            pos_mouse,
            anim_tempo=None,
            combo_rect=COMBO_RANKING_INICIAL_RECT,
        )

        pygame.display.flip()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                encerrar_modulo()

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                ranking_nivel, dropdown_aberto, alterou = _processar_clique_combo_ranking(
                    evento.pos,
                    ranking_nivel,
                    dropdown_aberto,
                    combo_rect=COMBO_RANKING_INICIAL_RECT,
                )
                if alterou:
                    scores_ranking = carregar_scores(ranking_nivel)

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_1:
                    dificuldade = 1
                    reiniciar_partida()
                    return True

                if evento.key == pygame.K_2:
                    dificuldade = 2
                    reiniciar_partida()
                    return True

                if evento.key == pygame.K_3:
                    dificuldade = 3
                    reiniciar_partida()
                    return True

                if evento.key == pygame.K_ESCAPE:
                    if pode_voltar_final:
                        return False
                    encerrar_modulo()

# CRIAR NOTA
def _escolher_proximo_padrao(lista_padroes):
    """Seleciona próximo padrão evitando repetição imediata da mesma sequência."""
    global ultimo_padrao_idx
    if len(lista_padroes) <= 1:
        ultimo_padrao_idx = 0
        return lista_padroes[0]
    candidatos = [i for i in range(len(lista_padroes)) if i != ultimo_padrao_idx]
    ultimo_padrao_idx = random.choice(candidatos)
    return lista_padroes[ultimo_padrao_idx]

def _escolher_proximo_padrao_dificil():
    """Alterna ritmos principais (Chimbal contínuo), viradas sem Chimbal e Caixa+Surdo simultâneos."""
    global dificil_fase, ultimo_padrao_idx, ultimo_virada_idx

    fase_atual = dificil_fase
    dificil_fase = (dificil_fase + 1) % 5

    if fase_atual in (0, 1, 3):
        return _escolher_proximo_padrao(PADROES_DIFICIL_PRINCIPAL)
    elif fase_atual == 2:
        # Alterna viradas sem Chimbal, iniciando pela Virada 1 (A,A,A,G,G,G,K)
        if ultimo_virada_idx == -1 or len(PADROES_DIFICIL_VIRADAS) == 1:
            ultimo_virada_idx = 0
        else:
            candidatos = [i for i in range(len(PADROES_DIFICIL_VIRADAS)) if i != ultimo_virada_idx]
            ultimo_virada_idx = random.choice(candidatos)
        return PADROES_DIFICIL_VIRADAS[ultimo_virada_idx]
    else:
        return random.choice(PADROES_DIFICIL_CAIXA_SURDO)

def criar_nota():
    global padrao_atual, padrao_index, proximo_grupo_id

    if dificuldade == 1:
        insts = (random.choice(list(CORES.keys())),)
    elif dificuldade == 2:
        if not padrao_atual or padrao_index >= len(padrao_atual):
            padrao_atual = _escolher_proximo_padrao(PADROES_MEDIO)
            padrao_index = 0
        insts = (padrao_atual[padrao_index],)
        padrao_index += 1
    else:
        if not padrao_atual or padrao_index >= len(padrao_atual):
            padrao_atual = _escolher_proximo_padrao_dificil()
            padrao_index = 0
        passo = padrao_atual[padrao_index]
        insts = passo if isinstance(passo, (tuple, list)) else (passo,)
        padrao_index += 1

    grupo_id = proximo_grupo_id
    proximo_grupo_id += 1
    if dificuldade == 3:
        grupos_notas[grupo_id] = {
            "total": len(insts),
            "acertos": 0,
            "primeiro_tempo": None,
            "teve_erro": False,
        }

    tempo_percurso_ms = (LARGURA - LINHA_EXEC) / velocidade * (1000.0 / 60.0)
    tempo_alvo = pygame.time.get_ticks() + tempo_percurso_ms
    for inst in insts:
        notas.append({
            "inst": inst,
            "x": LARGURA,
            "y": Y_POS[inst],
            "status": "normal",
            "tempo_alvo": tempo_alvo,
            "grupo_id": grupo_id,
        })

# DESENHAR NOTA (FIGURAS MUSICAIS TRADICIONAIS COM HASTE)
def desenhar_nota(x, y, inst, status):
    if status == "acerto":
        cor = (0, 255, 120)
    elif status == "erro":
        cor = (255, 70, 70)
    else:
        cor = CORES[inst]

    ix = int(x)
    iy = int(y)
    altura_haste = 30
    espessura_haste = 3

    if inst == "D":
        # Chimbal (D - amarelo): cabeça em X com haste vertical para cima
        raio_x = 7
        pygame.draw.line(tela, cor, (ix - raio_x, iy - raio_x), (ix + raio_x, iy + raio_x), 3)
        pygame.draw.line(tela, cor, (ix - raio_x, iy + raio_x), (ix + raio_x, iy - raio_x), 3)
        # Haste vertical conectada ao lado direito da cabeça
        pygame.draw.line(tela, cor, (ix + raio_x, iy), (ix + raio_x, iy - altura_haste), espessura_haste)
    else:
        # Caixa (A - azul), Tom 1 (G - roxo) e Surdo (K - laranja): cabeça oval preenchida com haste vertical para cima
        largura_oval = 18
        altura_oval = 12
        ret_oval = pygame.Rect(ix - largura_oval // 2, iy - altura_oval // 2, largura_oval, altura_oval)
        pygame.draw.ellipse(tela, cor, ret_oval)
        # Haste vertical conectada ao lado direito da cabeça oval
        x_haste = ix + largura_oval // 2 - 1
        pygame.draw.line(tela, cor, (x_haste, iy), (x_haste, iy - altura_haste), espessura_haste)

# PADS
def desenhar_pads():
    for inst, pad in pads.items():
        raio = 35 + pad["anim"]

        pygame.draw.circle(tela,(0,0,0),(pad["x"]+6,pad["y"]+6),raio)
        pygame.draw.circle(tela,CORES[inst],(pad["x"],pad["y"]),raio)
        pygame.draw.circle(tela,(230,230,230),(pad["x"],pad["y"]),raio-10)

        if inst == "A":
            pygame.draw.circle(tela, PRETO, (pad["x"],pad["y"]), 6)
        elif inst == "D":
            pygame.draw.line(tela, PRETO, (pad["x"]-10,pad["y"]), (pad["x"]+10,pad["y"]), 4)
        elif inst == "G":
            pygame.draw.line(tela, PRETO, (pad["x"]-10,pad["y"]-10),(pad["x"]+10,pad["y"]+10),4)
            pygame.draw.line(tela, PRETO, (pad["x"]+10,pad["y"]-10),(pad["x"]-10,pad["y"]+10),4)
        elif inst == "K":
            pygame.draw.circle(tela, PRETO, (pad["x"],pad["y"]), 3)

        if pad["anim"] > 0:
            pad["anim"] -= 2

        # Rótulo do instrumento em PT-BR abaixo do pad
        nome_pad = NOMES_INST.get(inst, inst)
        rot = fonte_pad.render(nome_pad, True, BRANCO)
        tela.blit(rot, (pad["x"] - rot.get_width() // 2, pad["y"] + 42))

# HUD
def desenhar_hud():
    barra = pygame.Surface((LARGURA,90), pygame.SRCALPHA)
    barra.fill((15,15,25,220))
    tela.blit(barra,(0,0))

    pygame.draw.line(tela,(60,60,90),(0,90),(LARGURA,90),2)

    tela.blit(fonte.render("SCORE:",True,(255,220,0)),(20,25))
    tela.blit(fonte.render(str(score),True,BRANCO),(130,25))

    tela.blit(fonte.render("COMBO:",True,(255,220,0)),(260,25))
    tela.blit(fonte.render(str(combo),True,BRANCO),(380,25))

    tela.blit(fonte.render("ERROS:",True,(255,220,0)),(500,25))
    tela.blit(fonte.render(f"{erros}/{max_erros}",True,BRANCO),(620,25))

    if modo_entrada == "arduino" and erro_serial:
        banner_rect = pygame.Rect(270, 98, 560, 32)
        pygame.draw.rect(tela, (60, 15, 15), banner_rect, border_radius=8)
        pygame.draw.rect(tela, VERMELHO, banner_rect, 2, border_radius=8)
        aviso_txt = mensagem_serial or "Arduino desconectado (COM3) — verifique o cabo USB"
        aviso_render = fonte_menu_sub.render(aviso_txt, True, VERMELHO)
        tela.blit(aviso_render, (270 + (560 - aviso_render.get_width()) // 2, 104))

# FEEDBACK FINAL COM BORDA DUPLA
def desenhar_feedback():
    if feedback_timer > 0:

        if feedback_texto == "BOM":
            cor = (0,255,120)
        elif feedback_texto == "EXCELENTE":
            cor = (255,140,0)
        elif feedback_texto == "INCRIVEL":
            cor = (255,215,0)

            # efeito brilho
            for _ in range(8):
                pygame.draw.circle(
                    tela,
                    (255,215,0),
                    (LARGURA - 150 + random.randint(-40,40),
                     60 + random.randint(-25,25)),
                    random.randint(2,5)
                )
        elif feedback_texto == "PESSIMO":
            cor = (255,0,0)
        else:
            cor = VERMELHO

        texto = fonte.render(feedback_texto, True, cor)

        x = LARGURA - texto.get_width() - 30
        y = 30

        # borda branca
        sombra_branca = fonte.render(feedback_texto, True, BRANCO)
        tela.blit(sombra_branca, (x+3,y+3))

        # borda preta
        sombra_preta = fonte.render(feedback_texto, True, PRETO)
        tela.blit(sombra_preta, (x+2,y+2))

        # texto principal
        tela.blit(texto, (x,y))
                       
def tela_final():

    tempo = 0
    anim_tempo = 0
    ranking_nivel = dificuldade
    dropdown_aberto = False
    scores = carregar_scores(ranking_nivel)

    while True:

        clock.tick(60)

        fundo()

        tempo += 0.05
        anim_tempo += 1
        pos_mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                encerrar_modulo()

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                ranking_nivel, dropdown_aberto, alterou = _processar_clique_combo_ranking(
                    evento.pos, ranking_nivel, dropdown_aberto
                )
                if alterou:
                    scores = carregar_scores(ranking_nivel)

            if evento.type == pygame.KEYDOWN:

                # REINICIAR
                if evento.key == pygame.K_r:
                    return "reiniciar"

                # ABRIR DESEMPENHO
                if evento.key == pygame.K_t:

                    tela_desempenho(
                    tela,
                    clock,
                    fonte,
                    fonte_titulo,
                    LARGURA,
                    ALTURA,
                    acertos_perfeitos,
                    cedo,
                    tarde,
                    erros_tempo,
                    dados_tempo,
                    dados_frequencia
                )
                # TROCAR DIFICULDADE
                if evento.key == pygame.K_d:
                    return "dificuldade"
                # SAIR
                if evento.key == pygame.K_ESCAPE:
                    encerrar_modulo()

        # =========================
        # BARRA SUPERIOR
        # =========================

        barra = pygame.Surface((LARGURA,90), pygame.SRCALPHA)

        barra.fill((15,15,25,220))

        tela.blit(barra,(0,0))

        pygame.draw.line(
            tela,
            (60,60,90),
            (0,90),
            (LARGURA,90),
            2
        )

        # =========================
        # TEXTO ESTILIZADO
        # =========================

        def texto_estilizado(
            txt,
            fonte,
            cor,
            borda,
            sombra,
            x,
            y
        ):

            render = fonte.render(txt, True, cor)

            borda_render = fonte.render(txt, True, borda)

            sombra_render = fonte.render(txt, True, sombra)

            tela.blit(sombra_render, (x+4, y+4))
            tela.blit(borda_render, (x+2, y+2))
            tela.blit(render, (x, y))

        # =========================
        # TÍTULO
        # =========================

        deslocamento_y = int(math.sin(tempo) * 8)

        titulo = "GAME OVER"

        largura = fonte_titulo.size(titulo)[0]

        x_titulo = (LARGURA - largura) // 2

        texto_estilizado(
            titulo,
            fonte_titulo,
            VERMELHO,
            PRETO,
            BRANCO,
            x_titulo,
            90 + deslocamento_y
        )

        # =========================
        # DADOS
        # =========================

        centro_x = LARGURA // 2

        texto_estilizado(
            f"Jogador: {nome_jogador}",
            fonte,
            BRANCO,
            PRETO,
            PRETO,
            centro_x - 150,
            260
        )

        texto_estilizado(
            f"Score: {score}",
            fonte,
            (255,220,0),
            PRETO,
            PRETO,
            centro_x - 150,
            300
        )

        # =========================
        # CONTROLES
        # =========================

        texto_estilizado(
            "Pressione R para jogar novamente",
            fonte,
            (0,255,120),
            PRETO,
            PRETO,
            centro_x - 220,
            360
        )

        texto_estilizado(
            "ESC para sair",
            fonte,
            BRANCO,
            PRETO,
            PRETO,
            centro_x - 100,
            400
        )

        texto_estilizado(
            "Pressione T para ver desempenho",
            fonte,
            (0,170,255),
            PRETO,
            PRETO,
            centro_x - 220,
            440
        )

        texto_estilizado(
            "Pressione D para trocar dificuldade",
            fonte,
            (255,220,0),
            PRETO,
            PRETO,
            centro_x - 220,
            480
        )

        # =========================
        # RANKING
        # =========================

        _desenhar_painel_ranking(
            780,
            180,
            ranking_nivel,
            scores,
            dropdown_aberto,
            pos_mouse,
            anim_tempo=anim_tempo,
            combo_rect=COMBO_RANKING_RECT,
        )

        pygame.display.flip()

def _registrar_acerto_nota(nota, tempo_ref, x_ref, incrementa_combo=True):
    """Registra acerto individual de instrumento, atualizando tempo, score e (quando aplicável) combo."""
    global acertos_perfeitos, cedo, tarde, score, combo, erros_consecutivos
    global velocidade, spawn, feedback_texto, feedback_timer

    diferenca = (LINHA_EXEC - x_ref) / velocidade * (1000.0 / 60.0)
    dados_tempo[nota["inst"]].append(diferenca)
    dados_frequencia[nota["inst"]]["acerto"] += 1

    resultado_tempo = avaliar_tempo(diferenca)
    if resultado_tempo == "PERFEITO":
        acertos_perfeitos += 1
    elif resultado_tempo == "CEDO":
        cedo += 1
    elif resultado_tempo == "TARDE":
        tarde += 1

    score += 100
    pads[nota["inst"]]["anim"] = 8
    nota["status"] = "acerto"

    if incrementa_combo:
        combo += 1
        erros_consecutivos = 0
        if combo % 5 == 0:
            cfg = CONFIG_DIFICULDADE[dificuldade]
            velocidade += cfg["vel_inc"]
            if cfg["vel_max"] is not None:
                velocidade = min(cfg["vel_max"], velocidade)
            spawn = max(cfg["spawn_min"], spawn - 2)
            for n_ativa in notas:
                if n_ativa["status"] == "normal":
                    n_ativa["tempo_alvo"] = tempo_ref + (n_ativa["x"] - LINHA_EXEC) / velocidade * (1000.0 / 60.0)

        if combo < 5:
            feedback_texto = "BOM"
        elif combo < 10:
            feedback_texto = "EXCELENTE"
        else:
            feedback_texto = "INCRIVEL"
        feedback_timer = 30
    else:
        if feedback_timer == 0:
            feedback_texto = "BOM"
            feedback_timer = 20


def _registrar_erro_nota(nota, tipo_freq):
    """Registra erro individual (fora_tempo ou passou_direto) sem duplicação."""
    global erros_tempo, combo, erros, erros_consecutivos, feedback_texto, feedback_timer

    desempenho.append("ERRO")
    erros_tempo += 1
    dados_frequencia[nota["inst"]][tipo_freq] += 1

    combo = 0
    erros += 1
    erros_consecutivos += 1
    nota["status"] = "erro"
    feedback_texto = "PESSIMO" if erros_consecutivos >= 3 else "ERROU"
    feedback_timer = 30


# SELEÇÃO INICIAL DE DIFICULDADE
tela_dificuldade(pode_voltar_final=False)

# LOOP 
rodando = True

while rodando:

    clock.tick(60)
    fundo()

    agora_frame = pygame.time.get_ticks()
    toque = None
    toques_frame = []

    #CONTROLE POR MODO ESCOLHIDO
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if modo_entrada == "teclado":
             if evento.type == pygame.KEYDOWN:
                 if evento.key == pygame.K_s:
                     toque = "D"; tocar_som("D")
                     toques_frame.append({"tipo": "D", "tempo": agora_frame, "usado": False})
                 if evento.key == pygame.K_f:
                     toque = "G"; tocar_som("G")
                     toques_frame.append({"tipo": "G", "tempo": agora_frame, "usado": False})
                 if evento.key == pygame.K_h:
                     toque = "A"; tocar_som("A")
                     toques_frame.append({"tipo": "A", "tempo": agora_frame, "usado": False})
                 if evento.key == pygame.K_k:
                     toque = "K"; tocar_som("K")
                     toques_frame.append({"tipo": "K", "tempo": agora_frame, "usado": False})
                
    if modo_entrada == "arduino" and arduino_conectado and serial_port is not None:
        try:
            if dificuldade == 3:
                leituras = 0
                while serial_port.in_waiting > 0 and leituras < 32:
                    raw = serial_port.readline()
                    dado = raw.decode("utf-8").strip()
                    leituras += 1
                    if dado in ["A", "D", "G", "K"]:
                        toque = dado
                        tocar_som(dado)
                        toques_frame.append({"tipo": dado, "tempo": agora_frame, "usado": False})
            else:
                if serial_port.in_waiting > 0:
                    raw = serial_port.readline()
                    dado = raw.decode("utf-8").strip()

                    if dado in ["A","D","G","K"]:
                        toque = dado
                        tocar_som(dado)
        except UnicodeDecodeError:
            pass
        except SERIAL_ERROS as exc:
            erro_serial = True
            mensagem_serial = "Arduino desconectado (COM3) — verifique o cabo USB"
            print(f"Erro na leitura serial: {exc}")
            fechar_serial()

    #tempo do jogador
    tempo_jogador = agora_frame if toque else None

    if not game_over_flag:

        contador += 1
        if contador >= spawn:
            criar_nota()
            contador = 0

        if dificuldade == 3:
            if toques_frame:
                historico_toques.extend(toques_frame)

            for nota in notas:
                nota["x"] -= velocidade

            # Avalia notas na janela espacial da linha de execução (priorizando mais próximas)
            candidatas = [n for n in notas if n["status"] == "normal" and abs(n["x"] - LINHA_EXEC) < 40]
            candidatas.sort(key=lambda n: abs(n["x"] - LINHA_EXEC))

            for nota in candidatas:
                toque_valido = None
                for h in historico_toques:
                    if not h["usado"] and h["tipo"] == nota["inst"]:
                        toque_valido = h
                        break

                if not toque_valido:
                    continue

                toque_valido["usado"] = True
                x_no_toque = nota["x"] + ((agora_frame - toque_valido["tempo"]) / (1000.0 / 60.0)) * velocidade
                gid = nota.get("grupo_id")
                grupo = grupos_notas.get(gid)

                if grupo and grupo["total"] == 2:
                    if grupo["acertos"] == 0 and not grupo["teve_erro"]:
                        grupo["acertos"] = 1
                        grupo["primeiro_tempo"] = toque_valido["tempo"]
                        _registrar_acerto_nota(nota, agora_frame, x_no_toque, incrementa_combo=False)
                    elif grupo["acertos"] == 1:
                        dt_sim = abs(toque_valido["tempo"] - grupo["primeiro_tempo"])
                        if dt_sim <= JANELA_SIMULTANEA_MS:
                            grupo["acertos"] = 2
                            _registrar_acerto_nota(nota, agora_frame, x_no_toque, incrementa_combo=(not grupo["teve_erro"]))
                        else:
                            grupo["teve_erro"] = True
                            _registrar_erro_nota(nota, "fora_tempo")
                    else:
                        # Parceiro do par já falhou anteriormente: instrumento acertado ganha 100 pts sem completar combo
                        _registrar_acerto_nota(nota, agora_frame, x_no_toque, incrementa_combo=False)
                else:
                    _registrar_acerto_nota(nota, agora_frame, x_no_toque, incrementa_combo=True)

            # Verifica notas que passaram direto e remove notas fora da tela
            for nota in notas[:]:
                if nota["status"] == "normal" and nota["x"] < LINHA_EXEC - 40:
                    gid = nota.get("grupo_id")
                    if gid in grupos_notas:
                        grupos_notas[gid]["teve_erro"] = True
                    _registrar_erro_nota(nota, "passou_direto")

                if nota["x"] < -50:
                    gid = nota.get("grupo_id")
                    notas.remove(nota)
                    if gid is not None and not any(n.get("grupo_id") == gid for n in notas):
                        grupos_notas.pop(gid, None)

            # Expira toques não consumidos fora da janela simultânea de 50 ms
            novos_toques = []
            for h in historico_toques:
                if h["usado"]:
                    continue
                if (agora_frame - h["tempo"]) > JANELA_SIMULTANEA_MS:
                    if h["tipo"] in dados_frequencia:
                        dados_frequencia[h["tipo"]]["fora_tempo"] += 1
                else:
                    novos_toques.append(h)
            historico_toques = novos_toques

        else:
            nota_alvo = min(notas, key=lambda n: abs(n["x"] - LINHA_EXEC)) if notas else None
            toque_consumido = False

            for nota in notas[:]:
                nota["x"] -= velocidade
                dist = abs(nota["x"]-LINHA_EXEC)

                if nota["status"] == "normal":

                    if toque and nota == nota_alvo and dist < 40:

                        pads[nota["inst"]]["anim"] = 8
                        toque_consumido = True

                        if toque == nota["inst"]:
                            _registrar_acerto_nota(nota, tempo_jogador, nota["x"], incrementa_combo=True)
                        else:
                            #erro registrado (fora de tempo / instrumento incorreto)
                            _registrar_erro_nota(nota, "fora_tempo")

                    elif nota["x"] < LINHA_EXEC - 40:

                        #erro por perder nota (passou direto)
                        _registrar_erro_nota(nota, "passou_direto")

                if nota["x"] < -50:
                    notas.remove(nota)

            if toque and not toque_consumido and toque in dados_frequencia:
                dados_frequencia[toque]["fora_tempo"] += 1

        if erros >= max_erros:
            game_over_flag = True

    else:
        if not score_salvo:
            salvar_score(nome_jogador, score, dificuldade)
            score_salvo = True

        resultado = tela_final()


        # REINICIAR OU TROCAR DIFICULDADE
        if resultado == "reiniciar":
            reiniciar_partida()
        elif resultado == "dificuldade":
            tela_dificuldade(pode_voltar_final=True)

    for y in linhas:
        pygame.draw.line(tela,(70,70,100),(0,y),(LARGURA,y),2)

    pygame.draw.line(tela,(0,170,255),(LINHA_EXEC,0),(LINHA_EXEC,ALTURA),3)

    for nota in notas:
        desenhar_nota(nota["x"],nota["y"],nota["inst"],nota["status"])

    desenhar_hud()
    desenhar_pads()
    desenhar_feedback()

    if feedback_timer > 0:
        feedback_timer -= 1

    pygame.display.flip()

encerrar_modulo()