
# seq_floresta_fogo.py
import sys
import time
from model_forest_fire import criar_grade, random_ignite, passo_sequencial, conta_estados

def run_simulacao(linhas: int, colunaunas: int, iteracoes: int,
                   p_glinha: float, p_lightning: float) -> float:
    """Roda a simulação sequencial e retorna o tempo total em segundos."""
    grade = criar_grade(linhas, colunaunas, arvore_prob=0.6)
    random_ignite(grade, ignite_prob=0.01)

    start = time.perf_counter()
    for _ in range(iteracoes):
        grade = passo_sequencial(grade, p_glinha, p_lightning)
    end = time.perf_counter()

    vazio, arvores, fogos = conta_estados(grade)
    print(f"Final: vazios={vazio}, arvores={arvores}, fogo={fogos}")
    return end - start

def main():
    """
    Uso:
        python seq_floresta_fogo.py <linhas> <colunas> <iteracoes>
    Exemplo:
        python seq_floresta_fogo.py 300 300 200
    """
    if len(sys.argv) != 4:
        print("Uso: python seq_floresta_fogo.py <linhas> <colunas> <iteracoes>")
        sys.exit(1)

    linhas = int(sys.argv[1])
    colunaunas = int(sys.argv[2])
    iteracoes = int(sys.argv[3])

    p_glinha = 0.01
    p_lightning = 0.0005

    tempo = run_simulacao(linhas, colunaunas, iteracoes, p_glinha, p_lightning)
    print(f"Tamanho={linhas}x{colunaunas}, iteracoes={iteracoes}, tempo_seq={tempo:.4f} s")


if __name__ == "__main__":
    main()
