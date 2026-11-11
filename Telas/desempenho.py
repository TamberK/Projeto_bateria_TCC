import pygame
import sys

# =========================
# CORES
# =========================

BRANCO = (255,255,255)
PRETO = (0,0,0)

AZUL = (0,170,255)
VERDE = (0,255,120)
VERMELHO = (255,70,70)
LARANJA = (255,140,0)
AMARELO = (255,255,0)

# =========================
# FUNDO PADRONIZADO
# =========================

def fundo(tela, largura, altura):

    for y in range(altura):

        cor = (
            5,
            5 + y // 20,
            15 + y // 18
        )

        pygame.draw.line(
            tela,
            cor,
            (0, y),
            (largura, y)
        )

# =========================
# TELA DO GRÁFICO
# =========================

def tela_grafico_temporal(
        tela,
        clock,
        fonte,
        fonte_titulo,
        largura,
        altura,
        dados_tempo
    ):

    while True:

        clock.tick(60)

        # =========================
        # FUNDO
        # =========================

        fundo(tela, largura, altura)

        # EFEITO ESCURO CENTRAL
        overlay = pygame.Surface((largura, altura), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 40))
        tela.blit(overlay, (0,0))

        # =========================
        # PAINEL PRINCIPAL
        # =========================

        painel = pygame.Rect(80, 110, 940, 470)

        pygame.draw.rect(
            tela,
            (12,18,30),
            painel,
            border_radius=30
        )

        pygame.draw.rect(
            tela,
            (0,170,255),
            painel,
            width=3,
            border_radius=30
        )

        # =========================
        # TÍTULO
        # =========================

        sombra = fonte_titulo.render(
            "PRECISAO TEMPORAL",
            True,
            (0,40,70)
        )

        titulo = fonte_titulo.render(
            "PRECISAO TEMPORAL",
            True,
            (0,170,255)
        )

        tela.blit(sombra, (165,42))
        tela.blit(titulo, (160,35))

        # =========================
        # SUBTÍTULO
        # =========================

        subtitulo = fonte.render(
            "Analise temporal da execucao musical",
            True,
            BRANCO
        )

        tela.blit(subtitulo, (340,130))

        # =========================
        # LINHA CENTRAL
        # =========================

        y_centro = 420

        pygame.draw.line(
            tela,
            (240,240,240),
            (170, y_centro),
            (930, y_centro),
            4
        )

        # TEXTO DA LINHA
        texto_linha = pygame.font.SysFont(
            "arial",
            12,
            bold=True
        ).render(
            "LINHA DE PRECISAO (0ms)",
            True,
            (180,180,180)
        )

        tela.blit(texto_linha, (830,385))

        # =========================
        # INSTRUMENTOS
        # =========================

        instrumentos = ["A", "D", "G", "K"]

        nomes = {
            "A": "BUMBO",
            "D": "CAIXA",
            "G": "TOM",
            "K": "PRATO"
        }

        x_inicial = 210
        espacamento = 170
        largura_barra = 90

        # =========================
        # BARRAS
        # =========================

        for i, inst in enumerate(instrumentos):

            dados = dados_tempo[inst]

            media = (
                sum(dados) / len(dados)
                if len(dados) > 0 else 0
            )

            altura_barra = abs(media) * 2

            altura_barra = min(altura_barra, 180)

            x = x_inicial + i * espacamento

            # =========================
            # CORES
            # =========================

            if media > 15:

                cor = (255,140,0)

            elif media < -15:

                cor = (255,70,70)

            else:

                cor = (0,255,120)

            # =========================
            # GLOW
            # =========================

            glow = pygame.Surface(
                (largura_barra + 30, altura_barra + 30),
                pygame.SRCALPHA
            )

            pygame.draw.rect(
                glow,
                (*cor, 80),
                (0,0,largura_barra + 30, altura_barra + 30),
                border_radius=18
            )

            if media >= 0:

                tela.blit(
                    glow,
                    (x - 15, y_centro - altura_barra - 15)
                )

            else:

                tela.blit(
                    glow,
                    (x - 15, y_centro - 15)
                )

            # =========================
            # BARRAS
            # =========================

            if media >= 0:

                pygame.draw.rect(
                    tela,
                    cor,
                    (
                        x,
                        y_centro - altura_barra,
                        largura_barra,
                        altura_barra
                    ),
                    border_radius=15
                )

            else:

                pygame.draw.rect(
                    tela,
                    cor,
                    (
                        x,
                        y_centro,
                        largura_barra,
                        altura_barra
                    ),
                    border_radius=15
                )

            # =========================
            # BORDA
            # =========================

            if media >= 0:

                pygame.draw.rect(
                    tela,
                    BRANCO,
                    (
                        x,
                        y_centro - altura_barra,
                        largura_barra,
                        altura_barra
                    ),
                    2,
                    border_radius=15
                )

            else:

                pygame.draw.rect(
                    tela,
                    BRANCO,
                    (
                        x,
                        y_centro,
                        largura_barra,
                        altura_barra
                    ),
                    2,
                    border_radius=15
                )

            # =========================
            # VALORES
            # =========================

            valor = fonte.render(
                f"{media:.1f}ms",
                True,
                BRANCO
            )

            if media >= 0:

                tela.blit(
                    valor,
                    (x - 5, y_centro - altura_barra - 45)
                )

            else:

                tela.blit(
                    valor,
                    (x - 5, y_centro + altura_barra + 10)
                )

            # =========================
            # NOME INSTRUMENTO
            # =========================

            nome = fonte.render(
                nomes[inst],
                True,
                BRANCO
            )

            tela.blit(
                nome,
                (x - 5, 520)
            )

        # =========================
        # LEGENDA
        # =========================

        fonte_legenda = pygame.font.SysFont(
            "arial",
            16,
            bold=True
        )

        # CAIXA LEGENDA

        pygame.draw.rect(
            tela,
            (15,15,25),
            (180,600,700,40),
            border_radius=12
        )

        pygame.draw.rect(
            tela,
            (70,70,90),
            (180,600,700,40),
            width=2,
            border_radius=12
        )

        legenda1 = fonte_legenda.render(
            "VERDE = PRECISO",
            True,
            (0,255,120)
        )

        legenda2 = fonte_legenda.render(
            "LARANJA = ATRASANDO",
            True,
            (255,140,0)
        )

        legenda3 = fonte_legenda.render(
            "VERMELHO = ADIANTANDO",
            True,
            (255,70,70)
        )

        tela.blit(legenda1, (210,610))
        tela.blit(legenda2, (390,610))
        tela.blit(legenda3, (620,610))



        # =========================
        # BOTÃO VOLTAR
        # =========================
        
        #retangulo em volta
        pygame.draw.rect(
            tela,
            (20,20,35),
            (16,600,130,45),
            border_radius=15
        )
        #borda azul no retangulo
        pygame.draw.rect(
            tela,
            (0,170,255),
            (16,600,130,45),
            width=2,
            border_radius=15
        )

        fonte_voltar = pygame.font.SysFont(
            "arial",
            24,
            bold=True
        )
        voltar = fonte_voltar.render(
            "ESC:Voltar",
            True,
            (255,140,0)
        )

        # TEXTO DA BORDA CIANO

        voltar_borda = fonte_voltar.render(
            "ESC:Voltar",
            True,
            (0,255,255)
        )

        # DESENHA A BORDA EM VOLTA

        tela.blit(voltar_borda, (18,600))  # esquerda
        tela.blit(voltar_borda, (22,600))  # direita
        tela.blit(voltar_borda, (20,598))  # cima
        tela.blit(voltar_borda, (20,602))  # baixo

        # DESENHA O TEXTO PRINCIPAL

        tela.blit(voltar, (20,600))

        pygame.display.flip()


        # =========================
        # EVENTOS
        # =========================

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_ESCAPE:

                    pygame.event.clear()

                    return

