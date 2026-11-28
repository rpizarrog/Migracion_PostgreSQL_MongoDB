from pprint import pprint
from clases.CMigracion import Migracion


def main():
    migracion = Migracion()

    try:
        # 1. Conectar a PostgreSQL y MongoDB
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # 2. Contar periodos en PostgreSQL
        with migracion.postgres.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM public.periodos"
            )
            total_pg = cursor.fetchone()[0]

        print(f"Periodos PostgreSQL: {total_pg:,}")

        # 3. Ejecutar la migración
        total_migrados = migracion.f_migrar_tabla(
            "periodos",
            "c_periodo"
        )

        # 4. Contar documentos en MongoDB
        coleccion = migracion.mongo["periodos"]
        total_mongo = coleccion.count_documents({})

        print("\nRESULTADOS DE MIGRACION")
        print(f"Periodos PostgreSQL: {total_pg:,}")
        print(f"Periodos procesados: {total_migrados:,}")
        print(f"Periodos MongoDB: {total_mongo:,}")

        # 5. Validar cantidades
        if total_pg == total_migrados == total_mongo:
            print("MIGRACION PERIODOS: CORRECTA")
        else:
            print("MIGRACION PERIODOS: REVISAR")

        # 6. Mostrar un documento migrado
        documento = coleccion.find_one()

        if documento:
            print("\nEJEMPLO DE PERIODO MIGRADO:")
            pprint(documento)

            print("\nVALIDACIONES:")
            print("Tiene _id:", "_id" in documento)

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    main()