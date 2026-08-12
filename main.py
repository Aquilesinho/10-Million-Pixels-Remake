import pygame
import sys
import math
import random

pygame.init()

LARGURA = 1280
ALTURA = 720

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("10 Million Pixels - Aquilesinho Edition")

clock = pygame.time.Clock()

# =========================
# CONFIGURAÇÕES
# =========================

LIMIT = 2

CHANCE1 = 2
CHANCE2 = 0.5
TAMANHO_PIXEL = 50

RAIO_BOLA = 20

ZOOM = 1.0
ZOOM_MIN = 0.1
ZOOM_MAX = 10.0

camera_x = 0
camera_y = 0

FORCA = 0.15

TEMPO_PROTECAO_BOLA = 0.5

# =========================
# CORES
# =========================

COR_BACKGROUND = (20, 20, 40)

COR_ESCURO = (
    COR_BACKGROUND[0] // 3,
    COR_BACKGROUND[1] // 3,
    COR_BACKGROUND[2] // 3
)

COR_BOLA_1 = (255, 0, 0)
COR_BOLA_2 = (0, 255, 0)

COR_MULTIPLIER = (255, 255, 0)

COR_EVOLUER = (0, 255, 0)

# =========================
# MAPA
# =========================

# [ID, X, Y]

OBJETOS = []

# [X, Y]

DESCOBERTOS = [
    [-1, 3],
    [0, 3],
    [1, 3],

    [-2, 2],
    [-1, 2],
    [0, 2],
    [1, 2],
    [2, 2],

    [-3, 1],
    [-2, 1],
    [-1, 1],
    [0, 1],
    [1, 1],
    [2, 1],
    [3, 1],

    [-3, 0],
    [-2, 0],
    [-1, 0],
    [0, 0],
    [1, 0],
    [2, 0],
    [3, 0],

    [-3, -1],
    [-2, -1],
    [-1, -1],
    [0, -1],
    [1, -1],
    [2, -1],
    [3, -1],

    [-2, -2],
    [-1, -2],
    [0, -2],
    [1, -2],
    [2, -2],

    [-1, -3],
    [0, -3],
    [1, -3]
]

# [X, Y]

ESCUROS = []

# =========================
# BOLAS
# =========================

# [ID, X, Y, V]

BOLAS = [
    [1, 0, 0, 0]
]

# Cada bola tem sua própria direção e seu próprio nascimento.
# O ID é apenas o nível da bola.

DIRECOES = {
    id(BOLAS[0]): [0, 0]
}

TEMPOS_NASCIMENTO = {
    id(BOLAS[0]): pygame.time.get_ticks() / 1000
}


# =========================
# PARTÍCULAS
# =========================

# [X, Y, DX, DY, VIDA, TAMANHO, ALPHA]

PARTICULAS = []

# =========================
# CÂMERA
# =========================

arrastando_camera = False
mouse_anterior = (0, 0)

bola_puxada = None


# =========================
# COORDENADAS
# =========================

def mundo_para_tela(x, y):

    tela_x = (x - camera_x) * ZOOM + LARGURA / 2
    tela_y = (y - camera_y) * ZOOM + ALTURA / 2

    return tela_x, tela_y


def tela_para_mundo(x, y):

    mundo_x = (x - LARGURA / 2) / ZOOM + camera_x
    mundo_y = (y - ALTURA / 2) / ZOOM + camera_y

    return mundo_x, mundo_y


# =========================
# PEGAR BOLA
# =========================

def pegar_bola(id_bola):

    for bola in BOLAS:

        if bola[0] == id_bola:
            return bola

    return None


# =========================
# POSIÇÃO DA BOLA
# =========================

def bola_para_mundo(bola):

    x = bola[1] * TAMANHO_PIXEL
    y = bola[2] * TAMANHO_PIXEL

    x += TAMANHO_PIXEL / 2
    y += TAMANHO_PIXEL / 2

    return x, y


# =========================
# BACKGROUND
# =========================

def esta_descoberto(x, y):

    for posicao in DESCOBERTOS:

        if posicao[0] == x and posicao[1] == y:
            return True

    return False


# =========================
# ESCURO
# =========================

