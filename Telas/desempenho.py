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
        # sombra escura (deslocada onde a identificaçção permenece mutua)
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
# TESTE 2 - FIGURA 2
# Matriz de frequencia de acertos e erros por peca (heatmap)
# =========================

def tela_teste2_figura2(
        tela,
        clock,
        fonte,
        fonte_titulo,
        largura,
        altura,
        dados_tempo,
        dados_frequencia=None
    ):
    """
    Teste de Desempenho 2 - correspondente a Figura 2 do artigo.
    Exibe uma matriz de frequencia (heatmap em escala de azul) com
    acertos, erros fora de tempo e erros por nota nao executada
    (passou direto) por peca da bateria.
    """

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
    COLUNAS = [
        ("acerto", "Acerto"),
        ("fora_tempo", "Erro (Fora de tempo)"),
        ("passou_direto", "Erro (Passou direto)")
    ]

    fonte_titulo_local = pygame.font.SysFont("arial", 28, bold=True)
    fonte_sub          = pygame.font.SysFont("arial", 13, bold=True)
    fonte_col          = pygame.font.SysFont("arial", 15, bold=True)
    fonte_eixo_nome    = pygame.font.SysFont("arial", 16, bold=True)
    fonte_inst         = pygame.font.SysFont("arial", 16, bold=True)
    fonte_valor        = pygame.font.SysFont("arial", 26, bold=True)
    fonte_escala       = pygame.font.SysFont("arial", 13, bold=True)
    fonte_voltar       = pygame.font.SysFont("arial", 20, bold=True)

    # Montagem dinamica da matriz com dados reais da partida
    matriz = []
    for inst in INSTRUMENTOS:
        if dados_frequencia and inst in dados_frequencia:
            reg = dados_frequencia[inst]
            linha = [
                int(reg.get("acerto", 0)),
                int(reg.get("fora_tempo", 0)),
                int(reg.get("passou_direto", 0))
            ]
        else:
            linha = [
                len(dados_tempo.get(inst, [])) if dados_tempo else 0,
                0,
                0
            ]
        matriz.append(linha)

    valores_flat = [v for linha in matriz for v in linha]
    max_freq = max(valores_flat) if valores_flat else 0
    escala_max = max(max_freq, 1)
    total_ocorrencias = sum(valores_flat)

    def cor_heatmap(t):
        t_clamped = max(0.0, min(1.0, t))
        # Azul claro (valores menores) -> Azul escuro (valores maiores)
        r = int(220 - t_clamped * (220 - 12))
        g = int(238 - t_clamped * (238 - 58))
        b = int(255 - t_clamped * (255 - 148))
        return (r, g, b)

    # Geometria da matriz e da legenda lateral
    GRID_X = 255
    GRID_Y = 140
    CELL_W = 190
    CELL_H = 88
    GRID_W = CELL_W * len(COLUNAS)
    GRID_H = CELL_H * len(INSTRUMENTOS)
    GRID_END = GRID_X + GRID_W
    GRID_BOTTOM = GRID_Y + GRID_H

    BAR_X = 895
    BAR_Y = GRID_Y
    BAR_W = 28
    BAR_H = GRID_H

    eixo_y_txt = pygame.transform.rotate(
        fonte_eixo_nome.render("Peça da Bateria", True, (190, 205, 230)),
        90
    )

    while True:
        clock.tick(60)
        fundo(tela, largura, altura)

        # Painel principal (mesmo padrao visual da Figura 1)
        painel = pygame.Rect(50, 10, 1000, 620)
        pygame.draw.rect(tela, (10, 14, 26), painel, border_radius=20)
        pygame.draw.rect(tela, AZUL, painel, width=2, border_radius=20)

        # Titulo principal
        txt_titulo = "FREQUÊNCIA DE ACERTOS E ERROS POR PEÇA"
        somb = fonte_titulo_local.render(txt_titulo, True, (0, 20, 50))
        bord = fonte_titulo_local.render(txt_titulo, True, PRETO)
        titl = fonte_titulo_local.render(txt_titulo, True, AMARELO)
        x_t = (largura - titl.get_width()) // 2
        tela.blit(somb, (x_t + 3, 23))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            tela.blit(bord, (x_t + dx, 20 + dy))
        tela.blit(titl, (x_t, 20))

        # Subtitulo
        sub = fonte_sub.render(
            "Ocorrências registradas na partida  |  Azul mais escuro indica maior frequência",
            True, (160, 180, 210)
        )
        tela.blit(sub, ((largura - sub.get_width()) // 2, 58))

        # Titulo do eixo Y (rotacionado)
        tela.blit(
            eixo_y_txt,
            (72, GRID_Y + (GRID_H - eixo_y_txt.get_height()) // 2)
        )

        # Cabecalhos das colunas
        for col_idx, (_, col_titulo) in enumerate(COLUNAS):
            cx = GRID_X + col_idx * CELL_W + CELL_W // 2
            cab_s = fonte_col.render(col_titulo, True, BRANCO)
            tela.blit(cab_s, (cx - cab_s.get_width() // 2, GRID_Y - 30))

        # Linhas (instrumentos) e celulas do heatmap
        for row_idx, inst in enumerate(INSTRUMENTOS):
            ry = GRID_Y + row_idx * CELL_H
            cy = ry + CELL_H // 2
            cor_inst = CORES_INST[inst]

            # Indicador colorido e nome da peca
            pygame.draw.circle(tela, cor_inst, (GRID_X - 20, cy), 6)
            pygame.draw.circle(tela, BRANCO, (GRID_X - 20, cy), 6, 1)
            nome_s = fonte_inst.render(NOMES_INST[inst], True, cor_inst)
            tela.blit(
                nome_s,
                (GRID_X - 34 - nome_s.get_width(), cy - nome_s.get_height() // 2)
            )

            for col_idx in range(len(COLUNAS)):
                valor = matriz[row_idx][col_idx]
                cx_cell = GRID_X + col_idx * CELL_W
                t = (valor / escala_max) if max_freq > 0 else 0.0
                cor_cel = cor_heatmap(t)

                rect_cel = pygame.Rect(cx_cell, ry, CELL_W, CELL_H)
                pygame.draw.rect(tela, cor_cel, rect_cel)
                pygame.draw.rect(tela, (20, 28, 46), rect_cel, 2)

                luminancia = 0.299 * cor_cel[0] + 0.587 * cor_cel[1] + 0.114 * cor_cel[2]
                cor_num = (10, 20, 45) if luminancia > 145 else BRANCO
                val_s = fonte_valor.render(str(valor), True, cor_num)
                tela.blit(
                    val_s,
                    (cx_cell + (CELL_W - val_s.get_width()) // 2,
                     ry + (CELL_H - val_s.get_height()) // 2)
                )

        # Borda externa da matriz
        pygame.draw.rect(tela, (80, 120, 175), (GRID_X, GRID_Y, GRID_W, GRID_H), 2)

        # Titulo do eixo X
        eixo_x_s = fonte_eixo_nome.render("Categoria de Desempenho", True, (190, 205, 230))
        tela.blit(
            eixo_x_s,
            (GRID_X + (GRID_W - eixo_x_s.get_width()) // 2, GRID_BOTTOM + 14)
        )

        # Legenda lateral (escala de frequencia)
        leg_tit = fonte_escala.render("Frequência", True, BRANCO)
        tela.blit(leg_tit, (BAR_X + (BAR_W - leg_tit.get_width()) // 2, BAR_Y - 26))

        for dy in range(BAR_H):
            t_bar = 1.0 - (dy / max(BAR_H - 1, 1))
            pygame.draw.line(
                tela,
                cor_heatmap(t_bar),
                (BAR_X, BAR_Y + dy),
                (BAR_X + BAR_W - 1, BAR_Y + dy)
            )
        pygame.draw.rect(tela, (80, 120, 175), (BAR_X, BAR_Y, BAR_W, BAR_H), 1)

        # Marcadores numericos da escala lateral
        marcas_escala = [(BAR_Y, str(max_freq))]
        if max_freq >= 2:
            marcas_escala.append((BAR_Y + BAR_H // 2, str(round(max_freq / 2))))
        marcas_escala.append((BAR_Y + BAR_H, "0"))

        for y_marca, txt_marca in marcas_escala:
            pygame.draw.line(
                tela, (160, 180, 210),
                (BAR_X + BAR_W, y_marca), (BAR_X + BAR_W + 5, y_marca), 1
            )
            m_s = fonte_escala.render(txt_marca, True, (200, 215, 235))
            tela.blit(m_s, (BAR_X + BAR_W + 9, y_marca - m_s.get_height() // 2))

        # Rodape: Botao Voltar e resumo real da partida
        leg_y = 583
        pygame.draw.rect(tela, (20, 20, 35), (58, leg_y - 4, 136, 36), border_radius=12)
        pygame.draw.rect(tela, AZUL,         (58, leg_y - 4, 136, 36), 2, border_radius=12)
        voltar_txt = fonte_voltar.render("ESC: Voltar", True, LARANJA)
        tela.blit(voltar_txt, (66, leg_y + 2))

        info_w = 520
        info_x = (largura - info_w) // 2 + 40
        pygame.draw.rect(tela, (15, 15, 25), (info_x, leg_y - 4, info_w, 32), border_radius=10)
        pygame.draw.rect(tela, CINZA_ESC,    (info_x, leg_y - 4, info_w, 32), 1, border_radius=10)
        if total_ocorrencias > 0:
            resumo_txt = f"Total de ocorrências registradas na partida: {total_ocorrencias}"
        else:
            resumo_txt = "Nenhuma ocorrência registrada nesta partida ainda"
        resumo_s = fonte_escala.render(resumo_txt, True, (190, 205, 230))
        tela.blit(
            resumo_s,
            (info_x + (info_w - resumo_s.get_width()) // 2, leg_y + 4)
        )

        pygame.display.flip()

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
        dados_tempo,
        dados_frequencia=None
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
            (650,180,405,300),
            border_radius=20
        )

        menu_titulo = fonte.render(
            "AVALIACOES",
            True,
            BRANCO
        )

        tela.blit(menu_titulo, (650 + (405 - menu_titulo.get_width()) // 2, 210))

        opcao1 = fonte.render(
            "1 - Precisao Temporal",
            True,
            AZUL
        )

        tela.blit(opcao1, (675,300))

        opcao2 = fonte.render(
            "2 - Acertos e Erros por Peça",
            True,
            AZUL
        )

        tela.blit(opcao2, (675,360))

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

                # TESTE 2 - FIGURA 2

                if evento.key == pygame.K_2:

                    tela_teste2_figura2(
                        tela,
                        clock,
                        fonte,
                        fonte_titulo,
                        largura,
                        altura,
                        dados_tempo,
                        dados_frequencia
                    )