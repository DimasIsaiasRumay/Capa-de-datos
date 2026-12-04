# capa-datos-produccion

Capa analítica separada del ERP **SET IN** para datos de producción y RR.HH. (Fase 1).

El objetivo del proyecto es centralizar, validar y modelar datos operativos en una base PostgreSQL (Supabase) mediante **dbt**, separando la ingesta cruda de las transformaciones analíticas y manteniendo datos reales y credenciales fuera del control de versiones.

---

## Arquitectura

El flujo de datos sigue una arquitectura por capas:

1. **Ingesta (`crudos`)**: carga de registros sin alterar en PostgreSQL, agregando metadatos de trazabilidad (`lote_id`, `extraido_en`, `fuente`, `huella`).
2. **Staging (`dbt/models/staging`)**: limpieza, tipado, normalización y validación inicial de calidad sobre las fuentes crudas (materializado como `table`).
3. **Intermediate (`dbt/models/intermediate`)**: lógica de negocio intermedia y cruces entre fuentes (materializado como `view`).
4. **Marts (`dbt/models/marts`)**: tablas finales listas para consumo analítico y tableros (materializado como `table`).

---

## Stack técnico

- **Python 3.11+** gestionado con [uv](https://docs.astral.sh/uv/)
- **PostgreSQL** (Supabase, vía Session Pooler)
- **dbt-core** + **dbt-postgres** para transformaciones y tests de datos
- **psycopg** para carga hacia PostgreSQL
- **gspread** para lectura de planillas de Google Sheets
- **python-dotenv** para configuración local

---

## Estructura del repositorio

```text
capa-datos-produccion/
├── dbt/
│   ├── dbt_project.yml
│   ├── models/
│   │   ├── staging/          # Modelos stg_, sources.yml y schema.yml
│   │   ├── intermediate/     # Modelos intermedios
│   │   └── marts/            # Modelos finales para análisis
│   ├── seeds/                # Tablas de referencia estáticas
│   └── tests/                # Tests singulares de calidad
├── sinteticos/
│   ├── generar.py            # Generador reproducible de datos sintéticos
│   └── cargar_crudos.py      # Carga de sintéticos a crudos en Supabase
├── .env.example              # Plantilla de variables de entorno
├── .gitignore
├── pyproject.toml
└── uv.lock
```

> **Nota:** Las carpetas `datos/`, `secretos/` y el archivo `.env` existen solo en local y están excluidos en `.gitignore`.

---

## Configuración inicial

### 1. Instalar dependencias

Requiere [uv](https://docs.astral.sh/uv/) y Python 3.11 o superior.

```powershell
uv sync
```

### 2. Configurar variables de entorno

Copiar la plantilla `.env.example` a `.env` y completar los valores locales:

```powershell
Copy-Item .env.example .env
```

Variables requeridas:

- **Supabase (PostgreSQL):** `SUPABASE_HOST`, `SUPABASE_PORT` (por defecto `5432`), `SUPABASE_USER`, `SUPABASE_PASSWORD`, `SUPABASE_DBNAME`.
- **Google Sheets (solo lectura):** `GOOGLE_CREDENTIALS_PATH` (por defecto `secretos/lector-planillas.json`), `SHEET_PRODUCCION_ID`, `SHEET_PERMISOS_ID`.

### 3. Configurar perfil de dbt

Asegurar que el perfil `capa_datos_produccion` esté configurado en `~/.dbt/profiles.yml` apuntando a tu instancia de Supabase con las mismas credenciales.

---

## Uso rápido (datos sintéticos + dbt)

Para probar el pipeline de punta a punta sin usar datos reales:

1. **Generar datos sintéticos reproducibles** (incluye casos borde para ejercitar tests de calidad):

   ```powershell
   uv run python sinteticos/generar.py
   ```

   Por defecto escribe en `datos/sinteticos/base_de_datos.csv` con `--seed 42`.

2. **Cargar los datos sintéticos en la capa `crudos` de Supabase:**

   ```powershell
   uv run python sinteticos/cargar_crudos.py
   ```

3. **Ejecutar modelos y tests de dbt:**

   ```powershell
   uv run dbt run --project-dir dbt
   uv run dbt test --project-dir dbt
   ```

---

## Seguridad y manejo de datos

- **Nunca** subir datos reales de la empresa (`datos/`, `*.sqlite3`, `*.db`) ni credenciales (`.env`, `secretos/`) al repositorio.
- Los scripts de `sinteticos/` no utilizan información real ni nombres de personas.
