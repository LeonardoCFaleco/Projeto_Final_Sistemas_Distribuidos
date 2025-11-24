Exemplos de uso:

Sequencial:
    python seq_forest_fire.py 300 300 300

Paralelo:
    python par_forest_fire.py 300 300 300 4

Distribuído:
    # Em um terminal (servidor):
    python dist_server.py 300 300 300 2 5000

    # Em outros dois terminais (clientes):
    python dist_client.py 127.0.0.1 5000
    python dist_client.py 127.0.0.1 5000

