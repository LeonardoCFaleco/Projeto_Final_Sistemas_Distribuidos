
# dist_cliente.py
import sys
import socket
import pickle
from model_forest_fire import passo_celula, EMPTY

def main():
    """
    Uso:
        python dist_cliente.py <host_servidor> <porta>
    Exemplo:
        python dist_cliente.py 127.0.0.1 5000
    """
    if len(sys.argv) != 3:
        print("Uso: python dist_cliente.py <host_servidor> <porta>")
        sys.exit(1)

    host = sys.argv[1]
    port = int(sys.argv[2])

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))
    print(f"Clientee conectado ao servidor {host}:{port}")

    while True:
        # Lê tamanho do payload
        size_bytes = sock.recv(8)
        if not size_bytes:
            print("Servidor encerrou a conexão.")
            break
        size = int.from_bytes(size_bytes, "big")


        # Lê o payload
        chunks = []
        remaining = size
        while remaining > 0:
            chunk = sock.recv(min(4096, remaining))
            if not chunk:
                print("Conexão encerrada pelo servidor.")
                sock.close()
                return
            chunks.append(chunk)
            remaining -= len(chunk)

        data = pickle.loads(b"".join(chunks))

        # Verifica se é mensagem de parada
        if isinstance(data, dict) and data.get("stop"):
            print("Recebida mensagem de parada. Encerrando clientee.")
            break

        grade = data["grade"]
        start_linha = data["start_linha"]
        end_linha = data["end_linha"]
        p_glinha = data["p_glinha"]
        p_lightning = data["p_lightning"]

        linhas = len(grade)
        colunaunas = len(grade[0])

        # Calcula as linhas atribuídas
        local_result = []
        for r in range(start_linha, end_linha):
            new_linha = []
            for c in range(colunaunas):
                new_linha.append(passo_celula(grade, r, c, p_glinha, p_lightning))
            local_result.append(new_linha)

        payload = pickle.dumps(local_result)
        sock.sendall(len(payload).to_bytes(8, "big"))
        sock.sendall(payload)

    sock.close()


if __name__ == "__main__":
    main()
