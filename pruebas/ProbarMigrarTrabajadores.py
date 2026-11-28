from clases.CMigracion import Migracion


def main():
    migracion = Migracion()

    try:
        # 1. Conectar a las bases de datos
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # 2. Contar trabajadores en PostgreSQL
        with migracion.postgres.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM public.trabajadores"
            )
            total_pg = cursor.fetchone()[0]

        print(f"Trabajadores PostgreSQL: {total_pg:,}")

        # 3. Migrar trabajadores
        total_migrados = migracion.f_migrar_personas_rol(
            "trabajadores"
        )

        # 4. Contar documentos en MongoDB
        total_mongo = migracion.mongo[
            "trabajadores"
        ].count_documents({})

        print(f"Procesados: {total_migrados:,}")
        print(f"MongoDB: {total_mongo:,}")

        # 5. Validar cantidades
        if total_pg == total_migrados == total_mongo:
            print("MIGRACION TRABAJADORES: CORRECTA")
        else:
            print("MIGRACION TRABAJADORES: REVISAR")

        # 6. Consultar un documento migrado
        documento = migracion.mongo[
            "trabajadores"
        ].find_one()

        print("\nEJEMPLO DE DOCUMENTO:")
        print(documento)

        # 7. Validar estructura
        if documento:
            print("\nVALIDACIONES:")
            print("Tiene _id:", "_id" in documento)
            print("Tiene persona:", "persona" in documento)
            print("Tiene direccion:", "direccion" in documento)

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    main()