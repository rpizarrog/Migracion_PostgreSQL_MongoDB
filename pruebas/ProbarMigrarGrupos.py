from pprint import pprint
from clases.CMigracion import Migracion


def main():
    migracion = Migracion()

    try:
        # 1. Conectar a PostgreSQL y MongoDB
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # 2. Contar grupos en PostgreSQL
        with migracion.postgres.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM public.grupos"
            )
            total_pg = cursor.fetchone()[0]

        print(f"Grupos PostgreSQL: {total_pg:,}")

        # 3. Ejecutar migración
        total_migrados = migracion.f_migrar_tabla(
            "grupos",
            "id_grupo"
        )

        # 4. Contar documentos MongoDB
        coleccion = migracion.mongo["grupos"]
        total_mongo = coleccion.count_documents({})

        print("\nRESULTADOS DE MIGRACION")
        print(f"Grupos PostgreSQL: {total_pg:,}")
        print(f"Grupos procesados: {total_migrados:,}")
        print(f"Grupos MongoDB: {total_mongo:,}")

        # 5. Validar cantidades
        if total_pg == total_migrados == total_mongo:
            print("MIGRACION GRUPOS: CORRECTA")
        else:
            print("MIGRACION GRUPOS: REVISAR")

        # 6. Mostrar un documento migrado
        documento = coleccion.find_one()

        if documento:
            print("\nEJEMPLO DE GRUPO MIGRADO:")
            pprint(documento)

            print("\nVALIDACIONES:")
            print("Tiene _id:", "_id" in documento)

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    main()