# =========================
# TESTE 1 - FIGURA 1
# Distribuicao dos desvios temporais por instrumento (boxplot)
# =========================

def tela_teste1_figura1(
        tela,
        clock,
        fonte,
        fonte_titulo,
        largura,
        altura,
        dados_tempo
    ):
    """
    Teste de Desempenho 1 - correspondente a Figura 1 do artigo.
    Exibe a distribuicao dos desvios temporais por instrumento
    na forma de boxplot (Q1, mediana, Q3, bigodes, outliers).
    Eixo Y em milissegundos. Linha de referencia em 0 ms.
    Valores negativos = adiantamento (rushing).
    Valores positivos = atraso (dragging).
    """

    # -- Constantes locais -----------------------------------------
    CINZA     = (120, 120, 140)
    CINZA_ESC = (45, 50, 65)

    NOMES_INST = {"A": "BUMBO", "D": "CAIXA", "G": "TOM", "K": "PRATO"}
    CORES_INST = {
        "A": (0, 170, 255),
        "D": (255, 220, 0),
        "G": (170, 0, 255),
        "K": (255, 120, 0)
    }
    INSTRUMENTOS = ["A", "D", "G", "K"]

    fonte_eixo   = pygame.font.SysFont("arial", 13, bold=True)
    fonte_inst   = pygame.font.SysFont("arial", 19, bold=True)
    fonte_n      = pygame.font.SysFont("arial", 13)
    fonte_voltar = pygame.font.SysFont("arial", 22, bold=True)

    # -- Calculo do boxplot ----------------------------------------
    def calcular_boxplot(dados):
        if len(dados) < 2:
            return None
        s = sorted(dados)
        n = len(s)

        def quartil(p):
            idx = p * (n - 1)
            lo  = int(idx)
            hi  = min(lo + 1, n - 1)
            return s[lo] + (idx - lo) * (s[hi] - s[lo])

        q1  = quartil(0.25)
        med = quartil(0.50)
        q3  = quartil(0.75)
        iqr = q3 - q1

        lim_inf = q1 - 1.5 * iqr
        lim_sup = q3 + 1.5 * iqr

        bigode_inf = min((v for v in s if v >= lim_inf), default=s[0])
        bigode_sup = max((v for v in s if v <= lim_sup), default=s[-1])

        outliers = [v for v in s if v < lim_inf or v > lim_sup]

        return {
            "q1":         q1,
            "mediana":    med,
            "q3":         q3,
            "bigode_inf": bigode_inf,
            "bigode_sup": bigode_sup,
            "outliers":   outliers,
            "n":          n
        }

    # -- Escala Y (calculada uma vez, com base nos dados) ----------
    todos_valores = []
    for inst in INSTRUMENTOS:
        todos_valores.extend(dados_tempo[inst])

    if todos_valores:
        extremo   = max(abs(v) for v in todos_valores)
        escala_ms = max(extremo * 1.25, 50)
    else:
        escala_ms = 100

    if escala_ms <= 75:
        passo_grade = 25
    elif escala_ms <= 175:
        passo_grade = 50
    else:
        passo_grade = 100

    # -- Area de plot -----------------------------------------------
    X_EIXO   = 108
    X_INICIO = 128
    X_FIM    = 1058
    Y_TOPO   = 132
    Y_BASE   = 554
    Y_CENTRO = (Y_TOPO + Y_BASE) // 2
    ALTURA_PLOT = Y_BASE - Y_TOPO

    LARGURA_BOX = 56
    espac       = (X_FIM - X_INICIO) // 4
    X_CENTROS   = [X_INICIO + espac // 2 + i * espac for i in range(4)]

    def ms_para_y(ms_val):
        proporcao = ms_val / escala_ms
        return int(Y_CENTRO + proporcao * (ALTURA_PLOT // 2))

    def y_clamped(ms_val):
        return max(Y_TOPO, min(Y_BASE, ms_para_y(ms_val)))

    # -- Loop principal ---------------------------------------------
    while True:
        clock.tick(60)

        fundo(tela, largura, altura)

        # Painel de fundo
        painel = pygame.Rect(65, 90, 970, 522)
        pygame.draw.rect(tela, (12, 18, 30), painel, border_radius=18)
        pygame.draw.rect(tela, AZUL, painel, width=2, border_radius=18)

        # Titulo
        txt_titulo = "TESTE 1 - DISTRIBUICAO TEMPORAL"
        sombra_s = fonte_titulo.render(txt_titulo, True, (0, 40, 70))
        titulo_s = fonte_titulo.render(txt_titulo, True, AZUL)
        x_t = (largura - titulo_s.get_width()) // 2
        tela.blit(sombra_s, (x_t + 2, 28))
        tela.blit(titulo_s, (x_t, 26))

        # -- Grade e eixo Y ----------------------------------------
        marcas = set()
        v = 0.0
        while v <= escala_ms + 1:
            marcas.add(round(v))
            marcas.add(-round(v))
            v += passo_grade

        for ms_val in sorted(marcas):
            yp = ms_para_y(ms_val)
            if not (Y_TOPO <= yp <= Y_BASE):
                continue

            if ms_val == 0:
                pygame.draw.line(tela, (210, 210, 210),
                                 (X_EIXO, yp), (X_FIM, yp), 2)
                rot = fonte_eixo.render("0 ms", True, BRANCO)
                tela.blit(rot, (X_EIXO - rot.get_width() - 4,
                                yp - rot.get_height() // 2))
            else:
                for xt in range(X_EIXO, X_FIM, 12):
                    pygame.draw.line(tela, CINZA_ESC, (xt, yp), (xt + 5, yp), 1)
                rot = fonte_eixo.render(f"{int(ms_val):+d} ms", True, CINZA)
                tela.blit(rot, (X_EIXO - rot.get_width() - 4,
                                yp - rot.get_height() // 2))

        # Rotulos de direcao
        rot_rush = fonte_eixo.render(
            "RUSHING - adiantado (cedo)", True, VERMELHO)
        tela.blit(rot_rush, (X_INICIO + 4, Y_TOPO + 4))

        rot_drag = fonte_eixo.render(
            "DRAGGING - atrasado (tarde)", True, LARANJA)
        tela.blit(rot_drag, (X_INICIO + 4,
                              Y_BASE - rot_drag.get_height() - 4))

        # -- Boxplots -----------------------------------------------
        for i, inst in enumerate(INSTRUMENTOS):
            dados = dados_tempo[inst]
            cx    = X_CENTROS[i]
            cor   = CORES_INST[inst]
            x_esq = cx - LARGURA_BOX // 2
            x_dir = cx + LARGURA_BOX // 2

            nome_s = fonte_inst.render(NOMES_INST[inst], True, cor)
            tela.blit(nome_s,
                      (cx - nome_s.get_width() // 2, Y_BASE + 10))

            n_s = fonte_n.render(f"n = {len(dados)}", True, CINZA)
            tela.blit(n_s, (cx - n_s.get_width() // 2, Y_BASE + 32))

            if len(dados) == 0:
                msg = fonte_eixo.render("sem dados", True, CINZA)
                tela.blit(msg, (cx - msg.get_width() // 2, Y_CENTRO - 8))
                continue

            if len(dados) == 1:
                yp = y_clamped(dados[0])
                pygame.draw.circle(tela, cor, (cx, yp), 6)
                pygame.draw.circle(tela, BRANCO, (cx, yp), 6, 1)
                val_s = fonte_eixo.render(f"{dados[0]:.1f} ms", True, BRANCO)
                tela.blit(val_s,
                          (cx - val_s.get_width() // 2,
                           max(Y_TOPO + 2, yp - 18)))
                continue

            bp = calcular_boxplot(dados)

            # Q1 < Q3 em ms, portanto y_q1 < y_q3 em pixels
            y_q1  = y_clamped(bp["q1"])
            y_med = y_clamped(bp["mediana"])
            y_q3  = y_clamped(bp["q3"])
            y_bi  = y_clamped(bp["bigode_inf"])
            y_bs  = y_clamped(bp["bigode_sup"])

            box_top    = y_q1
            box_bottom = y_q3
            box_height = max(box_bottom - box_top, 1)

            # Fill semi-transparente Q1-Q3
            fill_surf = pygame.Surface((LARGURA_BOX, box_height), pygame.SRCALPHA)
            fill_surf.fill((*cor, 55))
            tela.blit(fill_surf, (x_esq, box_top))

            # Borda da caixa Q1-Q3
            pygame.draw.rect(tela, cor,
                             (x_esq, box_top, LARGURA_BOX, box_height), 2)

            # Linha da mediana
            pygame.draw.line(tela, BRANCO,
                             (x_esq, y_med), (x_dir, y_med), 3)

            # Valor numerico da mediana
            med_txt = fonte_eixo.render(
                f"{bp['mediana']:.1f} ms", True, BRANCO)
            label_y = max(Y_TOPO + 2, y_med - 16)
            tela.blit(med_txt, (cx - med_txt.get_width() // 2, label_y))

            # Bigode inferior: Q1 -> bigode_inf (sobe na tela)
            pygame.draw.line(tela, cor, (cx, box_top), (cx, y_bi), 1)
            pygame.draw.line(tela, cor, (cx - 10, y_bi), (cx + 10, y_bi), 2)

            # Bigode superior: Q3 -> bigode_sup (desce na tela)
            pygame.draw.line(tela, cor, (cx, box_bottom), (cx, y_bs), 1)
            pygame.draw.line(tela, cor, (cx - 10, y_bs), (cx + 10, y_bs), 2)

            # Outliers
            for ov in bp["outliers"]:
                yo = y_clamped(ov)
                pygame.draw.circle(tela, VERMELHO, (cx, yo), 4)
                pygame.draw.circle(tela, BRANCO, (cx, yo), 4, 1)

        # -- Legenda ------------------------------------------------
        leg_y = 606
        pygame.draw.rect(tela, (15, 15, 25),
                         (390, leg_y - 4, 640, 34), border_radius=10)
        pygame.draw.rect(tela, CINZA_ESC,
                         (390, leg_y - 4, 640, 34), 1, border_radius=10)

        pygame.draw.line(tela, BRANCO, (405, leg_y + 12), (432, leg_y + 12), 3)
        tela.blit(fonte_eixo.render("Mediana", True, BRANCO), (437, leg_y + 5))

        pygame.draw.rect(tela, CINZA, (530, leg_y + 3, 24, 17), 2)
        tela.blit(fonte_eixo.render("Caixa: Q1-Q3", True, CINZA), (558, leg_y + 5))

        pygame.draw.circle(tela, VERMELHO, (700, leg_y + 12), 5)
        pygame.draw.circle(tela, BRANCO,   (700, leg_y + 12), 5, 1)
        tela.blit(fonte_eixo.render("Outlier", True, VERMELHO), (710, leg_y + 5))

        pygame.draw.line(tela, CINZA, (800, leg_y + 4),  (800, leg_y + 20), 1)
        pygame.draw.line(tela, CINZA, (793, leg_y + 4),  (807, leg_y + 4),  2)
        pygame.draw.line(tela, CINZA, (793, leg_y + 20), (807, leg_y + 20), 2)
        tela.blit(fonte_eixo.render("Bigode (1,5xIQR)", True, CINZA), (815, leg_y + 5))

        # -- Botao Voltar -------------------------------------------
        pygame.draw.rect(tela, (20, 20, 35), (16, 606, 142, 40), border_radius=14)
        pygame.draw.rect(tela, AZUL, (16, 606, 142, 40), 2, border_radius=14)
        voltar_txt = fonte_voltar.render("ESC: Voltar", True, LARANJA)
        tela.blit(voltar_txt, (22, 614))

        pygame.display.flip()

        # -- Eventos ------------------------------------------------
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    pygame.event.clear()
                    return
# =========================
# MENU DE DESEMPENHO
# =========================

def tela_desempenho(
        tela,
        clock,
        fonte,
        fonte_titulo,
        largura,
        altura,
        acertos_perfeitos,
        cedo,
        tarde,
        erros_tempo,
        dados_tempo
    ):

    while True:

        clock.tick(60)

        fundo(tela, largura, altura)

        # =========================
        # CALCULOS
        # =========================

        total = (
            acertos_perfeitos
            + cedo
            + tarde
            + erros_tempo
        )

        precisao = (
            (acertos_perfeitos / total) * 100
            if total > 0 else 0
        )

        if precisao > 80:

            avaliacao = "EXCELENTE"

        elif precisao > 60:

            avaliacao = "BOM"

        else:

            avaliacao = "PRECISA TREINAR"

        # =========================
        # TITULO
        # =========================

        titulo = fonte_titulo.render(
            "DESEMPENHO",
            True,
            AZUL
        )

        tela.blit(titulo, (260,50))

        # =========================
        # INFORMACOES
        # =========================

        tela.blit(
            fonte.render(
                f"Perfeitos: {acertos_perfeitos}",
                True,
                VERDE
            ),
            (100,220)
        )

        tela.blit(
            fonte.render(
                f"Cedo: {cedo}",
                True,
                AMARELO
            ),
            (100,280)
        )

        tela.blit(
            fonte.render(
                f"Tarde: {tarde}",
                True,
                LARANJA
            ),
            (100,340)
        )

        tela.blit(
            fonte.render(
                f"Erros: {erros_tempo}",
                True,
                VERMELHO
            ),
            (100,400)
        )

        tela.blit(
            fonte.render(
                f"Precisao: {precisao:.1f}%",
                True,
                BRANCO
            ),
            (100,480)
        )

        tela.blit(
            fonte.render(
                f"Avaliacao: {avaliacao}",
                True,
                AZUL
            ),
            (100,540)
        )

        # =========================
        # MENU LATERAL
        # =========================

        pygame.draw.rect(
            tela,
            (20,20,35),
            (700,180,300,300),
            border_radius=20
        )

        menu_titulo = fonte.render(
            "AVALIACOES",
            True,
            BRANCO
        )

        tela.blit(menu_titulo, (770,210))

        opcao1 = fonte.render(
            "1 - Precisao Temporal",
            True,
            AZUL
        )

        tela.blit(opcao1, (730,300))

        # futuras opcoes

        opcao2 = fonte.render(
            "2 - Teste 1: Figura 1",
            True,
            AZUL
        )

        tela.blit(opcao2, (730,360))

        opcao3 = fonte.render(
            "3 - Evolucao",
            True,
            (120,120,120)
        )

        tela.blit(opcao3, (730,420))

        # =========================
        # VOLTAR
        # =========================

        voltar = fonte.render(
            "ESC para voltar",
            True,
            BRANCO
        )

        tela.blit(voltar, (80,620))

        pygame.display.flip()

        # =========================
        # EVENTOS
        # =========================

        for evento in pygame.event.get():

            if evento.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            if evento.type == pygame.KEYDOWN:

                # VOLTAR

                if evento.key == pygame.K_ESCAPE:

                    pygame.event.clear()

                    return

                # GRAFICO TEMPORAL

                if evento.key == pygame.K_1:

                    tela_grafico_temporal(
                        tela,
                        clock,
                        fonte,
                        fonte_titulo,
                        largura,
                        altura,
                        dados_tempo
                    )

                # TESTE 1 - FIGURA 1

                if evento.key == pygame.K_2:

                    tela_teste1_figura1(
                        tela,
                        clock,
                        fonte,
                        fonte_titulo,
                        largura,
                        altura,
                        dados_tempo
                    )