def esta_escuro(x, y):

    for posicao in ESCUROS:

        if posicao[0] == x and posicao[1] == y:
            return True

    return False


# =========================
# OBJETO
# =========================

def pegar_objeto(x, y):

    for objeto in OBJETOS:

        if objeto[1] == x and objeto[2] == y:
            return objeto

    return None


# =========================
# ADICIONAR ESCURO
# =========================

def adicionar_escuro(x, y):

    if esta_descoberto(x, y):
        return

    if pegar_objeto(x, y) is not None:
        return

    if esta_escuro(x, y):
        return

    ESCUROS.append([
        x,
        y
    ])

    # Chance de Multiplier

    if random.random() < CHANCE1 / 100:

        OBJETOS.append([
            1,
            x,
            y
        ])

        ESCUROS.pop()

        return

    # Chance de EVOLUER

    if random.random() < CHANCE2 / 100:

        OBJETOS.append([
            2,
            x,
            y
        ])

        ESCUROS.pop()


# =========================
# ATUALIZAR ESCUROS
# =========================

def atualizar_escuros():

    for posicao in DESCOBERTOS:

        x = posicao[0]
        y = posicao[1]

        adicionar_escuro(
            x + 1,
            y
        )

        adicionar_escuro(
            x - 1,
            y
        )

        adicionar_escuro(
            x,
            y + 1
        )

        adicionar_escuro(
            x,
            y - 1
        )


# =========================
# DESCOBRIR
# =========================

def descobrir(x, y):

    if esta_descoberto(x, y):
        return

    objeto = pegar_objeto(
        x,
        y
    )

    if objeto is not None:
        return

    ESCUROS[:] = [
        posicao
        for posicao in ESCUROS
        if not (
            posicao[0] == x and
            posicao[1] == y
        )
    ]

    DESCOBERTOS.append([
        x,
        y
    ])

    atualizar_escuros()


# =========================
# CRIAR PARTÍCULA
# =========================

def criar_particula_multiplier(x, y):

    centro_x = (
        x * TAMANHO_PIXEL +
        TAMANHO_PIXEL / 2
    )

    centro_y = (
        y * TAMANHO_PIXEL +
        TAMANHO_PIXEL / 2
    )

    angulo = random.uniform(
        0,
        math.pi * 2
    )

    distancia = random.uniform(
        3,
        20
    )

    velocidade = random.uniform(
        0.2,
        0.7
    )

    PARTICULAS.append([
        centro_x + math.cos(angulo) * distancia,
        centro_y + math.sin(angulo) * distancia,
        math.cos(angulo) * velocidade,
        math.sin(angulo) * velocidade,
        random.uniform(0.4, 1.0),
        random.uniform(2, 5),
        random.randint(60, 180)
    ])


# =========================
# ATUALIZAR PARTÍCULAS
# =========================

def atualizar_particulas():

    # Quantidade pequena de partículas
    # novas por frame.

    for objeto in OBJETOS:

        if objeto[0] != 1:
            continue

        if random.random() < 0.12:

            criar_particula_multiplier(
                objeto[1],
                objeto[2]
            )

    novas = []

    for particula in PARTICULAS:

        x = particula[0]
        y = particula[1]

        dx = particula[2]
        dy = particula[3]

        vida = particula[4]
        tamanho = particula[5]
        alpha = particula[6]

        x += dx
        y += dy

        dx *= 0.97
        dy *= 0.97

        vida -= 1 / 60

        alpha -= 3

        tamanho *= 0.97

        if vida > 0 and alpha > 0:

            novas.append([
                x,
                y,
                dx,
                dy,
                vida,
                tamanho,
                alpha
            ])

    PARTICULAS[:] = novas


# =========================
# DESENHAR PARTÍCULAS
# =========================

def desenhar_particulas():

    for particula in PARTICULAS:

        x = particula[0]
        y = particula[1]

        tamanho = particula[5]
        alpha = int(particula[6])

        tela_x, tela_y = mundo_para_tela(
            x,
            y
        )

        superficie = pygame.Surface(
            (
                max(1, int(tamanho * 4)),
                max(1, int(tamanho * 4)),
            ),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            superficie,
            (
                255,
                255,
                255,
                alpha
            ),
            (
                int(tamanho * 2),
                int(tamanho * 2)
            ),
            max(
                1,
                int(tamanho)
            )
        )

        tela.blit(
            superficie,
            (
                int(
                    tela_x -
                    tamanho * 2
                ),
                int(
                    tela_y -
                    tamanho * 2
                )
            )
        )


