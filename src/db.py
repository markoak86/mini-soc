import sqlite3
from pathlib import Path

def connect(ruta = "data/mini-soc.db"):
    return sqlite3.connect(ruta)


def create_table(conexion):
    cursor = conexion.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS eventos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip TEXT,
            timestamp TEXT,
            metodo TEXT,
            ruta TEXT,
            codigo INTEGER,
            bytes INTEGER,
            user_agent TEXT)
            """)
    conexion.commit()

def create_table_alertas(conexion):
    cursor = conexion.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alertas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        regla TEXT NOT NULL,
        tecnica TEXT,
        ip TEXT NOT NULL,
        inicio TEXT,
        fin TEXT,
        total INTEGER,
        evidencia TEXT);
        """)
    conexion.commit()

def insert_eventos(conexion, eventos):
    cursor = conexion.cursor()
    for evento in eventos:
        cursor.execute("""
            INSERT INTO eventos(ip, timestamp, metodo, ruta, codigo, bytes, user_agent)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                evento["ip"],
                evento["timestamp"],
                evento["metodo"],
                evento["ruta"],
                evento["codigo"],
                evento["bytes"],
                evento["user_agent"]
            ),)
    conexion.commit()

def guardar_alertas(conexion, alertas):
    cursor = conexion.cursor()
    for alerta in alertas:
        evidencia_texto = ",".join(str(evento_id) for evento_id in alerta["evidencia"])
        cursor.execute("""
        INSERT INTO alertas (regla, tecnica, ip, inicio, fin, total, evidencia)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (alerta["regla"],
         alerta["tecnica"],
         alerta["ip"],
         alerta["inicio"],
         alerta["fin"],
         alerta["total"],
         evidencia_texto
         ),)
    conexion.commit()

if __name__ == "__main__":
    from src.parser import parse_file
    BASE_DIR = Path(__file__).resolve().parent.parent
    ruta = str(BASE_DIR / "data/samples/nginx_access_sample.txt")
    eventos, rechazadas = parse_file(ruta)
    

    conexion = sqlite3.connect(":memory:")
    connect(":memory:")
    conexion = connect(":memory:")
    create_table(conexion)
    create_table_alertas(conexion)
    insert_eventos(conexion, eventos)

    total = conexion.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
    print(f"Insertados: {total} | Rechazadas: {rechazadas}")
    conexion.close()