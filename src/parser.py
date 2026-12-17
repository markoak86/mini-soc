import re
from datetime import datetime

PATRON = re.compile(
    r'(?P<ip>\S+) '
    r'\S+ \S+ '
    r'\[(?P<fecha>[^\]]+)\] '
    r'"(?P<metodo>[A-Z]+) (?P<ruta>\S+) [^"]*" '
    r'(?P<codigo>\d{3}) '
    r'(?P<bytes>\d+|-) '
    r'"(?P<referer>[^"]*)" '
    r'"(?P<user_agent>[^"]*)"'
)

def parse_line(line):
    m = PATRON.match(line)
    if m is None:
        return None
    datos = m.groupdict()
    datos["codigo"] = int(datos["codigo"])
    datos["bytes"] = 0 if datos["bytes"] == "-" else int(datos["bytes"])
    fecha_date_time = datetime.strptime(datos["fecha"], "%d/%b/%Y:%H:%M:%S %z")
    datos["timestamp"] = fecha_date_time.isoformat()
    return datos

def parse_file(ruta):
    eventos = []
    rechazadas = 0

    with open(ruta, "r", encoding="utf-8", errors="replace") as archivo:
        for linea in archivo:
            linea_limpia = linea.strip()
            if linea_limpia == "":
                continue

            evento = parse_line(linea_limpia)

            if evento is None:
                rechazadas = rechazadas + 1
            else:
                eventos.append(evento)

    return eventos, rechazadas

eventos, rechazadas = parse_file("C:/proyectos/mini-soc/data/samples/nginx_access_sample.txt")
print("Eventos validos", len(eventos))
print("Lineas Rechazadas", rechazadas)

