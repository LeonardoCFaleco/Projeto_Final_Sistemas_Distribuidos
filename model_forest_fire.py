
# model_floresta_fogo.py
import random

EMPTY = 0
TREE = 1
FIRE = 2

def criar_grade(linhas: int, colunaunas: int, arvore_prob: float = 0.6) -> list[list[int]]:
    """Cria uma grade aleatória com árvores e espaços vazios."""
    grade: list[list[int]] = []
    for r in range(linhas):
        linha = []
        for c in range(colunaunas):
            if random.random() < arvore_prob:
                linha.append(TREE)
            else:
                linha.append(EMPTY)
        grade.append(linha)
    return grade

def random_ignite(grade: list[list[int]], ignite_prob: float = 0.001) -> None:
    """Coloca fogo aleatoriamente em algumas árvores, para iniciar o incêndio."""
    linhas = len(grade)
    colunaunas = len(grade[0])
    for r in range(linhas):
        for c in range(colunaunas):
            if grade[r][c] == TREE and random.random() < ignite_prob:
                grade[r][c] = FIRE

def passo_celula(grade: list[list[int]], r: int, c: int,
              p_glinha: float, p_lightning: float) -> int:
    """Calcula o próximo estado de uma célula (r,c), conforme as regras."""
    linhas = len(grade)
    colunaunas = len(grade[0])
    estado = grade[r][c]

    if estado == FIRE:
        return EMPTY  # queimou

    if estado == TREE:
        # Verifica vizinhos em fogo (vizinhança de von Neumann)
        neighbors = [
            (r - 1, c),
            (r + 1, c),
            (r, c - 1),
            (r, c + 1),
        ]
        for nr, nc in neighbors:
            if 0 <= nr < linhas and 0 <= nc < colunaunas:
                if grade[nr][nc] == FIRE:
                    return FIRE  # pega fogo pelo vizinho
        # Raio (fogo espontâneo)
        if random.random() < p_lightning:
            return FIRE
        return TREE

    # estado == EMPTY
    if random.random() < p_glinha:
        return TREE
    return EMPTY

def passo_sequencial(grade: list[list[int]],
                    p_glinha: float,
                    p_lightning: float) -> list[list[int]]:
    """Realiza um passo de simulação (versão sequencial)."""
    linhas = len(grade)
    colunaunas = len(grade[0])
    new_grade = [[EMPTY for _ in range(colunaunas)] for _ in range(linhas)]

    for r in range(linhas):
        for c in range(colunaunas):
            new_grade[r][c] = passo_celula(grade, r, c, p_glinha, p_lightning)

    return new_grade

def conta_estados(grade: list[list[int]]) -> tuple[int, int, int]:
    """Conta quantos vazios, árvores e focos de fogo existem na grade."""
    vazio = arvores = fogos = 0
    for linha in grade:
        for cell in linha:
            if cell == EMPTY:
                vazio += 1
            elif cell == TREE:
                arvores += 1
            elif cell == FIRE:
                fogos += 1
    return vazio, arvores, fogos
