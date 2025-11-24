
# par_floresta_fogo.py
import sys
import time
from threading import Thread
from model_forest_fire import criar_grade, random_ignite, passo_celula, conta_estados, EMPTY

def passo_paralelo(grade, p_glinha, p_lightning, n_threads: int):
    """Realiza um passo da simulação, dividindo as linhas entre threads."""
    linhas = len(grade)
    colunaunas = len(grade[0])
    new_grade = [[EMPTY for _ in range(colunaunas)] for _ in range(linhas)]

    def worker(start_linha: int, end_linha: int):
        # Cada thread calcula um bloco de linhas [start_linha, end_linha)
        for r in range(start_linha, end_linha):
            for c in range(colunaunas):
                new_grade[r][c] = passo_celula(grade, r, c, p_glinha, p_lightning)

    threads = []
    base = linhas // n_threads
    rest = linhas % n_threads
    start = 0
    for i in range(n_threads):
        # Distribui o resto nas primeiras 'rest' threads
        extra = 1 if i < rest else 0
        end = start + base + extra
        t = Thread(target=worker, args=(start, end), daemon=True)
        threads.append(t)
        t.start()
        start = end

    for t in threads:
        t.join()

    return new_grade

def run_simulacao_paralelo(linhas: int, colunaunas: int, iteracoes: int,
                            p_glinha: float, p_lightning: float,
                            n_threads: int) -> float:
    grade = criar_grade(linhas, colunaunas, arvore_prob=0.6)
    random_ignite(grade, ignite_prob=0.01)

    start = time.perf_counter()
    for _ in range(iteracoes):
        grade = passo_paralelo(grade, p_glinha, p_lightning, n_threads)
    end = time.perf_counter()

    vazio, arvores, fogos = conta_estados(grade)
    print(f"Final: vazios={vazio}, arvores={arvores}, fogo={fogos}")
    return end - start

def main():
    """
    Uso:
        python par_floresta_fogo.py <linhas> <colunas> <iteracoes> <n_threads>
    Exemplo:
        python par_floresta_fogo.py 300 300 200 4
    """
    if len(sys.argv) != 5:
        print("Uso: python par_floresta_fogo.py <linhas> <colunas> <iteracoes> <n_threads>")
        sys.exit(1)

    linhas = int(sys.argv[1])
    colunaunas = int(sys.argv[2])
    iteracoes = int(sys.argv[3])
    n_threads = int(sys.argv[4])

    p_glinha = 0.01
    p_lightning = 0.0005

    tempo = run_simulacao_paralelo(linhas, colunaunas, iteracoes, p_glinha, p_lightning, n_threads)
    print(f"Tamanho={linhas}x{colunaunas}, iteracoes={iteracoes}, threads={n_threads}, tempo_par={tempo:.4f} s")


if __name__ == "__main__":
    main()
