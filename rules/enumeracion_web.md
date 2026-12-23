# Regla: Detección de enumeración web (ráfaga de 404)

## Objetivo
Detectar posibles escaneos o enumeraciones de rutas web cuando una misma IP de origen acumula al menos **5 respuestas HTTP `404`** dentro de una **ventana deslizante de 10 segundos**, evitando el ruido de alertas repetidas mediante un *cooldown* por IP.

## Lógica de detección
- **Consulta SQL:** selecciona `(ip, timestamp)` de la tabla `eventos` filtrando `codigo = 404` y ordenando por `ip, timestamp ASC`.
- **Estructura de ventana:** diccionario `ventana` (`ip -> collections.deque` de objetos `datetime` parseados desde ISO-8601).
- **Ventana deslizante (`timedelta`):**
  1. Se añade el `timestamp` actual a la `deque` de la `ip`.
  2. En un bucle `while cola`, se calcula `antiguedad = timestamp_iso - cola[0]`.
  3. Si `antiguedad <= timedelta(seconds=limite_tiempo_segundos)` (por defecto, 10 s), se ejecuta `break` y se sale de bucle; en caso contrario, se expulsa el evento más antiguo con `popleft()`.
- **Umbral y *cooldown* (`ultima_alerta`):**
  - El disparo exige dos condiciones: `len(cola) >= umbral` (por defecto, 5) y `puede_alertar` (`ip not in ultima_alerta` o `(timestamp_iso - ultima_alerta[ip]) >= timedelta(seconds=cool_down_segundos)`, por defecto 30 s).
  - Cuando se emite la alerta, se registra `ultima_alerta[ip] = timestamp_iso` para suprimir duplicados dentro de la misma ráfaga.

## Mapeo MITRE ATT&CK
- **Táctica:** Reconnaissance / Discovery (según el alcance del sondeo).
- **Técnica:** **T1595** (*Active Scanning*), aplicable a reconocimiento activo y enumeración de rutas/endpoints HTTP.

## Ataque y pruebas que la validan
- **Caso de deduplicación (`test_una_alerta_por_rafaga`):** verifica que una ráfaga sostenida de `404` sobre `nginx_access_sample.txt` (o un lote equivalente) genera una sola alerta gracias al *cooldown*.
- **Caso de ventana negativa (`test_cinco_404_separados_20s_no_alertan`):** inserta 5 eventos `404` de la misma IP espaciados 20 segundos y confirma que no se dispara alerta.
- **Suite completa:** validada con `pytest -v` sobre bases SQLite en memoria (`:memory:`).

## Limitaciones y vías de evasión
- **Atacante lento (*low-and-slow*):** espaciar las peticiones por encima de la ventana de 10 segundos evita alcanzar el umbral de 5 eventos.
- **Cambio o rotación de IP:** distribuir el escaneo entre múltiples IPs (proxies, NAT, botnet) diluye el conteo individual y el *cooldown* por IP.
- **`User-Agent` falsificable:** es un campo controlado por el cliente; no debe emplearse como criterio de confianza ni para excluir tráfico.