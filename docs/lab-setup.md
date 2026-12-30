# Configuración del laboratorio
> Todos los ataques se harán en un entorno propio y aislado en maquinas virtuales propias.

## Esquema

| Máquina | Rol | IP (labnet) |  Adaptadores |
|---|---|---|---| 
| Ubuntu Server | Objetivo |10.10.10.10 | NAT + Red interna |
| Kali Linux | Atacante | 10.10.10.20 | Red interna |

## Red
- Red Interna de VirtualBox: labnet.
- Sin salida a internet en la red del lab.

## Pasos Realizados

### 30/11/2026 - Configuración de la red
- Adaptadores Configurados segun la tabla.
- IP fija en Ubuntu con netplan y verificación con ip a.
- IP fija en Kali con nmcli y verificación con ip a.
- Verificación de conexión con ping de Kali a Ubuntu correcto.
- Snapshot "red OK" creado en ambas máquinas.

### Verificación de red
![ip de Ubuntu Server](images/ip_a_ubuntu_server.png)

![ip de Kali Linux](images/ip_a_kali_linux.png)

![ping de Kali a Ubuntu Server](images/ping_kali_to_ubuntu.png)

### 02/12/2026 - Docker y contenedor nginx
- Docker instalado en Ubuntu Server desde el repositorio oficial.
- Verificación con 'Docker run hello-world'.
- Contenedor 'lab-web' (nginx 1.27) definido en `lab/docker-compose.yml`.
- Puerto publicado solo en la IP del lab: '10.10.10.10:8080'.
- Volumen 'logs/nginx' para acceder a los logs desde la máquina virtual.
- Verificación con 'curl' desde la propia máquina virtual.

![Docker hello-world](images/docker_run_hello_world.png)

![Contenedor nginx activo](images/docker_ps_nginx.png)

### 09/12/2026 - Preparación de Kali y primer ataque

- Instalación de `gobuster` y `dirb` en Kali con el adaptador NAT temporal.
- Adaptador NAT desactivado despues para dejar el laboratorio aislado en `labnet`.
- Snapshot "gobuster instalado" en Kali.
- Realización del primer ataque (enumeración web) con gobuster ejecutado desde la terminal.
- Detalle del ataque y su rastro en access.log

![Ataque gobuster-kali](images/ataque-gobuster.png)

![Registro ataque emumeracion-web](images/ataque1-access-log.png)

### 15/12/2026 - Creación de entorno virtual (`.venv`), configuración de `pytest` y creación de parser de logs HTTP (`src/parser.py`) y pruebas con `pytest`.

- Creación y activación del entorno virtual en `.venv` para mantener aisladas las dependencias del proyecto.
- Configuración de `pytest` y validación del entorno mediante `test/test_smoke.py`.
- Implementación en `src/parser.py` de `parser_line(line)` utilizando expresiones regulares compiladas(`re.compile`).
- Normalización de tipos de datos en la salida del parser: conversión de `codigo` a `int` y de `bytes` a `int`.
- Creación y ejecución de pruebas en `test/test_parser.py` para validar líneas HTTP normales(`LINEA_OK`), texto mal formado (`test_liena_rota`) y tráfico TLS (`LINEA_TLS`), pasando todos los cuatro test.

![Pytest-ok](images/pytest_ok.png)

### 17/12/2026 - Almacenamiento en SQLite

- Creación de las funciones `connect()`(preparada para usar `data/mini-soc.db` por defecto o `:memory:`en pruebas), `create_table()`para crear la tabla `eventos` e `insert_eventos()` con consultas parametrizadas (`?`), nunca pegando texto en el SQL, para guardar los eventos parseados en la tabla `eventos`.
- Test con una base en memoria (`:memory:`) usando la muestra real del log.
- Todos los test pasan con `pytest -v`.

![pytest en verde](images/pytest_parser_db.png)

### 22/12/2026 - Regla de detección de enumeración web (`regla_deteccion_enumeracion_web`) y cooldown