# =========================
# DESENHAR ESCUROS
# =========================

def desenhar_escuros():

    tamanho = TAMANHO_PIXEL * ZOOM

    for posicao in ESCUROS:

        x = (
            posicao[0] *
            TAMANHO_PIXEL
        )

        y = (
            posicao[1] *
            TAMANHO_PIXEL
        )

        x += TAMANHO_PIXEL / 2
        y += TAMANHO_PIXEL / 2

        tela_x, tela_y = mundo_para_tela(
            x,
            y
        )

        pygame.draw.rect(
            tela,
            COR_ESCURO,
            (
                int(tela_x - tamanho / 2),
                int(tela_y - tamanho / 2),
                int(tamanho + 1),
                int(tamanho + 1)
            )
        )


# =========================
# DESENHAR DESCOBERTOS
# =========================

def desenhar_descobertos():

    tamanho = TAMANHO_PIXEL * ZOOM

    for posicao in DESCOBERTOS:

        x = (
            posicao[0] *
            TAMANHO_PIXEL
        )

        y = (
            posicao[1] *
            TAMANHO_PIXEL
        )

        x += TAMANHO_PIXEL / 2
        y += TAMANHO_PIXEL / 2

        tela_x, tela_y = mundo_para_tela(
            x,
            y
        )

        pygame.draw.rect(
            tela,
            COR_BACKGROUND,
            (
                int(tela_x - tamanho / 2),
                int(tela_y - tamanho / 2),
                int(tamanho + 1),
                int(tamanho + 1)
            )
        )


# =========================
# DESENHAR OBJETOS
# =========================

def desenhar_objetos():

    tamanho = TAMANHO_PIXEL * ZOOM

    for objeto in OBJETOS:

        if objeto[0] == 1:
            cor = COR_MULTIPLIER

        elif objeto[0] == 2:
            cor = COR_EVOLUER

        else:
            continue

        x = (
            objeto[1] *
            TAMANHO_PIXEL
        )

        y = (
            objeto[2] *
            TAMANHO_PIXEL
        )

        x += TAMANHO_PIXEL / 2
        y += TAMANHO_PIXEL / 2

        tela_x, tela_y = mundo_para_tela(
            x,
            y
        )

        pygame.draw.rect(
            tela,
            cor,
            (
                int(tela_x - tamanho / 2),
                int(tela_y - tamanho / 2),
                int(tamanho + 1),
                int(tamanho + 1)
            )
        )


# =========================
# DESENHAR BOLAS
# =========================

def desenhar_bolas():

    for bola in BOLAS:

        x, y = bola_para_mundo(
            bola
        )

        tela_x, tela_y = mundo_para_tela(
            x,
            y
        )

        if bola[0] == 1:

            cor = COR_BOLA_1

        elif bola[0] == 2:

            cor = COR_BOLA_2

        else:

            # IDs futuros ainda não possuem cor própria.
            continue

        pygame.draw.circle(
            tela,
            cor,
            (
                int(tela_x),
                int(tela_y)
            ),
            max(
                1,
                int(RAIO_BOLA * ZOOM)
            )
        )

# =========================
# DESENHAR PUXADA
# =========================

def desenhar_puxada():

    if bola_puxada is None:
        return

    bola = bola_puxada

    if bola is None:
        return

    x, y = bola_para_mundo(
        bola
    )

    bola_tela_x, bola_tela_y = mundo_para_tela(
        x,
        y
    )

    mouse_x, mouse_y = pygame.mouse.get_pos()

    pygame.draw.line(
        tela,
        (255, 255, 255),
        (
            int(bola_tela_x),
            int(bola_tela_y)
        ),
        (
            mouse_x,
            mouse_y
        ),
        max(
            1,
            int(3 * ZOOM)
        )
    )


# =========================
# HITBOX CÍRCULO × QUADRADO
# =========================

