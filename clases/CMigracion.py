"""Migración ETL de PostgreSQL universidad a MongoDB universidad.

Dependencias: pip install psycopg2-binary pymongo python-dotenv
Configuración mediante variables de entorno: PGHOST, PGPORT, PGDATABASE,
PGUSER, PGPASSWORD, MONGO_URI, MONGO_DATABASE, MIGRATION_BATCH_SIZE.
"""
import os
from datetime import date, datetime, time, timezone
from decimal import Decimal
from uuid import UUID

import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient, ReplaceOne
from bson.decimal128 import Decimal128
from dotenv import load_dotenv


class Migracion:
    TABLAS_SIMPLES = {
        "materias": "c_materia",
        "periodos": "c_periodo",
        "grupos": "id_grupo",
    }
    ROLES = {
        "estudiantes": "no_matricula",
        "docentes": "no_docente",
        "trabajadores": "no_trabajador",
    }

    def __init__(self, tamano_lote=None):
        load_dotenv()
        self.tamano_lote = int(tamano_lote or os.getenv("MIGRATION_BATCH_SIZE", "1000"))
        if self.tamano_lote < 1:
            raise ValueError("El tamaño de lote debe ser positivo")
        self.postgres = None
        self.mongo_cliente = None
        self.mongo = None
        self.base_postgres = os.getenv("PGDATABASE", "universidad")
        self.base_mongo = os.getenv("MONGO_DATABASE", "universidad")

    def f_conectar_postgres(self):
        self.postgres = psycopg2.connect(
            host=os.getenv("PGHOST", "localhost"),
            port=int(os.getenv("PGPORT", "5432")),
            dbname=self.base_postgres,
            user=os.environ["PGUSER"],
            password=os.environ["PGPASSWORD"],
        )
        self.postgres.set_session(readonly=True, autocommit=False)
        print(f"PostgreSQL conectado: {self.base_postgres}")

    def f_conectar_mongo(self):
        self.mongo_cliente = MongoClient(
            os.getenv("MONGO_URI", "mongodb://localhost:27017/?authSource=admin"),
            serverSelectionTimeoutMS=5000,
        )
        self.mongo_cliente.admin.command("ping")
        self.mongo = self.mongo_cliente[self.base_mongo]
        print(f"MongoDB conectado: {self.base_mongo}")

    def f_cerrar_conexiones(self):
        if self.postgres is not None:
            self.postgres.close()
            self.postgres = None
        if self.mongo_cliente is not None:
            self.mongo_cliente.close()
            self.mongo_cliente = None
            self.mongo = None

    def f_convertir_valor(self, valor):
        if isinstance(valor, Decimal):
            return Decimal128(valor)
        if isinstance(valor, UUID):
            return str(valor)
        if isinstance(valor, date) and not isinstance(valor, datetime):
            return datetime.combine(valor, time.min, tzinfo=timezone.utc)
        if isinstance(valor, dict):
            return {str(k): self.f_convertir_valor(v) for k, v in valor.items()}
        if isinstance(valor, (list, tuple)):
            return [self.f_convertir_valor(v) for v in valor]
        if isinstance(valor, memoryview):
            return bytes(valor)
        return valor

    def f_convertir_documento(self, fila, clave_primaria):
        doc = self.f_convertir_valor(dict(fila))
        clave = doc.pop(clave_primaria)
        if clave is None:
            raise ValueError(f"Clave primaria nula: {clave_primaria}")
        return {"_id": clave, **doc}

    def f_leer_lotes(self, consulta, parametros=None):
        """Cursor servidor: no carga el conjunto completo en RAM."""
        if self.postgres is None:
            raise RuntimeError("Conectar primero con PostgreSQL")
        # Nombre único por invocación; el cursor se cierra antes de abrir otro.
        with self.postgres.cursor(name="cursor_migracion", cursor_factory=RealDictCursor) as cursor:
            cursor.itersize = self.tamano_lote
            cursor.execute(consulta, parametros)
            while True:
                filas = cursor.fetchmany(self.tamano_lote)
                if not filas:
                    break
                yield filas

    def f_guardar_lote(self, coleccion, documentos):
        if not documentos:
            return
        operaciones = [ReplaceOne({"_id": doc["_id"]}, doc, upsert=True)
                       for doc in documentos]
        self.mongo[coleccion].bulk_write(operaciones, ordered=False)

    def f_migrar_consulta(self, coleccion, consulta, transformar):
        total = 0
        for filas in self.f_leer_lotes(consulta):
            documentos = [transformar(fila) for fila in filas]
            self.f_guardar_lote(coleccion, documentos)
            total += len(documentos)
            print(f"{coleccion}: {total:,} registros procesados", end="\r", flush=True)
        print(f"{coleccion}: {total:,} registros procesados")
        return total

    def f_migrar_tabla(self, tabla, clave_primaria):
        if tabla not in self.TABLAS_SIMPLES or self.TABLAS_SIMPLES[tabla] != clave_primaria:
            raise ValueError("Tabla o clave no autorizada en esta migración")
        consulta = sql.SQL("SELECT * FROM {}.{}").format(
            sql.Identifier("public"), sql.Identifier(tabla))
        return self.f_migrar_consulta(
            tabla, consulta,
            lambda fila: self.f_convertir_documento(fila, clave_primaria))

    def f_migrar_personas_rol(self, rol):
        if rol not in self.ROLES:
            raise ValueError("Rol no reconocido")
        clave = self.ROLES[rol]
        consulta = sql.SQL("""
            SELECT r.*, row_to_json(p) AS datos_persona,
                   row_to_json(d) AS datos_direccion
            FROM public.{} AS r
            JOIN public.personas AS p ON p.rfc = r.rfc
            LEFT JOIN public.direcciones AS d ON d.rfc = p.rfc
        """).format(sql.Identifier(rol))

        def transformar(fila):
            fila = dict(fila)
            persona = fila.pop("datos_persona")
            direccion = fila.pop("datos_direccion")
            documento = self.f_convertir_documento(fila, clave)
            documento["persona"] = self.f_convertir_valor(persona)
            documento["direccion"] = self.f_convertir_valor(direccion)
            return documento

        return self.f_migrar_consulta(rol, consulta, transformar)

    def f_migrar_carreras(self):
        consulta = """
            SELECT c.*,
                COALESCE((
                    SELECT json_agg(row_to_json(cm) ORDER BY cm.c_materia)
                    FROM public.carreras_materias AS cm
                    WHERE cm.c_carrera = c.c_carrera
                ), '[]'::json) AS plan_estudios
            FROM public.carreras AS c
        """
        return self.f_migrar_consulta(
            "carreras", consulta,
            lambda fila: self.f_convertir_documento(fila, "c_carrera"))

    def f_migrar_inscripciones(self):
        consulta = """
            SELECT i.*, h.calificacion
            FROM public.inscripciones AS i
            LEFT JOIN public.historial AS h
                ON h.id_inscripcion = i.id_inscripcion
        """
        return self.f_migrar_consulta(
            "inscripciones", consulta,
            lambda fila: self.f_convertir_documento(fila, "id_inscripcion"))

    def f_validar_migracion(self):
        """Compara conteos; no demuestra por sí sola equivalencia de contenido."""
        origen = {
            "estudiantes": "estudiantes", "docentes": "docentes",
            "trabajadores": "trabajadores", "carreras": "carreras",
            "materias": "materias", "periodos": "periodos",
            "grupos": "grupos", "inscripciones": "inscripciones",
        }
        resultados = []
        with self.postgres.cursor() as cursor:
            for coleccion, tabla in origen.items():
                cursor.execute(sql.SQL("SELECT COUNT(*) FROM public.{}").format(
                    sql.Identifier(tabla)))
                pg_total = cursor.fetchone()[0]
                mongo_total = self.mongo[coleccion].count_documents({})
                resultados.append((coleccion, pg_total, mongo_total, pg_total == mongo_total))
        for nombre, pg, mg, coincide in resultados:
            print(f"{nombre:16} PostgreSQL={pg:>9,} MongoDB={mg:>9,} "
                  f"{'OK' if coincide else 'REVISAR'}")
        return resultados

    def f_migrar_universidad(self, incluir_inscripciones=False):
        """Primero colecciones pequeñas; inscripciones sólo con autorización explícita."""
        if self.postgres is None or self.mongo is None:
            raise RuntimeError("Conectar a PostgreSQL y MongoDB antes de migrar")
        self.f_migrar_tabla("materias", "c_materia")
        self.f_migrar_tabla("periodos", "c_periodo")
        self.f_migrar_carreras()
        for rol in self.ROLES:
            self.f_migrar_personas_rol(rol)
        self.f_migrar_tabla("grupos", "id_grupo")
        if incluir_inscripciones:
            self.f_migrar_inscripciones()
        else:
            print("Inscripciones omitidas: ejecutar aparte tras validar el piloto")
