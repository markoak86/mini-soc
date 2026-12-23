from src.parser import parse_line
from src.parser import parse_file
from src.db import connect
from src.db import create_table
from src.db import insert_eventos
from src.rules import regla_deteccion_enumeracion_web
from datetime import datetime, timedelta, timezone
def test_insertar_muestra():
    conexion = connect(":memory:")
    create_table(conexion)
    eventos, _ = parse_file("C:/proyectos/mini-soc/data/samples/nginx_access_sample.txt")
    insert_eventos(conexion, eventos)
    total = conexion.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
    assert total == 14

def test_ip_con_mas_404():
    conexion = connect(":memory:")
    create_table(conexion)
    eventos, _ = parse_file("C:/proyectos/mini-soc/data/samples/nginx_access_sample.txt")
    insert_eventos(conexion, eventos)
    consulta = conexion.execute("SELECT ip, COUNT(*) AS total_404 FROM eventos WHERE codigo = 404 GROUP BY ip ORDER BY total_404 DESC;").fetchone()
    assert consulta == ("10.10.10.20", 11)

def test_una_alerta_por_rafaga():
    conexion = connect(":memory:")
    create_table(conexion)

    eventos, _ = parse_file("C:/proyectos/mini-soc/data/samples/nginx_access_sample.txt")
    insert_eventos(conexion, eventos)

    alertas = regla_deteccion_enumeracion_web(conexion)

    assert len(alertas) == 1
    assert "10.10.10.20" in alertas[0]

def test_cinco_404_separados_20s_no_alertan():
    conexion = connect(":memory:")
    base = datetime(2026, 12, 22, 15, 0, 0, tzinfo= timezone.utc)

    create_table(conexion)

    eventos = [
    {
        "ip": "10.10.10.20",
        "timestamp": (base + timedelta(seconds=20 * i)).isoformat(),
        "metodo": "GET",
        "ruta": f"/ruta-{i}",
        "codigo": 404,
        "bytes": 120,
        "user_agent": "pytest",
    }
    for i in range(5)
]

    insert_eventos(conexion, eventos)
    alertas = regla_deteccion_enumeracion_web(conexion)

    print("DEBUG alerta:", alertas)

    assert alertas == []