- Implementación de `regla_deteccion_enumeracion_web` en `src/rules.py` consultando eventos `404` ordenados por `ip, timestamp ASC`.
- Ventana deslizante con `collections.deque` y `timedelta` (umbral de 5 errores `404` en 10 segundos), expulsando por la izquierda (`popleft()`) los eventos caducados y deteniendo el bucle con `break`.
- Incorporación de *cooldown* por IP (`ultima_alerta`, 30 segundos por defecto) para emitir una sola alerta por ráfaga y evitar ruido.
- Validación con `pytest -v` sobre bases SQLite en memoria (`:memory:`), incluyendo `test_una_alerta_por_rafaga` y `test_cinco_404_separados_20s_no_alertan`.

![pytest con reglas y cooldown](images/test_unica_alerta_por_rafaga_y_404_lento_ok.png)

### 23/12/2026 - Almacenamiento de alertas en SQLite

- Modificación de formato de alerta de `regla_deteccion_enumeracion_web` de `str` a `dict`.
- Creacion de `create_table_alertas` y `guardar_alertas` con consultas parametrizadas.
- Serialización de `evidencia`(lista de IDs) a texto sepado por comas (`CSV`) para poder guardarlo en SQLite.
- Todos los test en `pytest`pasan en verde.

![pytest con insercion de alertas](images/test_guardar_alertas_ok.png)

### 30/12/2026 - Orquestación en `src/main.py`
- Creación de `src/main.py` como punto de entrada del pipeline: lectura del log, inserción en SQLite, ejecución de `regla_deteccion_enumeracion_web` y persistencia de alertas.
- Parametrización de rutas de log y base de datos para poder ejecutar tanto muestras como logs reales o bases aisladas de auditoría.

### Validación en Ubuntu - Pipeline con log real de Docker (fuerza bruta / enumeración)
- Sincronización del repositorio desde GitHub hacia la VM `servidorlinux` (Ubuntu) con `.venv` (Python 3.14.4) y `pytest` 9.2.0.
- Instalación del cliente CLI `sqlite3` en Ubuntu para auditar tablas directamente desde terminal.
- Ejecución de `main()` sobre `logs/nginx/access.log` (montado desde Docker, con tráfico real de ataque/ráfaga) generando `data/ubuntu_docker.db` (fuera de control de versiones).
- Resultados obtenidos: **4.620 eventos** insertados, **1 línea rechazada** y **2 alertas** emitidas para `10.10.10.20`:
  - Alerta 1: `total=5` (`2026-12-04T13:58:33+00:00` – `2026-12-04T13:58:33+00:00`).
  - Alerta 2: `total=1535` (`2026-12-04T13:58:53+00:00` – `2026-12-04T13:59:03+00:00`), con `evidencia` coherente en el rango de IDs `3075`–`4609` (`4609 - 3075 + 1 = 1535`).

  ![main_sobre_access_log](images/main_sobre_acces.log_ok.png)

  ![consulta_tabla_alertas](images/consulta_alertas_ok.png)

  |[consulta_tabla_eventos](images/consulta_eventos_ok.png)

## Problemas encontrados
- PROBLEMA: Dirección IP de Kali mal configurado por error en la configuración, dando a ambas máquinas misma IP.
- SOLUCIÓN: Revertir la configuración de la IP de Kali con nmcli, dando a Kali la dirección IP correcta.

- PROBLEMA: El grupo `docker` no existía y apt no encontraba los paquetes.
- SOLUCIÓN: Faltaba `sudo apt update` tras añadir el repositorio y no estaba instalado `docker-ce`. Orden correcto: repositorio, `apt update`, `apt install`.

- PROBLEMA: `apt`blockeado (`lock-frontend`).
- SOLUCIÓN: Esperar a que terminaran las actualizaciones automáticas de Ubuntu, sin forzar el bloquéo.