def circulo_toca_quadrado(
    centro_x,
    centro_y,
    quadrado_x,
    quadrado_y
):

    esquerda = (
        quadrado_x *
        TAMANHO_PIXEL
    )

    direita = (
        esquerda +
        TAMANHO_PIXEL
    )

    cima = (
        quadrado_y *
        TAMANHO_PIXEL
    )

    baixo = (
        cima +
        TAMANHO_PIXEL
    )

    ponto_x = max(
        esquerda,
        min(
            centro_x,
            direita
        )
    )

    ponto_y = max(
        cima,
        min(
            centro_y,
            baixo
        )
    )

    distancia = math.hypot(
        centro_x - ponto_x,
        centro_y - ponto_y
    )

    return distancia <= RAIO_BOLA


# =========================
# DUPLICAR BOLA
# =========================

def duplicar_bola(bola):

    velocidade = bola[3]

    # MULTIPLIER mantém exatamente o mesmo ID.
    id_nova = bola[0]

    angulo = random.uniform(
        0,
        math.pi * 2
    )

    dx = math.cos(angulo)
    dy = math.sin(angulo)

    distancia = (
        RAIO_BOLA * 2.1
    )

    nova_x = (
        bola[1] +
        dx *
        distancia /
        TAMANHO_PIXEL
    )

    nova_y = (
        bola[2] +
        dy *
        distancia /
        TAMANHO_PIXEL
    )

    nova_bola = [
        id_nova,
        nova_x,
        nova_y,
        velocidade
    ]

    BOLAS.append(
        nova_bola
    )

    chave = id(nova_bola)

    DIRECOES[chave] = [
        dx,
        dy
    ]

    TEMPOS_NASCIMENTO[chave] = (
        pygame.time.get_ticks() /
        1000
    )

# =========================
# COLISÃO COM MULTIPLIER
# =========================

def verificar_colisao_multiplier():

    for bola in BOLAS:

        centro_x, centro_y = bola_para_mundo(
            bola
        )

        for objeto in OBJETOS[:]:

            if objeto[0] != 1:
                continue

            x = objeto[1]
            y = objeto[2]

            # EXATAMENTE a mesma
            # hitbox usada no escuro.

            if circulo_toca_quadrado(
                centro_x,
                centro_y,
                x,
                y
            ):

                # Multiplier vira background.

                descobrir(
                    x,
                    y
                )

                # Remove o Multiplier.

                OBJETOS.remove(
                    objeto
                )

                # Duplica.

                duplicar_bola(
                    bola
                )

                break


# =========================
# COLISÃO COM EVOLUER
# =========================

def verificar_colisao_evoluer():

    for bola in BOLAS:

        centro_x, centro_y = bola_para_mundo(
            bola
        )

        for objeto in OBJETOS[:]:

            if objeto[0] != 2:
                continue

            x = objeto[1]
            y = objeto[2]

            # Mesma hitbox dos outros objetos.

            if circulo_toca_quadrado(
                centro_x,
                centro_y,
                x,
                y
            ):

                # EVOLUER vira background.

                descobrir(
                    x,
                    y
                )

                # Remove o EVOLUER.

                OBJETOS.remove(
                    objeto
                )

                # O ID desta bola aumenta em 1.
                # Outras bolas com o mesmo ID não são afetadas.

                if bola[0] < LIMIT:
                    bola[0] += 1

                break

# =========================
# COLISÃO ENTRE BOLAS
# =========================

# Guarda quando cada par colidiu pela última vez.
# Isso impede a mesma colisão de acontecer
# dezenas de vezes seguidas enquanto as bolas
# ainda estão encostadas.

ULTIMAS_COLISOES = {}


