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

    NOMES_INST = {
        "D": "CHIMBAL",
        "G": "TOM 1",
        "A": "CAIXA",
        "K": "SURDO"
    }
    CORES_INST = {
        "D": (255, 220, 0),    # Amarelo
        "G": (170, 0, 255),    # Roxo
        "A": (0, 170, 255),    # Azul
        "K": (255, 120, 0)     # Laranja
    }
    INSTRUMENTOS = ["D", "G", "A", "K"]

    fonte_eixo   = pygame.font.SysFont("arial", 13, bold=True)
    fonte_inst   = pygame.font.SysFont("arial", 16, bold=True)
    fonte_n      = pygame.font.SysFont("arial", 12)
    fonte_voltar = pygame.font.SysFont("arial", 20, bold=True)
    fonte_titulo_local = pygame.font.SysFont("arial", 32, bold=True)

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
    # Margens calculadas para caber título (topo), rótulos (base) e legenda
    X_EIXO   = 108
    X_INICIO = 128
    X_FIM    = 1058
    Y_TOPO   = 108   # recuado para abrir espaço ao título acima
    Y_BASE   = 522   # recuado para abrir espaço a rótulos + legenda abaixo
    Y_CENTRO = (Y_TOPO + Y_BASE) // 2
    ALTURA_PLOT = Y_BASE - Y_TOPO

    LARGURA_BOX = 64                                      # caixa um pouco mais larga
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

        # ── Painel de fundo ──────────────────────────────────────────
        # Engloba do topo até justo acima da legenda
        painel = pygame.Rect(50, 10, 1000, 620)
        pygame.draw.rect(tela, (10, 14, 26), painel, border_radius=20)
        pygame.draw.rect(tela, AZUL, painel, width=2, border_radius=20)

        # ── Título (amarelo + borda preta + sombra azul-escuro) ──────
        txt_titulo = "PRECISAO TEMPORAL: Distribuicao dos Desvios"
        # sombra escura (deslocada)
        somb = fonte_titulo_local.render(txt_titulo, True, (0, 20, 50))
        # contorno preto (4 direções)
        bord = fonte_titulo_local.render(txt_titulo, True, PRETO)
        # texto principal amarelo
        titl = fonte_titulo_local.render(txt_titulo, True, AMARELO)
        x_t  = (largura - titl.get_width()) // 2
        tela.blit(somb, (x_t + 3, 23))
        for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
            tela.blit(bord, (x_t + dx, 20 + dy))
        tela.blit(titl, (x_t, 20))

        # ── Subtítulo / identificação ─────────────────────────────────
        sub = fonte_eixo.render(
            "Eixo Y = desvio em ms  |  negativo = adiantado (rushing)  |  positivo = atrasado (dragging)",
            True, (160, 180, 210))
        tela.blit(sub, ((largura - sub.get_width()) // 2, 60))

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
                      (cx - nome_s.get_width() // 2, Y_BASE + 8))

            n_s = fonte_n.render(f"n = {len(dados)}", True, CINZA)
            tela.blit(n_s, (cx - n_s.get_width() // 2, Y_BASE + 27))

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

        # -- Legenda (centralizada, abaixo do gráfico) ----------------
        leg_y = 583   # posicionada dentro da janela de 650 px

        # caixa da legenda — centralizada
        leg_w = 660
        leg_x = (largura - leg_w) // 2
        pygame.draw.rect(tela, (15, 15, 25),
                         (leg_x, leg_y - 4, leg_w, 32), border_radius=10)
        pygame.draw.rect(tela, CINZA_ESC,
                         (leg_x, leg_y - 4, leg_w, 32), 1, border_radius=10)

        # itens da legenda com espaçamento proporcional
        offset = leg_x + 18

        # Mediana
        pygame.draw.line(tela, BRANCO, (offset, leg_y + 11), (offset + 24, leg_y + 11), 3)
        tela.blit(fonte_eixo.render("Mediana", True, BRANCO), (offset + 29, leg_y + 4))
        offset += 110

        # Caixa Q1–Q3
        pygame.draw.rect(tela, CINZA, (offset, leg_y + 3, 20, 16), 2)
        tela.blit(fonte_eixo.render("Caixa: Q1-Q3", True, CINZA), (offset + 25, leg_y + 4))
        offset += 148

        # Outlier
        pygame.draw.circle(tela, VERMELHO, (offset + 5, leg_y + 11), 5)
        pygame.draw.circle(tela, BRANCO,   (offset + 5, leg_y + 11), 5, 1)
        tela.blit(fonte_eixo.render("Outlier", True, VERMELHO), (offset + 15, leg_y + 4))
        offset += 100

        # Bigode
        pygame.draw.line(tela, CINZA, (offset + 5, leg_y + 3),  (offset + 5, leg_y + 19), 1)
        pygame.draw.line(tela, CINZA, (offset,     leg_y + 3),  (offset + 10, leg_y + 3),  2)
        pygame.draw.line(tela, CINZA, (offset,     leg_y + 19), (offset + 10, leg_y + 19), 2)
        tela.blit(fonte_eixo.render("Bigode (1,5xIQR)", True, CINZA), (offset + 15, leg_y + 4))

        # -- Botao Voltar (canto inferior esquerdo) -------------------
        pygame.draw.rect(tela, (20, 20, 35), (58, leg_y - 4, 136, 36), border_radius=12)
        pygame.draw.rect(tela, AZUL,         (58, leg_y - 4, 136, 36), 2, border_radius=12)
        voltar_txt = fonte_voltar.render("ESC: Voltar", True, LARANJA)
        tela.blit(voltar_txt, (66, leg_y + 2))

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

        opcao3 = fonte.render(
            "2 - Evolucao",
            True,
            (120,120,120)
        )

        tela.blit(opcao3, (730,360))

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

                # TESTE 1 - FIGURA 1

                if evento.key == pygame.K_1:

                    tela_teste1_figura1(
                        tela,
                        clock,
                        fonte,
                        fonte_titulo,
                        largura,
                        altura,
                        dados_tempo
                    )