- PROBLEMA: Error al escribir el repositorio(`dev` en lugar de `deb`).
- SOLUCIÓN: Corregir la sintaxis de la línea y comprobar el archivo con `cat /etc/apt/sources.list.d/docker.list`.

- PROBLEMA: `gobuster: command not found` en Kali
- SOLUCIÓN: La herramienta no venía instalada en Kali, asique se activo un adaptador NAT temporal y se instaló con `apt`.

- PROBLEMA: Kali sin internet al activar el NAT (`IP configuration could not be reserved`).
- SOLUCIÓN: La conexión IP fija estaba asociada a la interfaz equivocada. Se enlazó cada conexión con la interfaz correcta con `nmcli`: `eth0` para `labnet` y `eth1`para NAT.

- PROBLEMA: Kali vuelve al login tras iniciar sesión.
- ESTADO: Pendiente de resolver. Se ha continuado trabajando desde la terminal.
- ESTADO ACTUALIZADO: Resuelto.
- CAUSA: `ssh-agent`no arrancaba (`OpenSSL version mismatch`en `~/xsession-errors`) por una actualización parcial de una maquina Kali antigua.
- SOLUCIÓN: Desactivar `ssh-agent` en `Xsession.options`y planificar una actualización total.

- PROBLEMA: `pytest`no se reconocía porque el entorno virtual no estaba activado.
- SOLUCIÓN: Activar entorno virtual con `.env\Scripts\Activate.ps1`.

- PROBLEMA: Al realizar `pytest`, fallo en `tests/test_parser.py` por un error de sintaxis con los corchetes.
- SOLUCIÓN: Corrección de la sintaxis de `tests/test_parser.py`. 

- PROBLEMA: `ModuleNotFoundError: No module named 'src'`: ocurría al ejecutar directamente la ruta del archivo (`python ...\src\db.py`) en vez de hacerlo como módulo desde la raíz del proyecto.
- SOLUCIÓN: ejecutar `py -m src.db` desde la raíz del proyecto (manteniendo `src/__init__.py`).

- PROBLEMA:`AttributeError: 'builtin_function_or_method' object has no attribute 'execute'`: se debía a haber escrito `conexion.cursor` sin paréntesis.
- SOLUCIÓN: cambiarlo a `conexion.cursor()` para obtener el objeto cursor real.

- PROBLEMA: `sqlite3.ProgrammingError: Incorrect number of bindings supplied`: el `INSERT` incluía `id` (8 columnas) pero solo se pasaban 7 valores en la tupla.
- SOLUCIÓN: quitar `id` de la lista de columnas del `INSERT` para que SQLite lo autogenere y coincidan las 7 columnas con los 7 valores.

- PROBLEMA: `TypeError: object of type 'int' has no len()`: en el `print` final se usó `len(rechazadas)` cuando `rechazadas` ya es un entero (`int`).
- SOLUCIÓN: mostrar `{rechazadas}` directamente.

- PROBLEMA: Test inicial desconectado (`NameError` / `TypeError`) y aserciones asumiendo alertas como `dict` en vez de `str`.
- SOLUCIÓN: Conectar las pruebas a SQLite en memoria con `connect(":memory:")`, `create_table()` e `insert_eventos()`, y validar el contenido real de las alertas.

- PROBLEMA: `KeyError` al insertar eventos de prueba en SQLite.
- SOLUCIÓN: Incluir las 7 columnas requeridas por `insert_eventos` (`ip`, `timestamp`, `metodo`, `ruta`, `codigo`, `bytes`, `user_agent`).

- PROBLEMA: `sqlite3.OperationalError: no such table: eventos` en pruebas aisladas.
- SOLUCIÓN: Llamar siempre a `create_table(conexion)` antes de insertar registros en la conexión `:memory:`.

- PROBLEMA: Error de sintaxis por paréntesis sin cerrar al construir `datetime` con zona horaria.
- SOLUCIÓN: Añadir la coma faltante antes de `tzinfo=timezone.utc`.