def verificar_colisoes_bolas():

    agora = pygame.time.get_ticks() / 1000

    for i in range(len(BOLAS)):

        bola_a = BOLAS[i]

        chave_a = id(bola_a)

        tempo_a = TEMPOS_NASCIMENTO.get(
            chave_a,
            agora
        )

        if agora - tempo_a < TEMPO_PROTECAO_BOLA:
            continue

        for j in range(i + 1, len(BOLAS)):

            bola_b = BOLAS[j]

            chave_b = id(bola_b)

            tempo_b = TEMPOS_NASCIMENTO.get(
                chave_b,
                agora
            )

            if agora - tempo_b < TEMPO_PROTECAO_BOLA:
                continue

            chave = (
                min(chave_a, chave_b),
                max(chave_a, chave_b)
            )

            # Evita repetir a mesma colisão
            # enquanto as duas bolas continuam encostadas.

            if agora - ULTIMAS_COLISOES.get(
                chave,
                -999
            ) < 0.12:
                continue

            ax, ay = bola_para_mundo(bola_a)
            bx, by = bola_para_mundo(bola_b)

            dx = bx - ax
            dy = by - ay

            distancia = math.hypot(
                dx,
                dy
            )

            distancia_minima = RAIO_BOLA * 2

            if distancia >= distancia_minima:
                continue

            if distancia == 0:

                angulo = random.uniform(
                    0,
                    math.pi * 2
                )

                nx = math.cos(angulo)
                ny = math.sin(angulo)

                distancia = 0.001

            else:

                nx = dx / distancia
                ny = dy / distancia

            # =========================
            # SEPARAR AS BOLAS
            # =========================

            sobreposicao = (
                distancia_minima -
                distancia
            )

            separacao = (
                sobreposicao / 2 +
                0.5
            )

            ax -= nx * separacao
            ay -= ny * separacao

            bx += nx * separacao
            by += ny * separacao

            bola_a[1] = (
                ax -
                TAMANHO_PIXEL / 2
            ) / TAMANHO_PIXEL

            bola_a[2] = (
                ay -
                TAMANHO_PIXEL / 2
            ) / TAMANHO_PIXEL

            bola_b[1] = (
                bx -
                TAMANHO_PIXEL / 2
            ) / TAMANHO_PIXEL

            bola_b[2] = (
                by -
                TAMANHO_PIXEL / 2
            ) / TAMANHO_PIXEL

            # =========================
            # VELOCIDADES
            # =========================

            if bola_a[3] >= bola_b[3]:

                bola_bateu = bola_a
                bola_atingida = bola_b

            else:

                bola_bateu = bola_b
                bola_atingida = bola_a

            chave_bateu = id(bola_bateu)
            chave_atingida = id(bola_atingida)

            velocidade_bateu = bola_bateu[3]

            # A que bateu perde metade.

            bola_bateu[3] = (
                velocidade_bateu / 2
            )

            # A que foi acertada recebe
            # a velocidade da que bateu / 1.5.

            bola_atingida[3] = (
                velocidade_bateu / 1.5
            )

            # =========================
            # DIREÇÕES
            # =========================

            direcao_bateu = DIRECOES.get(
                chave_bateu,
                [0, 0]
            )

            direcao_atingida = DIRECOES.get(
                chave_atingida,
                [0, 0]
            )

            produto_bateu = (
                direcao_bateu[0] * nx +
                direcao_bateu[1] * ny
            )

            if produto_bateu > 0:

                direcao_bateu[0] -= (
                    2 *
                    produto_bateu *
                    nx
                )

                direcao_bateu[1] -= (
                    2 *
                    produto_bateu *
                    ny
                )

            produto_atingida = (
                direcao_atingida[0] * nx +
                direcao_atingida[1] * ny
            )

            if produto_atingida < 0:

                direcao_atingida[0] -= (
                    2 *
                    produto_atingida *
                    nx
                )

                direcao_atingida[1] -= (
                    2 *
                    produto_atingida *
                    ny
                )

            if (
                direcao_atingida[0] == 0 and
                direcao_atingida[1] == 0
            ):

                direcao_atingida[0] = nx
                direcao_atingida[1] = ny

            DIRECOES[chave_bateu] = [
                direcao_bateu[0],
                direcao_bateu[1]
            ]

            DIRECOES[chave_atingida] = [
                direcao_atingida[0],
                direcao_atingida[1]
            ]

            ULTIMAS_COLISOES[chave] = agora

# =========================
# QUEBRAR ÁREA PELA BOLA ID 2
# =========================

