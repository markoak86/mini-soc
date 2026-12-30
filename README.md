# mini-soc
Pipeline de ingesta, normalización, detección y triaje de alertas de seguridad en Python, SQLite, Docker e IA para entornos SOC.

## Estado del proyecto

| Componente | Estado |
|---|---|
| Laboratorio (Kali + Ubuntu Server + Docker) | Hecho |
| Ataque 1: Enumeración Web (`gobuster` / ráfaga) | Hecho |
| Parser de `access.log` (`src/parser.py`) | Hecho |
| Almacenamiento de eventos en SQLite (`src/db.py`) | Hecho |
| Reglas de detección con ventana y cooldown (`src/rules.py`) | Hecho |
| Persistencia de alertas y trazabilidad (`evidencia`) | Hecho |
| Orquestación CLI (`src/main.py`) y validación Ubuntu | Hecho |
| Ataque 2: Fureza bruta SSH | Pendiente |
| Reglas de detección de ataque 2 | Pendiente |
| Triaje con IA | Pendiente |

## Última validación (Ubuntu `servidorlinux` + Nginx en Docker)
- **Fuente:** `logs/nginx/access.log` (montado desde contenedor Docker)
- **Base de auditoría:** `data/ubuntu_docker.db` (fuera de Git)
- **Resultado:** `4.620` eventos insertados, `1` línea rechazada, `2` alertas emitidas (`10.10.10.20`: `total=5` y `total=1535`, IDs `3075–4609`)

## Ejecución rápida
```bash
pytest -v
PYTHONPATH=. python -c 'from src.main import main; main(ruta_log="logs/nginx/access.log", ruta_db="data/ubuntu_docker.db")'