- PROBLEMA: `TypeError` al evaluar `len(alertas)` en un borrador de la regla.
- SOLUCIÓN: Añadir `return alertas` al final de `regla_deteccion_enumeracion_web`.

- PROBLEMA: `AssertionError: assert 4 == 1` en `test_una_alerta_por_rafaga` por exceso de alertas en una ráfaga.
- SOLUCIÓN: Añadir control de *cooldown* por IP (`ultima_alerta`) para suprimir avisos repetidos dentro de la ventana de enfriamiento.

- PROBLEMA: `TypeError` en `cola.append(id_evento, timestamp_iso)`.
- SOLUCIÓN: Pasar una sola tupla usando paréntesis dobles: `cola.append((id_evento, timestamp_iso))`.

- PROBLEMA: `evidencia` se vaciaba en cada vuelta del `for` o mezclaba IDs de otras IPs y eventos ya expulsados de la ventana.
- SOLUCIÓN: Construir `evidencia` justo dentro de `if puede_alertar:` recorriendo únicamente los elementos actuales de `cola`.

- PROBLEMA: El parámetro `umbral` de la firma se ignoraba por una reasignación fija (`umbral = 5`) dentro de la función.
- SOLUCIÓN: Eliminar la reasignación interna para respetar el valor recibido por parámetro.

- PROBLEMA: `inicio` y `fin` guardaban objetos `datetime` en lugar de texto ISO-8601.
- SOLUCIÓN: Convertirlos con `.isoformat()` antes de construir el diccionario de la alerta.

- PROBLEMA: Fallo en `guardar_alertas` por falta de la columna `tecnica` en `create_table_alertas` y errata `total` en el `INSERT`.
- SOLUCIÓN: Añadir `tecnica TEXT` al esquema de la tabla `alertas` y corregir `total` por `total`.

- PROBLEMA: `AssertionError: assert '10.10.10.20' in {'regla': ...}` en `test_una_alerta_por_rafaga`.
- SOLUCIÓN: Adaptar la aserción al nuevo contrato `dict`, comprobando `alertas[0]["ip"] == "10.10.10.20"` (en lugar de buscar el string con `in` sobre las claves del diccionario).

- PROBLEMA: `FileNotFoundError` al importar `src.main` o recolectar tests en Ubuntu (`C:/proyectos/mini-soc/data/samples/nginx_access_sample.txt`).
- SOLUCIÓN: Encapsular la ejecución de prueba de `src/parser.py` bajo `if __name__ == "__main__":` y resolver rutas relativas con `pathlib`.

- PROBLEMA: `FileNotFoundError` en Windows tras editar tests por la ruta `data/samples/nginx/_access_sample.txt`.
- SOLUCIÓN: Corregir la ruta al archivo real `data/samples/nginx_access_sample.txt` y sincronizar los cambios vía Git.

- PROBLEMA: `AssertionError: assert 0 == 1` en `test_una_alerta_por_rafaga`.
- SOLUCIÓN: Insertar los eventos parseados en la conexión `:memory:` antes de llamar a `regla_deteccion_enumeracion_web(conexion)`.

- PROBLEMA: No se podía auditar la base SQLite por consola en Ubuntu por falta del binario CLI.
- SOLUCIÓN: Instalar `sqlite3` en el host Linux (`sudo apt update && sudo apt install -y sqlite3`).

- PROBLEMA: La columna `evidencia` no aparecía en la primera consulta SQLite (`SELECT id, ip, total, inicio, fin evidencia ...`).
- SOLUCIÓN: Añadir la coma faltante (`fin, evidencia`) para que SQLite no interpretara `evidencia` como alias de `fin`.

## Qué he aprendido
- Configuración estática de IP en servidores Ubuntu mediante archivos YAML ubicados en /etc/netplan y utilizando el nombre de la interfaz.
- Configuración estática de IP en Kali mediante el comando "nmcli" y utilizando el nombre de la conexión.

