import pygame
from scores import carregar_scores
import math

pygame.init()

LARGURA, ALTURA = 1100, 650
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("MR Pauxis Music Groove - Menu")

fonte = pygame.font.SysFont("arial", 28, bold=True)
fonte_titulo = pygame.font.SysFont("arial", 66, bold=True)
fonte_ranking = pygame.font.SysFont("arial", 22, bold=True)
fonte_combo = pygame.font.SysFont("arial", 18, bold=True)

NIVEIS_RANKING = (1, 2, 3)
COMBO_RANKING_MENU_RECT = pygame.Rect(680, 248, 320, 36)

BRANCO = (255,255,255)
PRETO = (0,0,0)
AMARELO = (255,220,0)
VERDE = (0,255,120)
AZUL = (0,170,255)
VERMELHO = (240,50,50)
AZUL_ESCURO = (15,35,75)

OURO = (255,215,0)
PRATA = (192,192,192)
BRONZE = (205,127,50)

clock = pygame.time.Clock()

# FUNDO
def fundo():
    for y in range(ALTURA):
        cor = (5, 5 + y//20, 15 + y//18)
        pygame.draw.line(tela, cor, (0,y), (LARGURA,y))

# TEXTO ESTILIZADO
def _desenhar_texto_estilizado(superficie, txt, fonte_uso, cor, borda, sombra, x, y):
    render = fonte_uso.render(txt, True, cor)
    borda_render = fonte_uso.render(txt, True, borda)
    sombra_render = fonte_uso.render(txt, True, sombra)

    superficie.blit(sombra_render, (x + 4, y + 4))
    superficie.blit(borda_render, (x + 2, y + 2))
    superficie.blit(render, (x, y))


def texto_estilizado(txt, fonte, cor, borda, sombra, x, y):
    _desenhar_texto_estilizado(tela, txt, fonte, cor, borda, sombra, x, y)


def rect_opcao_ranking(idx, combo_rect):
    """Retorna o retângulo de uma opção aberta na caixa de seleção de ranking."""
    return pygame.Rect(
        combo_rect.x,
        combo_rect.bottom + idx * 34,
        combo_rect.width,
        34,
    )


def processar_clique_combo_ranking(pos, ranking_nivel, dropdown_aberto, combo_rect):
    """Trata cliques na caixa de seleção de ranking sem alterar a dificuldade da partida."""
    if dropdown_aberto:
        for idx, niv in enumerate(NIVEIS_RANKING):
            if rect_opcao_ranking(idx, combo_rect).collidepoint(pos):
                return niv, False, (niv != ranking_nivel)
        return ranking_nivel, False, False

    if combo_rect.collidepoint(pos):
        return ranking_nivel, True, False
    return ranking_nivel, False, False


def desenhar_combo_ranking(
    superficie,
    ranking_nivel,
    dropdown_aberto,
    pos_mouse,
    fonte_combo_uso,
    combo_rect,
):
    """Desenha a caixa de seleção de nível do ranking."""
    hover_header = combo_rect.collidepoint(pos_mouse)
    cor_borda = (0, 210, 255) if (dropdown_aberto or hover_header) else (0, 140, 220)
    pygame.draw.rect(superficie, (22, 26, 48), combo_rect, border_radius=8)
    pygame.draw.rect(superficie, cor_borda, combo_rect, 2, border_radius=8)

    label = f"Ranking do Nível {ranking_nivel}"
    txt_surf = fonte_combo_uso.render(label, True, BRANCO)
    superficie.blit(
        txt_surf,
        (combo_rect.x + 12, combo_rect.y + (combo_rect.height - txt_surf.get_height()) // 2),
    )

    cx = combo_rect.right - 20
    cy = combo_rect.centery
    if dropdown_aberto:
        pontos_seta = [(cx - 6, cy + 3), (cx + 6, cy + 3), (cx, cy - 4)]
    else:
        pontos_seta = [(cx - 6, cy - 3), (cx + 6, cy - 3), (cx, cy + 4)]
    pygame.draw.polygon(superficie, (0, 210, 255), pontos_seta)

    if dropdown_aberto:
        for idx, niv in enumerate(NIVEIS_RANKING):
            item_rect = rect_opcao_ranking(idx, combo_rect)
            hover = item_rect.collidepoint(pos_mouse)
            selecionado = (niv == ranking_nivel)
            if hover:
                cor_fundo = (40, 62, 105)
            elif selecionado:
                cor_fundo = (25, 42, 72)
            else:
                cor_fundo = (16, 20, 38)

            pygame.draw.rect(superficie, cor_fundo, item_rect, border_radius=6)
            pygame.draw.rect(superficie, AZUL, item_rect, 1, border_radius=6)

            cor_txt = VERDE if selecionado else BRANCO
            item_surf = fonte_combo_uso.render(f"Ranking do Nível {niv}", True, cor_txt)
            superficie.blit(
                item_surf,
                (item_rect.x + 12, item_rect.y + (item_rect.height - item_surf.get_height()) // 2),
            )


def desenhar_painel_ranking(
    superficie,
    x_base,
    y_base,
    ranking_nivel,
    scores_lista,
    dropdown_aberto,
    pos_mouse,
    fonte_titulo_painel,
    fonte_item,
    fonte_combo_uso,
    combo_rect,
    anim_tempo=None,
    largura_tela=LARGURA,
):
    """Renderiza título dinâmico, lista dos 5 primeiros colocados e caixa de seleção de nível."""
    _desenhar_texto_estilizado(
        superficie,
        f"RANKING – NÍVEL {ranking_nivel}",
        fonte_titulo_painel,
        AZUL,
        BRANCO,
        PRETO,
        x_base,
        y_base,
    )

    if not scores_lista:
        aviso_vazio = fonte_combo_uso.render("Sem pontuações neste nível", True, (180, 190, 215))
        superficie.blit(aviso_vazio, (x_base, y_base + 96))

    for i, s in enumerate(scores_lista[:5]):
        if anim_tempo is None:
            x = x_base
        else:
            delay = i * 12
            progresso = max(0, min(1, (anim_tempo - delay) / 20))
            x_inicial = largura_tela + 100
            x = x_inicial + (x_base - x_inicial) * progresso

        y = y_base + 94 + i * 30

        if i == 0:
            cor = OURO
            texto = f"👑 1. {s['nome']} - {s['score']}"
        elif i == 1:
            cor = PRATA
            texto = f"2. {s['nome']} - {s['score']}"
        elif i == 2:
            cor = BRONZE
            texto = f"3. {s['nome']} - {s['score']}"
        else:
            cor = BRANCO
            texto = f"{i+1}. {s['nome']} - {s['score']}"

        _desenhar_texto_estilizado(superficie, texto, fonte_item, cor, PRETO, PRETO, int(x), y)

    desenhar_combo_ranking(
        superficie,
        ranking_nivel,
        dropdown_aberto,
        pos_mouse,
        fonte_combo_uso,
        combo_rect,
    )


# MENU
def menu():
    nome = ""
    tempo = 0
    anim_tempo = 0
    ranking_nivel = 1
    dropdown_aberto = False
    scores_ranking = carregar_scores(ranking_nivel)

    while True:
        clock.tick(60)
        pos_mouse = pygame.mouse.get_pos()
        fundo()

        tempo += 0.05
        anim_tempo += 1

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                exit()

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                ranking_nivel, dropdown_aberto, alterou = processar_clique_combo_ranking(
                    evento.pos,
                    ranking_nivel,
                    dropdown_aberto,
                    COMBO_RANKING_MENU_RECT,
                )
                if alterou:
                    scores_ranking = carregar_scores(ranking_nivel)

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN and nome != "":
                    return nome
                elif evento.key == pygame.K_BACKSPACE:
                    nome = nome[:-1]
                else:
                    nome += evento.unicode

        # BARRA SUPERIOR
        barra = pygame.Surface((LARGURA,90), pygame.SRCALPHA)
        barra.fill((15,15,25,220))
        tela.blit(barra,(0,0))
        pygame.draw.line(tela,(60,60,90),(0,90),(LARGURA,90),2)

        # TÍTULO CENTRAL
        deslocamento_y = int(math.sin(tempo) * 8)
        titulo = "MR Pauxis Music Groove"
        largura = fonte_titulo.size(titulo)[0]
        x_titulo = (LARGURA - largura) // 2

        texto_estilizado(titulo, fonte_titulo, AMARELO, PRETO, BRANCO,
                         x_titulo, 90 + deslocamento_y)

        # BLOCO ESQUERDO (INPUT + TEXTOS)
        x_box = 120
        largura_box = 400
        altura_box = 50
        centro_esq = x_box + largura_box // 2

        # TEXTO
        lbl_nome = "Digite seu nome:"
        larg_lbl = fonte.size(lbl_nome)[0]
        texto_estilizado(lbl_nome, fonte, BRANCO, PRETO, PRETO,
                         centro_esq - larg_lbl // 2, 260)

        # CAIXA INPUT
        pygame.draw.rect(tela, (30,30,50),
                         (x_box, 300, largura_box, altura_box),
                         border_radius=12)

        pygame.draw.rect(tela, (80,80,120),
                         (x_box, 300, largura_box, altura_box),
                         2, border_radius=12)

        texto_estilizado(nome, fonte, VERDE, PRETO, PRETO,
                         x_box + 10, 310)

        # ENTER
        txt_enter = "Pressione ENTER para começar"
        larg_enter = fonte.size(txt_enter)[0]
        texto_estilizado(txt_enter,
                         fonte,
                         AMARELO,
                         PRETO,
                         PRETO,
                         centro_esq - larg_enter // 2,
                         380)

        # PAINEL DE RANKING À DIREITA
        desenhar_painel_ranking(
            tela,
            680,
            205,
            ranking_nivel,
            scores_ranking,
            dropdown_aberto,
            pos_mouse,
            fonte,
            fonte_ranking,
            fonte_combo,
            COMBO_RANKING_MENU_RECT,
            anim_tempo=anim_tempo,
            largura_tela=LARGURA,
        )

        pygame.display.flip()