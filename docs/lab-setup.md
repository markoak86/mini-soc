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