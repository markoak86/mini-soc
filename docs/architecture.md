# Arquitectura

```mermaid
flowchart LR
    K[Kali: ataque] --> N[nginx en Docker]
    N --> L[access.log]
    L --> P[parser.py]
    P --> D[(SQLite)]
    D --> R[reglas: pendiente]
```

## Componentes
- **parser.py:** convierte cada línea del log en un diccionario. Las líneas rotas devuelven `None`.
- **db.py:** guarda los eventos en SQLite con consultas parametrizadas.
- **Tests:** pytest con una muestra real del log y una base en memoria.