- DOCKER: La imagen es la plantilla, el contenedor es la imagen en ejecución y Compose describe los contenedores en un archivo.
- Publicar el puerto en la IP del lab (`10.10.10.10:8080`) limita el acceso a esa red.

- Hay que verificar siempre lo descargado (`file`, `head`) antes de confiar en ello e instalarlo.
- No hay que desactivar las firmas GPG para saltarse un error porque protegen la cadena de suministro.
- En VirtualBox las conexiones conviene enlazarlas con la interfaz correcta.
- En VirtualBox las snapshots permiten probar y equivocarse con poco riesgo.
- Cuando se produce un bucle en el login de sesión, el primer paso es, mirar `~/.xsessions-errors`
- Instalar un paquete suelto en un sistema desactualizado puede dejarlo inconsistente.

- La creación de un entorno virtual permite aislar todas las librerías de python utilizadas en el proyecto y que no afectes al resto del entorno.
- La utilización del parser para normalizar los archivos de log y poder analizarlos de forma automatizada con `pytest`.

- Una consulta parametrizada evita la inyección SQL, porque los logs no son de fiar.
- Un test con base en memoria no genera archivos y es rapido, ya que la base de datos vive en la RAM y se pierde al terminar.
- Si un test falla, puede ser porque le código está mal, o porque el test está mal.
- Es mejor ir añadiendo el patron `regex` por pizas e ir probando cada una de ellas.

- Una alerta por evento es mal diseño: satura la cola y genera fatiga de analista; conviene agrupar por episodio con ventana deslizante y *cooldown* por IP.
- La evidencia verificable es la salida reproducible de `pytest -v` sobre casos positivos, negativos y de deduplicación, vinculada al código y a la consulta SQL ejecutada.
- En una `deque` ordenada cronológicamente, `break` al encontrar `antiguedad <= limite_ventana` evita revisar el resto de la cola y `popleft()` solo limpia lo que ya quedó fuera de ventana.
- Separar `len(cola) >= umbral` (¿hay ráfaga?) de `puede_alertar` (¿ya toca avisar?) marca la diferencia entre enviar una alerta en cada evento y solo enviar alertas una vez superado el cooldown.

- En Python, `valor in diccionario` busca en las **claves**, no en los valores; al cambiar el retorno de una función de `str` a `dict`, los tests deben consultar la clave concreta (`alertas[0]["ip"]`).
- SQLite no almacena listas nativas en columnas `TEXT`: para guardar `evidencia` sin perder trazabilidad hace falta serializarla (ej. `"1,2,3"` con `",".join(...)`), dejando anotado que el diseño relacional limpio a futuro sería una tabla intermedia.
- Un test unitario de inserción (`guardar_alertas`) solo valida de verdad si hace `SELECT` sobre la base de datos y comprueba las filas guardadas, no solo la longitud de la lista de entrada.
- Usar un bucle explícito para extraer IDs de una lista de tuplas (`for evento_id, _ in cola:`) es igual de válido y más legible que una comprensión de lista mientras se afianza el patrón.
- Separar `evidencia` por alerta (construyéndola en el momento exacto del disparo) evita errores de *aliasing* y mezcla de eventos entre IPs distintas.

- Ningún módulo de librería (`src/parser.py`, reglas, DB) debe ejecutar E/S ni rutas de prueba al importarse; eso debe ir protegido con `if __name__ == "__main__":`.
- Validar `main()` contra el log real de Docker con el ataque de fuerza bruta confirmó que el pipeline absorbe miles de eventos con pérdidas mínimas y agrupa la ráfaga sin duplicar alertas en bucle.
- Mantener una única máquina como fuente de edición y sincronizar por Git evita pisar correcciones entre Windows y Linux.
- Serializar 1.535 IDs en `evidencia` sirve para auditoría forense en laboratorio, aunque en producción conviene evaluar un resumen más compacto (rango + muestra/conteo).