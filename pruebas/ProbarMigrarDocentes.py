from clases.CMigracion import Migracion


def main():
    migracion = Migracion()

    try:
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # Cantidad de docentes en PostgreSQL
        with migracion.postgres.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM public.docentes")
            total_pg = cursor.fetchone()[0]

        print(f"Docentes PostgreSQL: {total_pg:,}")

        # Migrar docentes, personas y direcciones
        total_migrados = migracion.f_migrar_personas_rol("docentes")

        # Verificar colección MongoDB
        total_mongo = migracion.mongo["docentes"].count_documents({})

        print(f"Procesados: {total_migrados:,}")
        print(f"MongoDB: {total_mongo:,}")

        if total_pg == total_migrados == total_mongo:
            print("MIGRACION DOCENTES: CORRECTA")
        else:
            print("MIGRACION DOCENTES: REVISAR")

        # Mostrar un documento
        documento = migracion.mongo["docentes"].find_one()
        print("\nEJEMPLO DE DOCUMENTO:")
        print(documento)

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    main()