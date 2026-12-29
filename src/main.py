from src.db import connect, create_table, create_table_alertas, insert_eventos, guardar_alertas
from src.parser import parse_file
from src.rules import regla_deteccion_enumeracion_web
from pathlib import Path

def main(ruta_log = "data/samples/nginx_access_sample.txt", ruta_db = "data/mini-soc.db"):

    conexion = connect(ruta_db)
    tabla_eventos = create_table(conexion)
    tabla_alertas = create_table_alertas(conexion)

    eventos, rechazadas = parse_file(ruta_log)
    insertar_eventos = insert_eventos(conexion, eventos)

    alertas = regla_deteccion_enumeracion_web(conexion)
    insertar_alertas = guardar_alertas(conexion, alertas)

    print(f"Eventos: {len(eventos)}\nRechazadas: {rechazadas}\nAlertas: {len(alertas)}")

    cerrar = conexion.close()

if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    main(
        ruta_log=str(base_dir / "data/samples/nginx_access_sample.txt"),
        ruta_db=str(base_dir / "data/mini-soc.db"),
    )