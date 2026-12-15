import logging
import sys
import time

import requests
from prometheus_client import Gauge, start_http_server

url_numero_pessoas = "http://api.open-notify.org/astros.json"
url_local_ISS = "http://api.open-notify.org/iss-now.json"

logger = logging.getLogger(__name__)


def pega_local_ISS():
    """
    Pegar local atual da ISS
    """
    try:
        response = requests.get(url_local_ISS)
        data = response.json()
        return data["iss_position"]
    except Exception:
        print("Tivemos problemas para acessar a URL para capturar a localização da ISS")
        raise


def pega_numero_astronautas():
    """
    Pega o número de astronautas que estão no espaço.
    """
    try:
        response = requests.get(url_numero_pessoas, timeout=10)
        response.raise_for_status()
        data = response.json()

        return data["number"]

    except Exception as e:
        print(f"Tivemos problemas para acessar a URL: {e}")
        raise


def pega_nome_astronautas():
    """
    Pega os nomes dos astronautas que estão no espaço.
    """
    try:
        response = requests.get(url_numero_pessoas, timeout=10)
        response.raise_for_status()
        data = response.json()

        return data["people"]

    except Exception as e:
        print(f"Tivemos problemas para acessar a URL: {e}")
        raise


def atualiza_metricas():
    """
    Atualiza as métricas com os nomes dos astronautas, quantidade de astronautas na ISS e a localização da ISS.
    """

    numero_pessoas = Gauge("numero_de_astronautas", "Número de astronautas no espaço")

    nome_pessoas = Gauge(
        "nomes_dos_astronautas", "Nomes dos astronautas no espaço", ["nome"]
    )

    longitude = Gauge("longitude_iss", "Longitude atual da ISS")
    latitude = Gauge("latitude_iss", "Latitude atual da ISS")

    while True:
        try:
            quantidade = pega_numero_astronautas()
            numero_pessoas.set(quantidade)

            posicao = pega_local_ISS()
            longitude.set(float(posicao["longitude"]))
            latitude.set(float(posicao["latitude"]))

            print(f"A longitude atual da ISS é: {posicao['longitude']}")
            print(f"A latitude atual da ISS é: {posicao['latitude']}")
            nomes = pega_nome_astronautas()

            print(f"Número de astronautas: {quantidade}")

            nome_pessoas.clear()

            for pessoa in nomes:
                nome_pessoas.labels(nome=pessoa["name"]).set(1)

                print(f"Astronauta: {pessoa['name']}")

        except Exception:
            logger.exception("Tivemos problemas em atualizar a métrica")

        time.sleep(10)


def inicia_exporter():
    """
    Inicia o HTTP Server.
    """
    try:
        start_http_server(8898)
        return True

    except Exception as e:
        print(f"Tivemos problemas ao iniciar o HTTP Server: {e}")
        raise


def main():
    """
    Função principal que chama as demais funções.
    """
    try:
        inicia_exporter()
        print("HTTP Server iniciado")
        atualiza_metricas()

    except Exception:
        logger.exception("Tivemos problemas na inicialização do exporter")
        sys.exit(1)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    main()
