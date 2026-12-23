from datetime import datetime, timedelta
from collections import deque


def regla_deteccion_enumeracion_web(conexion, umbral = 5, limite_tiempo_segundos = 10, cool_down_segundos = 30):
    
    ip404_con_timestamp = conexion.execute("""SELECT id, ip, timestamp FROM eventos WHERE codigo = 404 ORDER BY ip, timestamp ASC;""").fetchall()
    ventana = {}
    ultima_alerta = {}
    alertas = []
  
    
    limite_tiempo_segundos = timedelta(seconds=limite_tiempo_segundos)
    cool_down_segundos = timedelta(seconds=cool_down_segundos)

    for id_evento, ip, timestamp_iso in ip404_con_timestamp:
        timestamp_iso = datetime.fromisoformat(timestamp_iso)
        
        if ip not in ventana:
            ventana[ip] = deque()

        cola = ventana[ip] #value
       
        cola.append((id_evento, timestamp_iso))
        
        
        while cola:
            _, mas_antiguo = cola[0]
            antiguedad = timestamp_iso - mas_antiguo
            if antiguedad <= limite_tiempo_segundos:
                break
            cola.popleft()

        if len(cola) >= umbral:
            puede_alertar = (
                ip not in ultima_alerta or (timestamp_iso - ultima_alerta[ip]) >= cool_down_segundos
            )
            if puede_alertar:
                inicio_iso = cola[0][1].isoformat()
                fin_iso = cola[-1][1].isoformat()
                evidencia = []
                for evento_id, _ in cola:
                    evidencia.append(evento_id)
                alerta = {"regla": "enumeracion_web", "tecnica": "T1595", "ip": ip, "inicio": inicio_iso, "fin": fin_iso, "total": len(cola), "evidencia": evidencia}
                alertas.append(alerta)
                ultima_alerta[ip] = timestamp_iso

    return alertas    
                
       



    