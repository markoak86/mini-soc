import re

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
    return datos