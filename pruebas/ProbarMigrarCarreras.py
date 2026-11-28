from clases.CMigracion import Migracion


def main():
    migracion = Migracion()

    try:
        # 1. Conectar a PostgreSQL y MongoDB
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # 2. Contar carreras y relaciones en PostgreSQL
        with migracion.postgres.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM public.carreras"
            )
            total_carreras_pg = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM public.carreras_materias"
            )
            total_relaciones_pg = cursor.fetchone()[0]

        print(f"Carreras PostgreSQL: {total_carreras_pg:,}")
        print(f"Carreras-materias PostgreSQL: {total_relaciones_pg:,}")

        # 3. Ejecutar migración
        total_migrados = migracion.f_migrar_carreras()

        # 4. Validar documentos MongoDB
        coleccion = migracion.mongo["carreras"]

        total_mongo = coleccion.count_documents({})

        # Contar todos los elementos de plan_estudios
        resultado = list(coleccion.aggregate([
            {"$unwind": "$plan_estudios"},
            {"$count": "total"}
        ]))

        total_materias_mongo = (
            resultado[0]["total"] if resultado else 0
        )

        print("\nRESULTADOS DE MIGRACION")
        print(f"Carreras procesadas: {total_migrados:,}")
        print(f"Carreras MongoDB: {total_mongo:,}")
        print(f"Materias en planes: {total_materias_mongo:,}")

        # 5. Validación
        if (
            total_carreras_pg == total_migrados == total_mongo
            and total_relaciones_pg == total_materias_mongo
        ):
            print("MIGRACION CARRERAS: CORRECTA")
        else:
            print("MIGRACION CARRERAS: REVISAR")

        # 6. Mostrar una carrera y su cantidad de materias
        documento = coleccion.find_one()

        if documento:
            print("\nEJEMPLO DE CARRERA")
            print("Clave:", documento["_id"])
            print("Campos:", list(documento.keys()))
            print(
                "Materias en plan_estudios:",
                len(documento.get("plan_estudios", []))
            )

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    main()