def quebrar_area_id2(x, y):

    quadrados = [
        (x, y),
        (x + 1, y),
        (x - 1, y),
        (x, y + 1),
        (x, y - 1)
    ]

    for quadrado_x, quadrado_y in quadrados:

        # Remove objeto que estiver no quadrado.

        OBJETOS[:] = [
            objeto
            for objeto in OBJETOS
            if not (
                objeto[1] == quadrado_x and
                objeto[2] == quadrado_y
            )
        ]

        # Se já é background, não precisa adicionar.

        if esta_descoberto(
            quadrado_x,
            quadrado_y
        ):
            continue

        # Remove dos escuros.

        ESCUROS[:] = [
            posicao
            for posicao in ESCUROS
            if not (
                posicao[0] == quadrado_x and
                posicao[1] == quadrado_y
            )
        ]

        # Vira background.

        DESCOBERTOS.append([
            quadrado_x,
            quadrado_y
        ])

    atualizar_escuros()


# =========================
# COLISÃO COM BLOCO
# =========================

def verificar_colisao(bola):

    chave_bola = id(bola)

    direcao = DIRECOES.get(
        chave_bola,
        [0, 0]
    )

    dx = direcao[0]
    dy = direcao[1]

    velocidade = bola[3]

    centro_x, centro_y = bola_para_mundo(
        bola
    )

    proximo_x = (
        centro_x +
        dx *
        velocidade
    )

    proximo_y = (
        centro_y +
        dy *
        velocidade
    )

    min_x = math.floor(
        (
            proximo_x -
            RAIO_BOLA
        ) /
        TAMANHO_PIXEL
    ) - 1

    max_x = math.floor(
        (
            proximo_x +
            RAIO_BOLA
        ) /
        TAMANHO_PIXEL
    ) + 1

    min_y = math.floor(
        (
            proximo_y -
            RAIO_BOLA
        ) /
        TAMANHO_PIXEL
    ) - 1

    max_y = math.floor(
        (
            proximo_y +
            RAIO_BOLA
        ) /
        TAMANHO_PIXEL
    ) + 1

    bateu_x = False
    bateu_y = False

    for y in range(
        min_y,
        max_y + 1
    ):

        for x in range(
            min_x,
            max_x + 1
        ):

            # Background não colide.

            if esta_descoberto(
                x,
                y
            ):
                continue

            # Multiplier não é bloco.

            if pegar_objeto(
                x,
                y
            ) is not None:
                continue

            # Mesma hitbox usada
            # para o Multiplier.

            if not circulo_toca_quadrado(
                proximo_x,
                proximo_y,
                x,
                y
            ):
                continue

            # ID 2 quebra o quadrado atingido
            # e os 4 quadrados face a face.
            #
            # ID 1 continua quebrando apenas
            # o quadrado que tocou.

            if bola[0] == 2:

                quebrar_area_id2(
                    x,
                    y
                )

            else:

                descobrir(
                    x,
                    y
                )

            centro_celula_x = (
                x *
                TAMANHO_PIXEL +
                TAMANHO_PIXEL / 2
            )

            centro_celula_y = (
                y *
                TAMANHO_PIXEL +
                TAMANHO_PIXEL / 2
            )

            diferenca_x = (
                proximo_x -
                centro_celula_x
            )

            diferenca_y = (
                proximo_y -
                centro_celula_y
            )

            if abs(diferenca_x) > abs(
                diferenca_y
            ):

                bateu_x = True

            elif abs(diferenca_y) > abs(
                diferenca_x
            ):

                bateu_y = True

            else:

                bateu_x = True
                bateu_y = True

    if bateu_x:
        dx = -dx

    if bateu_y:
        dy = -dy

    DIRECOES[chave_bola] = [
        dx,
        dy
    ]


# =========================
# ATUALIZAR BOLAS
# =========================

def atualizar_bolas():

    # Primeiro: blocos

    for bola in BOLAS:

        if bola[3] <= 0:
            continue

        verificar_colisao(
            bola
        )

    # Depois: movimento

    for bola in BOLAS:

        velocidade = bola[3]

        if velocidade <= 0:
            continue

        direcao = DIRECOES.get(
            id(bola),
            [0, 0]
        )

        bola[1] += (
            direcao[0] *
            velocidade /
            TAMANHO_PIXEL
        )

        bola[2] += (
            direcao[1] *
            velocidade /
            TAMANHO_PIXEL
        )

        bola[3] /= 1.01

        if bola[3] < 0.01:

            bola[3] = 0

    # Multiplier

    verificar_colisao_multiplier()

    # Evoluer

    verificar_colisao_evoluer()

    # Bolas

    verificar_colisoes_bolas()


