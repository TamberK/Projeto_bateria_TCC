import pygame
import sys
import math
import random
import os
import serial
from menu import menu
from desempenho import tela_desempenho
from scores import salvar_score, carregar_scores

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

if modo_entrada == "arduino":
    try:
        serial_port = serial.Serial('COM3', 9600)
        arduino_conectado = True
    except:
        serial_port = None
        arduino_conectado = False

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
                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_1:
                    return "teclado"
                if evento.key == pygame.K_2:
                    if arduino_conectado:
                        return "arduino"
                if evento.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

if modo_entrada is None:
    try:
        s_test = serial.Serial('COM3', 9600, timeout=0.01)
        s_test.close()
        arduino_conectado = True
    except:
        arduino_conectado = False

    modo_entrada = escolher_modo()

    if modo_entrada == "arduino":
        try:
            serial_port = serial.Serial('COM3', 9600)
            arduino_conectado = True
        except:
            serial_port = None
            arduino_conectado = False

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

velocidade = 4
spawn = 60
contador = 0

game_over_flag = False

# CRIAR NOTA
def criar_nota():
    inst = random.choice(list(CORES.keys()))
    notas.append({
        "inst":inst,
        "x":LARGURA,
        "y":Y_POS[inst],
        "status": "normal",
        "tempo_alvo": pygame.time.get_ticks() + (LARGURA - LINHA_EXEC) / velocidade * 16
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

    while True:

        clock.tick(60)

        fundo()

        tempo += 0.05
        anim_tempo += 1

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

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
                # SAIR
                if evento.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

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

        # =========================
        # RANKING
        # =========================

        scores = carregar_scores()

        x_base = 780
        y_base = 180

        texto_estilizado(
            "RANKING",
            fonte,
            (0,170,255),
            BRANCO,
            PRETO,
            x_base,
            y_base
        )

        for i, s in enumerate(scores[:5]):

            delay = i * 12

            progresso = max(
                0,
                min(
                    1,
                    (anim_tempo - delay) / 20
                )
            )

            x_final = x_base
            x_inicial = LARGURA + 100

            x = x_inicial + (
                x_final - x_inicial
            ) * progresso

            y = y_base + 50 + i * 30

            if i == 0:

                cor = (255,215,0)

                texto = f"👑 1. {s['nome']} - {s['score']}"

            elif i == 1:

                cor = (192,192,192)

                texto = f"2. {s['nome']} - {s['score']}"

            elif i == 2:

                cor = (205,127,50)

                texto = f"3. {s['nome']} - {s['score']}"

            else:

                cor = BRANCO

                texto = f"{i+1}. {s['nome']} - {s['score']}"

            texto_estilizado(
                texto,
                pygame.font.SysFont(
                    "arial",
                    22,
                    bold=True
                ),
                cor,
                PRETO,
                PRETO,
                int(x),
                y
            )

        pygame.display.flip()

# LOOP 
rodando = True

while rodando:

    clock.tick(60)
    fundo()

    toque = None

    #CONTROLE POR MODO ESCOLHIDO
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if modo_entrada == "teclado":
             if evento.type == pygame.KEYDOWN:
                 if evento.key == pygame.K_s: toque = "D"; tocar_som("D")
                 if evento.key == pygame.K_f: toque = "G"; tocar_som("G")
                 if evento.key == pygame.K_h: toque = "A"; tocar_som("A")
                 if evento.key == pygame.K_k: toque = "K"; tocar_som("K")
                
    if modo_entrada == "arduino" and arduino_conectado:
        if serial_port.in_waiting > 0:
            dado = serial_port.readline().decode().strip()

            if dado in ["A","D","G","K"]:
                toque = dado
                tocar_som(dado)

    #tempo do jogador
    tempo_jogador = pygame.time.get_ticks() if toque else None

    if not game_over_flag:

        contador += 1
        if contador >= spawn:
            criar_nota()
            contador = 0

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

                        #avaliação de tempo
                        diferenca = tempo_jogador - nota["tempo_alvo"]

                        # SALVA O TEMPO REAL DO INSTRUMENTO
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
                        combo += 1
                        erros_consecutivos = 0
                        nota["status"] = "acerto"

                        if combo % 5 == 0:
                            velocidade += 0.3
                            spawn = max(30, spawn - 2)

                        if combo < 5:
                            feedback_texto = "BOM"
                        elif combo < 10:
                            feedback_texto = "EXCELENTE"
                        else:
                            feedback_texto = "INCRIVEL"

                    else:
                        #erro registrado (fora de tempo / instrumento incorreto)
                        desempenho.append("ERRO")
                        erros_tempo += 1
                        dados_frequencia[nota["inst"]]["fora_tempo"] += 1

                        combo = 0
                        erros += 1
                        erros_consecutivos += 1
                        nota["status"] = "erro" 
                        feedback_texto = "PESSIMO" if erros_consecutivos >= 3 else "ERROU"

                    feedback_timer = 30

                elif nota["x"] < LINHA_EXEC - 40:

                    #erro por perder nota (passou direto)
                    desempenho.append("ERRO")
                    erros_tempo += 1
                    dados_frequencia[nota["inst"]]["passou_direto"] += 1

                    erros += 1
                    combo = 0
                    erros_consecutivos += 1
                    nota["status"] = "erro"
                    feedback_texto = "PESSIMO" if erros_consecutivos >= 3 else "ERROU"
                    feedback_timer = 30

            if nota["x"] < -50:
                notas.remove(nota)

        if toque and not toque_consumido and toque in dados_frequencia:
            dados_frequencia[toque]["fora_tempo"] += 1

        if erros >= max_erros:
            game_over_flag = True

    else:
        if not score_salvo:
            salvar_score(nome_jogador, score)
            score_salvo = True

        resultado = tela_final()


        # REINICIAR JOGO o jogo dará continuedade no loop midi entre cores de sequencia / piezos serão totalmente acoplados de forma sequencial

        if resultado == "reiniciar":

            notas.clear()

            score = 0
            combo = 0
            erros = 0

            contador = 0

            velocidade = 4
            spawn = 60

            game_over_flag = False
            score_salvo = False

            erros_consecutivos = 0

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

            # RESET DE DESEMPENHO
            desempenho.clear()

            acertos_perfeitos = 0
            cedo = 0
            tarde = 0
            erros_tempo = 0

            # RESET DOS DADOS TEMPORAIS E FREQUENCIA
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

pygame.quit()
sys.exit()