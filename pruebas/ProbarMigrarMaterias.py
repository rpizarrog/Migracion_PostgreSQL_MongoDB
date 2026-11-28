from pprint import pprint
from clases.CMigracion import Migracion


def main():
    migracion = Migracion()

    try:
        # 1. Conectar a PostgreSQL y MongoDB
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # 2. Contar materias en PostgreSQL
        with migracion.postgres.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM public.materias"
            )
            total_pg = cursor.fetchone()[0]

        print(f"Materias PostgreSQL: {total_pg:,}")

        # 3. Ejecutar migración
        total_migrados = migracion.f_migrar_tabla(
            "materias",
            "c_materia"
        )

        # 4. Contar documentos en MongoDB
        coleccion = migracion.mongo["materias"]

        total_mongo = coleccion.count_documents({})

        print("\nRESULTADOS DE MIGRACION")
        print(f"Materias PostgreSQL: {total_pg:,}")
        print(f"Materias procesadas: {total_migrados:,}")
        print(f"Materias MongoDB: {total_mongo:,}")

        # 5. Validar cantidades
        if total_pg == total_migrados == total_mongo:
            print("MIGRACION MATERIAS: CORRECTA")
        else:
            print("MIGRACION MATERIAS: REVISAR")

        # 6. Mostrar un documento migrado
        documento = coleccion.find_one()

        if documento:
            print("\nEJEMPLO DE MATERIA MIGRADA:")
            pprint(documento)

            print("\nVALIDACIONES:")
            print("Tiene _id:", "_id" in documento)

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    main()