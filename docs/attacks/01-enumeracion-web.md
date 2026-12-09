# Ataque 1: enumeración de directorios web

| Campo | Detalle |
|---|---|
| Origen | Kali (10.10.10.20), por terminal |
| Objetivo | nginx  en 10.10.10.10:8080 |
| Herramienta | gobuster |
| Técnica MITRE ATT&CK | T1595.003 (Active Scanning: Wordlist Scanning) |
| Fecha | 09/12/2026 |

## 1. El ataque

Desde Kali lancé una enumeración de directorios contra el servidor web del lab

`gobuster dir -u http://10.10.10.10:8080 -w /usr/share/wordlists/dirb/common.txt`

![Gobuster en Kali](../images/ataque-gobuster.png)

## 2. El rastro en el servidor

Mientras corría el ataque el log de nginx se llenó de peticiones desde 10.10.10.20.

![Rastro en access.log](../images/ataque1-access-log.png)

## 3. Análisis del log

| Métrica | Valor |
|---|---|
| Peticiones totales | 4621 |
| Respuestas 404 | 4616 |
| Proporción de 404 | 99,9% |
| User agent | gobuster/3.8.2 |
| IP de origen | 10.10.10.20 |

![Conteo y muestra del log](../images/report_gobuster_attack.png)

## 4. Cómo se detectaría

Idea para el pipeline: más de N respuestas 404 de una misma IP en una ventana de X segundos. Limitación: un atacante lento (con pausa entre peticiones) podría evitarla.

## 5. Problemas y soluciones

| Problema | Causa | Solución |
|---|---|---|
| `gobuster command not found` | Kali no traía la herramienta | Instalada con un NAT temporal (detalle en `lab-setup.md`) |
| Sin entrorno grafico en Kali | El escritorio devuelve al loging tras iniciar sesión | Ataque ejecutado desde la terminal |

## 6. Qué aprendí

- Un ataque de enumeración web deja un rastro muy diferente al de un usuario normal, si no, que deja una rafaga de peticiones en muy poco tiempo, todas desde una misma IP de origen y casi todas con un codigo 404.
- Se puede establecer una regla de detección con un umbral, pero un atacante lento podria vulnerarla.
- Para detectar un ataque hay que fijarse en varios aspectos, no solo en uno.