from src.parser import parse_line
from src.parser import parse_file
from src.db import connect, create_table, insert_eventos, create_table_alertas,guardar_alertas
from src.rules import regla_deteccion_enumeracion_web
from datetime import datetime, timedelta, timezone
from pathlib import Path

def test_insertar_muestra():
    conexion = connect(":memory:")
    create_table(conexion)
    BASE_DIR = Path(__file__).resolve().parent.parent
    ruta = str(BASE_DIR / "data/samples/nginx_access_sample.txt")
    eventos, _ = parse_file(ruta)
    insert_eventos(conexion, eventos)
    total = conexion.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
    assert total == 14

def test_ip_con_mas_404():
    conexion = connect(":memory:")
    create_table(conexion)
    BASE_DIR = Path(__file__).resolve().parent.parent
    ruta = str(BASE_DIR / "data/samples/nginx_access_sample.txt")
    eventos, _ = parse_file(ruta)
    
    insert_eventos(conexion, eventos)
    consulta = conexion.execute("SELECT ip, COUNT(*) AS total_404 FROM eventos WHERE codigo = 404 GROUP BY ip ORDER BY total_404 DESC;").fetchone()
    assert consulta == ("10.10.10.20", 11)

def test_una_alerta_por_rafaga():
    conexion = connect(":memory:")
    create_table(conexion)
    BASE_DIR = Path(__file__).resolve().parent.parent
    ruta = str(BASE_DIR / "data/samples/nginx_access_sample.txt")
    eventos, _ = parse_file(ruta)
   
    insert_eventos(conexion, eventos)
    alertas = regla_deteccion_enumeracion_web(conexion)

    assert len(alertas) == 1
    assert alertas[0]["ip"] == "10.10.10.20"
    assert alertas[0]["regla"] == "enumeracion_web"
    assert alertas[0]["tecnica"] == "T1595"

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

def test_guardar_alerta():
    conexion = connect(":memory:")
    create_table_alertas(conexion)

    alertas = [
            {
                "regla": "enumeracion_web",
                "tecnica": "T1595",
                "ip": "10.10.10.20",
                "inicio": "2026-12-09T10:00:01+00:00",
                "fin": "2026-12-09T10:00:05+00:00",
                "total": 3,
                "evidencia": [1, 2, 3],
            }
        ]

    guardar_alertas(conexion, alertas)

    filas = conexion.execute(
            """
            SELECT regla, tecnica, ip, inicio, fin, total, evidencia
            FROM alertas
            ORDER BY id ASC
            """
        ).fetchall()

    assert len(filas) == 1
    assert filas[0] == (
            "enumeracion_web",
            "T1595",
            "10.10.10.20",
            "2026-12-09T10:00:01+00:00",
            "2026-12-09T10:00:05+00:00",
            3,
            "1,2,3",
        )
    conexion.close()

   