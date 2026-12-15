from unittest.mock import patch

from exporter import pega_numero_astronautas


@patch("exporter.requests.get")
def test_pega_numero_astronautas(mock_get):
    mock_get.return_value.json.return_value = {
        "number": 12
    }

    resultado = pega_numero_astronautas()

    assert resultado == 12