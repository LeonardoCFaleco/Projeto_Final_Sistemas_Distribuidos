
# dist_servidor.py
import sys
import time
import socket
import pickle
from typing import List, Tuple
from model_forest_fire import criar_grade, random_ignite, passo_celula, conta_estados, EMPTY

def split_linhas(linhas: int, n_workers: int) -> List[Tuple[int, int]]:
    """Divide as 'linhas' linhas em n_workers blocos [start, end)."""
    base = linhas // n_workers
    rest = linhas % n_workers
    intervals = []
    start = 0
    for i in range(n_workers):
        extra = 1 if i < rest else 0
        end = start + base + extra
        intervals.append((start, end))
        start = end
    return intervals

def main():
    """
    Uso:
        python dist_servidor.py <linhas> <colunaunas> <passos> <n_workers> <porta>
    Exemplo:
        python dist_servidor.py 300 300 200 2 5000
    Depois, iniciar 2 clientees com a mesma porta.
    """
    if len(sys.argv) != 6:
        print("Uso: python dist_servidor.py <linhas> <colunaunas> <passos> <n_workers> <porta>")
        sys.exit(1)

    linhas = int(sys.argv[1])
    colunaunas = int(sys.argv[2])
    passos = int(sys.argv[3])
    n_workers = int(sys.argv[4])
    port = int(sys.argv[5])

    p_glinha = 0.01
    p_lightning = 0.0005

    # Cria a grade inicial
    grade = criar_grade(linhas, colunaunas, arvore_prob=0.6)
    random_ignite(grade, ignite_prob=0.01)

    # Socket servidor
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind(("0.0.0.0", port))
    servidor.listen(n_workers)
    print(f"Servidor escutando na porta {port}. Aguardando {n_workers} workers...")

    # Aceita conexões
    workers = []
    for i in range(n_workers):
        conn, addr = servidor.accept()
        print(f"Worker {i} conectado de {addr}")
        workers.append(conn)

    # Divide as linhas entre os workers
    intervals = split_linhas(linhas, n_workers)

    # Inicia simulação distribuída
    start = time.perf_counter()
    for passo in range(passos):
        new_grade = [[EMPTY for _ in range(colunaunas)] for _ in range(linhas)]

        # Envia tarefas
        for i, conn in enumerate(workers):
            start_linha, end_linha = intervals[i]
            data = {
                "grade": grade,
                "start_linha": start_linha,
                "end_linha": end_linha,
                "p_glinha": p_glinha,
                "p_lightning": p_lightning,
            }
            payload = pickle.dumps(data)
            # Primeiro envia o tamanho
            conn.sendall(len(payload).to_bytes(8, "big"))
            # Depois o conteúdo
            conn.sendall(payload)

        # Recebe resultados
        for i, conn in enumerate(workers):
            start_linha, end_linha = intervals[i]
            # Lê tamanho do payload de volta
            size_bytes = conn.recv(8)
            if not size_bytes:
                raise RuntimeError("Conexão com worker perdida.")
            size = int.from_bytes(size_bytes, "big")
            chunks = []
            remaining = size
            while remaining > 0:
                chunk = conn.recv(min(4096, remaining))
                if not chunk:
                    raise RuntimeError("Conexão com worker perdida durante recebimento.")
                chunks.append(chunk)
                remaining -= len(chunk)
            result_linhas = pickle.loads(b"".join(chunks))
            # Copia as linhas para a nova grade
            for local_r, linha_values in enumerate(result_linhas):
                new_grade[start_linha + local_r] = linha_values

        grade = new_grade
        print(f"Passo {passo + 1}/{passos} concluído (distribuído).")

        end = time.perf_counter()
    vazio, arvores, fogos = conta_estados(grade)
    print(f"Final: vazios={vazio}, arvores={arvores}, fogo={fogos}")
    print(f"Tamanho={linhas}x{colunaunas}, passos={passos}, workers={n_workers}, tempo_dist={end - start:.4f} s")


    # Envia mensagem de parada
    stop_payload = pickle.dumps({"stop": True})
    for conn in workers:
        try:
            conn.sendall(len(stop_payload).to_bytes(8, "big"))
            conn.sendall(stop_payload)
        except Exception:
            pass
        conn.close()

    servidor.close()


if __name__ == "__main__":
    main()
