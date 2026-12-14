import os
import sys
import subprocess
import math
import pygame

# Adiciona a pasta 'Telas' ao sys.path para garantir a resolução dos módulos importados pelo menu
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TELAS_DIR = os.path.join(BASE_DIR, "Telas")
if TELAS_DIR not in sys.path:
    sys.path.insert(0, TELAS_DIR)

from menu import menu

def tela_escolher_modo(tela, clock, nome_jogador):
    LARGURA, ALTURA = 1100, 650
    fonte_titulo = pygame.font.SysFont("arial", 52, bold=True)
    fonte_sub = pygame.font.SysFont("arial", 26, bold=True)
    fonte_opcao_tit = pygame.font.SysFont("arial", 30, bold=True)
    fonte_opcao_sub = pygame.font.SysFont("arial", 20, bold=True)
    fonte_esc = pygame.font.SysFont("arial", 24, bold=True)

    AMARELO = (255, 220, 0)
    AZUL    = (0, 170, 255)
    VERDE   = (0, 255, 120)
    CINZA   = (20, 20, 35)
    BRANCO  = (255, 255, 255)
    PRETO   = (0, 0, 0)

    # Verificação rápida se o Arduino está acessível na COM3 (abre e fecha imediatamente)
    arduino_conectado = False
    erro_serial_msg = "Arduino não detectado — conecte para habilitar"
    s = None
    try:
        import serial
        s = serial.Serial('COM3', 9600, timeout=0.01)
        arduino_conectado = True
    except ImportError:
        erro_serial_msg = "Biblioteca pyserial não instalada"
    except Exception:
        arduino_conectado = False
    finally:
        if s is not None:
            try:
                s.close()
            except Exception:
                pass

    def fundo():
        for y in range(ALTURA):
            cor = (5, 5 + y // 20, 15 + y // 18)
            pygame.draw.line(tela, cor, (0, y), (LARGURA, y))

    def texto_estilizado(txt, f, cor, borda, sombra, x, y):
        tela.blit(f.render(txt, True, sombra), (x + 4, y + 4))
        tela.blit(f.render(txt, True, borda), (x + 2, y + 2))
        tela.blit(f.render(txt, True, cor), (x, y))

    tempo = 0
    escolha = None

    while escolha is None:
        clock.tick(60)
        tempo += 0.05
        fundo()

        # Barra Superior
        barra = pygame.Surface((LARGURA, 90), pygame.SRCALPHA)
        barra.fill((15, 15, 25, 220))
        tela.blit(barra, (0, 0))
        pygame.draw.line(tela, (60, 60, 90), (0, 90), (LARGURA, 90), 2)

        # Título Animado
        deslocamento_y = int(math.sin(tempo) * 6)
        titulo = "FORMA DE JOGAR"
        largura_t = fonte_titulo.size(titulo)[0]
        texto_estilizado(titulo, fonte_titulo, AMARELO, PRETO, BRANCO, (LARGURA - largura_t) // 2, 18 + deslocamento_y)

        # Subtítulo com boas-vindas
        texto_jogador = f"Bem-vindo(a), {nome_jogador}! Escolha a forma de controle:"
        largura_j = fonte_sub.size(texto_jogador)[0]
        texto_estilizado(texto_jogador, fonte_sub, AZUL, PRETO, PRETO, (LARGURA - largura_j) // 2, 110)

        x_box = (LARGURA - 540) // 2

        # ─── Opção 1: TECLADO ───
        rect_tec = pygame.Rect(x_box, 175, 540, 110)
        pygame.draw.rect(tela, (15, 30, 20), rect_tec, border_radius=16)
        pygame.draw.rect(tela, VERDE, rect_tec, 2, border_radius=16)
        texto_estilizado("1 - TECLADO", fonte_opcao_tit, VERDE, PRETO, PRETO, x_box + 30, 190)
        texto_estilizado("Controle pelo teclado do computador", fonte_opcao_sub, BRANCO, PRETO, PRETO, x_box + 30, 240)

        # ─── Opção 2: BATERIA / ARDUINO ───
        cor_arduino = AZUL if arduino_conectado else (100, 100, 120)
        rect_ard = pygame.Rect(x_box, 315, 540, 110)
        pygame.draw.rect(tela, (10, 20, 35) if arduino_conectado else (20, 20, 30), rect_ard, border_radius=16)
        pygame.draw.rect(tela, cor_arduino, rect_ard, 2, border_radius=16)
        texto_estilizado("2 - BATERIA (ARDUINO)", fonte_opcao_tit, cor_arduino, PRETO, PRETO, x_box + 30, 330)

        if arduino_conectado:
            texto_estilizado("Arduino conectado  ✓  (sensores piezoelétricos)", fonte_opcao_sub, VERDE, PRETO, PRETO, x_box + 30, 380)
        else:
            pygame.draw.rect(tela, (40, 10, 10), (x_box + 20, 375, 500, 32), border_radius=8)
            texto_estilizado(erro_serial_msg, fonte_opcao_sub, (255, 80, 80), PRETO, PRETO, x_box + 30, 380)

        # ─── Opção ESC: Sair ───
        rect_esc = pygame.Rect(x_box, 455, 540, 60)
        pygame.draw.rect(tela, (25, 15, 15), rect_esc, border_radius=14)
        pygame.draw.rect(tela, (180, 60, 60), rect_esc, 2, border_radius=14)
        txt_esc = "ESC - Sair"
        larg_esc = fonte_esc.size(txt_esc)[0]
        texto_estilizado(txt_esc, fonte_esc, (255, 80, 80), PRETO, PRETO, (LARGURA - larg_esc) // 2, 470)

        pygame.display.flip()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_1:
                    escolha = "teclado"
                elif evento.key == pygame.K_2:
                    if arduino_conectado:
                        escolha = "arduino"
                elif evento.key == pygame.K_ESCAPE:
                    escolha = "sair"

    return escolha

def tela_escolha_nivel(tela, clock, nome_jogador, modo_entrada):
    LARGURA, ALTURA = 1100, 650
    fonte_titulo = pygame.font.SysFont("arial", 56, bold=True)
    fonte_sub = pygame.font.SysFont("arial", 26, bold=True)
    fonte_opcoes = pygame.font.SysFont("arial", 26, bold=True)

    BRANCO = (255, 255, 255)
    PRETO = (0, 0, 0)
    AMARELO = (255, 220, 0)
    AZUL = (0, 170, 255)
    VERDE = (0, 255, 120)
    CINZA = (25, 25, 40)
    BORDA_CINZA = (70, 70, 110)

    def fundo():
        for y in range(ALTURA):
            cor = (5, 5 + y // 20, 15 + y // 18)
            pygame.draw.line(tela, cor, (0, y), (LARGURA, y))

    def texto_estilizado(txt, fonte, cor, borda, sombra, x, y):
        render = fonte.render(txt, True, cor)
        borda_render = fonte.render(txt, True, borda)
        sombra_render = fonte.render(txt, True, sombra)
        tela.blit(sombra_render, (x + 4, y + 4))
        tela.blit(borda_render, (x + 2, y + 2))
        tela.blit(render, (x, y))

    escolha = None

    while escolha is None:
        clock.tick(60)
        fundo()

        # Barra Superior
        barra = pygame.Surface((LARGURA, 90), pygame.SRCALPHA)
        barra.fill((15, 15, 25, 220))
        tela.blit(barra, (0, 0))
        pygame.draw.line(tela, (60, 60, 90), (0, 90), (LARGURA, 90), 2)

        # Título
        titulo = "ESCOLHA O MÓDULO"
        largura_t = fonte_titulo.size(titulo)[0]
        texto_estilizado(titulo, fonte_titulo, AMARELO, PRETO, BRANCO, (LARGURA - largura_t) // 2, 75)

        # Boas-vindas ao Jogador
        texto_jogador = f"Bem-vindo(a), {nome_jogador}!"
        largura_j = fonte_sub.size(texto_jogador)[0]
        texto_estilizado(texto_jogador, fonte_sub, AZUL, PRETO, PRETO, (LARGURA - largura_j) // 2, 160)

        # Indicador do modo ativo
        modo_txt = f"Forma de jogar selecionada: {'BATERIA (ARDUINO)' if modo_entrada == 'arduino' else 'TECLADO'}"
        cor_modo = AZUL if modo_entrada == 'arduino' else VERDE
        largura_m = fonte_sub.size(modo_txt)[0]
        texto_estilizado(modo_txt, fonte_sub, cor_modo, PRETO, PRETO, (LARGURA - largura_m) // 2, 200)

        # Painel de Opções
        x_box = (LARGURA - 500) // 2

        # Opção 1: Nível 1
        pygame.draw.rect(tela, CINZA, (x_box, 260, 500, 65), border_radius=15)
        pygame.draw.rect(tela, BORDA_CINZA, (x_box, 260, 500, 65), 2, border_radius=15)
        texto_estilizado("1 - Módulo 1 (Bateria Hero)", fonte_opcoes, VERDE, PRETO, PRETO, x_box + 30, 278)

        # Opção 2: Nível 2
        pygame.draw.rect(tela, CINZA, (x_box, 350, 500, 65), border_radius=15)
        pygame.draw.rect(tela, BORDA_CINZA, (x_box, 350, 500, 65), 2, border_radius=15)
        texto_estilizado("2 - Módulo 2 (Partitura)", fonte_opcoes, AZUL, PRETO, PRETO, x_box + 30, 368)

        # Opção ESC: Sair
        pygame.draw.rect(tela, CINZA, (x_box, 440, 500, 65), border_radius=15)
        pygame.draw.rect(tela, BORDA_CINZA, (x_box, 440, 500, 65), 2, border_radius=15)
        texto_estilizado("ESC - Sair", fonte_opcoes, BRANCO, PRETO, PRETO, x_box + 30, 458)

        pygame.display.flip()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_1:
                    escolha = "nivel1"
                elif evento.key == pygame.K_2:
                    escolha = "nivel2"
                elif evento.key == pygame.K_ESCAPE:
                    escolha = "sair"

    return escolha

def main():
    # 1. Obter nome do jogador utilizando o menu de Telas/menu.py
    nome_jogador = menu()

    if not nome_jogador:
        return

    # 2. Inicializar contexto Pygame para o fluxo do jogo
    pygame.init()
    LARGURA, ALTURA = 1100, 650
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("MR Pauxis Music Groove - Forma de Jogar")
    clock = pygame.time.Clock()

    # 3. Escolha da forma de jogar (acontece apenas uma vez, antes da escolha dos módulos)
    modo_entrada = tela_escolher_modo(tela, clock, nome_jogador)

    if modo_entrada == "sair":
        pygame.quit()
        return

    # 4. Loop de Seleção de Nível (compartilha a forma de entrada escolhida)
    while True:
        pygame.display.set_caption("MR Pauxis Music Groove - Escolha o Módulo")
        opcao = tela_escolha_nivel(tela, clock, nome_jogador, modo_entrada)

        if opcao == "nivel1":
            path_nivel1 = os.path.join(TELAS_DIR, "jogonivel1.py")
            subprocess.run([sys.executable, path_nivel1, nome_jogador, modo_entrada], cwd=TELAS_DIR)
            # Restaura a tela após encerramento do nível
            pygame.init()
            tela = pygame.display.set_mode((LARGURA, ALTURA))
            pygame.display.set_caption("MR Pauxis Music Groove - Escolha o Módulo")

        elif opcao == "nivel2":
            path_nivel2 = os.path.join(TELAS_DIR, "jogonivel2partitura.py")
            subprocess.run([sys.executable, path_nivel2, nome_jogador, modo_entrada], cwd=TELAS_DIR)
            # Restaura a tela após encerramento do nível
            pygame.init()
            tela = pygame.display.set_mode((LARGURA, ALTURA))
            pygame.display.set_caption("MR Pauxis Music Groove - Escolha o Módulo")

        elif opcao == "sair":
            break

    pygame.quit()

if __name__ == "__main__":
    main()
