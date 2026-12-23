from datetime import datetime, timedelta
from collections import deque


def regla_deteccion_enumeracion_web(conexion, umbral = 10, limite_tiempo_segundos = 10, cool_down_segundos = 30):
    
    ip404_con_timestamp = conexion.execute("""SELECT ip, timestamp FROM eventos WHERE codigo = 404 ORDER BY ip, timestamp ASC;""").fetchall()
    ventana = {}
    ultima_alerta = {}
    alertas = []
    umbral = 5 #eventos 404
    limite_tiempo_segundos = timedelta(seconds=limite_tiempo_segundos)
    cool_down_segundos = timedelta(seconds=cool_down_segundos)

    for ip, timestamp_iso in ip404_con_timestamp:
        timestamp_iso = datetime.fromisoformat(timestamp_iso)
        
        if ip not in ventana:
            ventana[ip] = deque()

        cola = ventana[ip] #value
        cola.append(timestamp_iso)

        
        while cola:
            mas_antiguo = cola[0]
            antiguedad = timestamp_iso - mas_antiguo
            if antiguedad <= limite_tiempo_segundos:
                break
            cola.popleft()

        if len(cola) >= umbral:
            puede_alertar = (
                ip not in ultima_alerta or (timestamp_iso - ultima_alerta[ip]) >= cool_down_segundos
            )
            if puede_alertar:
                mensaje_alerta = (f"[ALERTA 404] IP:{ip}\n eventos: {len(cola)}\n en {limite_tiempo_segundos} segundos")
                alertas.append(mensaje_alerta)
                ultima_alerta[ip] = timestamp_iso

    return alertas    
                
       



    