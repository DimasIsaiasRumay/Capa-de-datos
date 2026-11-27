# capa-datos-produccion

Capa analítica separada del ERP SET IN para producción y RR.HH. (Fase 1).

## Entorno reproducible

Requiere [uv](https://docs.astral.sh/uv/) y Python 3.11+.

```powershell
uv sync
```

Copiar `.env.example` a `.env` y completar las credenciales locales (`.env` y `secretos/` están ignorados por git).
