# Migración de PostgreSQL a MongoDB — Universidad

Proyecto académico en **Python** para migrar la base de datos `universidad` desde **PostgreSQL** hacia **MongoDB**, mediante un proceso de extracción, transformación y carga (**ETL**).

**Asignatura:** Tópicos de Bases de Datos · **Unidad 4**  
**Institución:** Instituto Tecnológico de Durango — TecNM

## Objetivo

Transformar información de un modelo relacional a un modelo documental, integrando datos relacionados y procesando grandes volúmenes de registros de manera eficiente.

## Tecnologías

- Python
- PostgreSQL
- MongoDB y MongoDB Shell (`mongosh`)
- `psycopg2-binary`, `pymongo` y `python-dotenv`
- Git y GitHub

## Modelo de migración

Las 12 tablas de origen se reorganizan en 8 colecciones de MongoDB:

| Colección | Tablas de origen | Documentos esperados |
|---|---|---:|
| `estudiantes` | `estudiantes`, `personas`, `direcciones` | 37,200 |
| `docentes` | `docentes`, `personas`, `direcciones` | 400 |
| `trabajadores` | `trabajadores`, `personas`, `direcciones` | 200 |
| `carreras` | `carreras`, `carreras_materias` | 16 |
| `materias` | `materias` | 175 |
| `periodos` | `periodos` | 20 |
| `grupos` | `grupos` | 41,472 |
| `inscripciones` | `inscripciones`, `historial` | 1,086,384 |
| **Total** | | **1,165,867** |

> Las cantidades son las esperadas para el conjunto de datos de la práctica; deben comprobarse con las pruebas de migración.

Los documentos de estudiantes, docentes y trabajadores incorporan información personal y de dirección. Las carreras incluyen su `plan_estudios`. Las inscripciones incorporan la `calificacion` del historial académico. Los grupos conservan sus campos y referencias originales.

## Organización del proyecto

```text
Migracion_PostggresSQL_MongoDB/
├── clases/
│   ├── __init__.py
│   └── CMigracion.py
├── pruebas/
│   ├── __init__.py
│   └── Probar*.py
├── .gitignore
├── requirements.txt
└── README.md
```

Los archivos `.env` y `.venv/` son locales y **no deben subirse a GitHub**.

## Instalación

1. Clonar el repositorio una vez publicado:

   ```bash
   git clone https://github.com/TU_USUARIO/Migracion_PostgreSQL_MongoDB.git
   cd Migracion_PostgreSQL_MongoDB
   ```

2. Crear y activar el entorno virtual en PowerShell:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Instalar las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

4. Crear un archivo `.env` en la raíz del proyecto con los datos de conexión:

   ```dotenv
   PGHOST=localhost
   PGPORT=5432
   PGDATABASE=universidad
   PGUSER=usuario_postgres
   PGPASSWORD=CONTRASENA_DE_EJEMPLO

   MONGO_URI=mongodb://usuario_mongo:CONTRASENA_DE_EJEMPLO@localhost:27017/?authSource=admin
   MONGO_DATABASE=universidad
   MIGRATION_BATCH_SIZE=1000
   ```

   **Nunca publicar credenciales reales.** PostgreSQL y MongoDB deben estar instalados, accesibles y configurados. La base de datos de origen `universidad` debe contener las tablas y registros de la práctica.

## Ejecución

Comprobar conexiones:

```powershell
python -m pruebas.ProbarMigracion
```

Ejecutar la prueba de migración de inscripciones e historial:

```powershell
python -m pruebas.ProbarMigrarInscripciones
```

Las demás pruebas permiten migrar por separado estudiantes, docentes, trabajadores, carreras, materias, periodos y grupos, según los archivos disponibles en `pruebas/`.

## Métodos principales de `Migracion`

| Método | Responsabilidad |
|---|---|
| `f_conectar_postgres()` | Conexión con PostgreSQL |
| `f_conectar_mongo()` | Conexión con MongoDB |
| `f_leer_lotes()` | Lectura progresiva mediante cursor de servidor |
| `f_convertir_documento()` | Transformación de filas a documentos |
| `f_guardar_lote()` | Escritura masiva con `bulk_write()` y `upsert` |
| `f_migrar_tabla()` | Migración de tablas simples |
| `f_migrar_personas_rol()` | Integración de personas, direcciones y roles |
| `f_migrar_carreras()` | Integración de carreras y planes de estudio |
| `f_migrar_inscripciones()` | Integración de inscripciones y calificaciones |
| `f_validar_migracion()` | Comparación de cantidades entre gestores |

### Procesamiento por lotes

El método `f_leer_lotes()` usa un cursor con nombre de PostgreSQL y `fetchmany()` para entregar bloques configurables, normalmente de **1,000 registros**. Los lotes se transforman y guardan en MongoDB sin cargar todos los resultados simultáneamente en la memoria del cliente.

## Consultas de ejemplo en MongoDB Shell

```javascript
use universidad
show collections

// Total de estudiantes
db.estudiantes.countDocuments({})

// Un estudiante
db.estudiantes.findOne()

// Calificaciones de una matrícula de ejemplo
db.inscripciones.find({ no_matricula: "2017100001" })

// Promedio de calificaciones del alumno
db.inscripciones.aggregate([
  { $match: { no_matricula: "2017100001" } },
  { $group: { _id: "$no_matricula", promedio: { $avg: "$calificacion" } } }
])
```

## Validación

La migración se comprueba mediante conteos de registros y documentos, verificación de relaciones entre inscripciones e historial, revisión de campos y consultas en MongoDB. La coincidencia de cantidades **no garantiza por sí sola** la equivalencia completa de los contenidos.

## Conclusiones

La migración de PostgreSQL hacia MongoDB permite estudiar las diferencias entre el modelo relacional y el documental. La integración de tablas relacionadas en colecciones favorece la comprensión de documentos embebidos, identificadores y consultas NoSQL.

El uso de cursores, procesamiento por lotes y operaciones masivas permite trabajar con grandes conjuntos de información, como las inscripciones y calificaciones académicas, fortaleciendo competencias de programación, administración de bases de datos y procesos ETL.

## Nota sobre el uso de inteligencia artificial

La generación de código y las recomendaciones técnicas fueron realizadas con el apoyo de ChatGPT (OpenAI). Su contenido fue revisado, probado y validado por el autor de este documento, quien asume la responsabilidad de su aplicación y resultados.

---

**Práctica académica — Tópicos de Bases de Datos, Unidad 4 · Instituto Tecnológico de Durango — TecNM.**
