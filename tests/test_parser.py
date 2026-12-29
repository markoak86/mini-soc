from src.parser import parse_line
from src.parser import parse_file
from pathlib import Path

LINEA_OK = '10.10.10.20 - - [04/Dec/2026:12:16:27 +0000] "GET /admin HTTP/1.1" 404 153 "-" "curl1/7.88.1" "-"'
LINEA_TLS = '10.10.10.10 - - [02/Dec/2026:13:36:25 +0000] "\\x16\\x03\\x01\\x06" 400 157 "-" "-" "-"'

def test_linea_normal():
    r = parse_line(LINEA_OK)
    assert r["ip"] == "10.10.10.20"
    assert r["ruta"] == "/admin"
    assert r["codigo"] == 404
    assert r["user_agent"] == "curl1/7.88.1"

def test_linea_rota():
    assert parse_line("esto no es un log") is None

def test_linea_tls():
    assert parse_line(LINEA_TLS) is None

BASE_DIR = Path(__file__).resolve().parent.parent
ruta = str(BASE_DIR / "data/samples/nginx_access_sample.txt")


def test_parse_file_muestra():
    eventos, rechazadas = parse_file(ruta)
    assert len(eventos) == 14
    assert rechazadas == 1

def test_timestamp_iso():
    result = parse_line(LINEA_OK)
    assert result["timestamp"] == "2026-12-04T12:16:27+00:00"