# =========================
# INICIALIZAÇÃO
# =========================

atualizar_escuros()


# =========================
# LOOP
# =========================

while True:

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:

            pygame.quit()
            sys.exit()

        # =====================
        # ZOOM
        # =====================

        if evento.type == pygame.MOUSEWHEEL:

            mouse_x, mouse_y = pygame.mouse.get_pos()

            mundo_antes = tela_para_mundo(
                mouse_x,
                mouse_y
            )

            if evento.y > 0:
                ZOOM *= 1.15

            elif evento.y < 0:
                ZOOM /= 1.15

            ZOOM = max(
                ZOOM_MIN,
                min(
                    ZOOM,
                    ZOOM_MAX
                )
            )

            mundo_depois = tela_para_mundo(
                mouse_x,
                mouse_y
            )

            camera_x += (
                mundo_antes[0] -
                mundo_depois[0]
            )

            camera_y += (
                mundo_antes[1] -
                mundo_depois[1]
            )

        # =====================
        # MOUSE DOWN
        # =====================

        if evento.type == pygame.MOUSEBUTTONDOWN:

            if evento.button == 2:

                arrastando_camera = True

                mouse_anterior = (
                    pygame.mouse.get_pos()
                )

            if evento.button == 1:

                mouse_x, mouse_y = (
                    pygame.mouse.get_pos()
                )

                bola_puxada = None

                for bola in BOLAS:

                    x, y = bola_para_mundo(
                        bola
                    )

                    tela_x, tela_y = mundo_para_tela(
                        x,
                        y
                    )

                    distancia = math.hypot(
                        mouse_x - tela_x,
                        mouse_y - tela_y
                    )

                    if distancia <= (
                        RAIO_BOLA * ZOOM
                    ):

                        bola_puxada = bola

                        break

        # =====================
        # MOUSE UP
        # =====================

        if evento.type == pygame.MOUSEBUTTONUP:

            if evento.button == 2:

                arrastando_camera = False

            if evento.button == 1:

                if bola_puxada is not None:

                    bola = bola_puxada

                    if bola is not None:

                        x, y = bola_para_mundo(
                            bola
                        )

                        bola_tela_x, bola_tela_y = (
                            mundo_para_tela(
                                x,
                                y
                            )
                        )

                        mouse_x, mouse_y = (
                            pygame.mouse.get_pos()
                        )

                        dx = (
                            mouse_x -
                            bola_tela_x
                        )

                        dy = (
                            mouse_y -
                            bola_tela_y
                        )

                        distancia = math.hypot(
                            dx,
                            dy
                        )

                        if distancia > 0:

                            direcao_x = (
                                -dx /
                                distancia
                            )

                            direcao_y = (
                                -dy /
                                distancia
                            )

                            DIRECOES[
                                id(bola)
                            ] = [
                                direcao_x,
                                direcao_y
                            ]

                            velocidade = (
                                distancia *
                                FORCA /
                                2
                            )

                            bola[3] = velocidade

                bola_puxada = None

    # =========================
    # CÂMERA
    # =========================

    if arrastando_camera:

        mouse_atual = (
            pygame.mouse.get_pos()
        )

        dx = (
            mouse_atual[0] -
            mouse_anterior[0]
        )

        dy = (
            mouse_atual[1] -
            mouse_anterior[1]
        )

        camera_x -= dx / ZOOM
        camera_y -= dy / ZOOM

        mouse_anterior = mouse_atual

    # =========================
    # ATUALIZAR
    # =========================

    atualizar_bolas()

    atualizar_particulas()

    # =========================
    # RENDER
    # =========================

    tela.fill((0, 0, 0))

    desenhar_escuros()

    desenhar_descobertos()

    desenhar_objetos()

    desenhar_particulas()

    desenhar_bolas()

    desenhar_puxada()

    pygame.display.flip()

    clock.tick(144)
