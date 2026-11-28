
from clases.CMigracion import Migracion


def f_probar_migracion_estudiantes():

    migracion = Migracion()

    try:
        print("=" * 60)
        print("MIGRACION DE ESTUDIANTES")
        print("=" * 60)

        # 1. Conectar a las dos bases de datos
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        # 2. Contar registros de origen
        with migracion.postgres.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM public.estudiantes"
            )
            total_postgres = cursor.fetchone()[0]

        # 3. Consultar documentos existentes en MongoDB
        total_antes = migracion.mongo[
            "estudiantes"
        ].count_documents({})

        print(f"\nPostgreSQL: {total_postgres:,} estudiantes")
        print(f"MongoDB antes: {total_antes:,} documentos")

        # 4. Ejecutar migración
        print("\nIniciando migracion...")

        procesados = migracion.f_migrar_personas_rol(
            "estudiantes"
        )

        # 5. Contar documentos después
        total_despues = migracion.mongo[
            "estudiantes"
        ].count_documents({})

        # 6. Validación de cantidades
        print("\nRESULTADOS")
        print(f"PostgreSQL:          {total_postgres:,}")
        print(f"Procesados:          {procesados:,}")
        print(f"MongoDB antes:       {total_antes:,}")
        print(f"MongoDB despues:     {total_despues:,}")

        aprobado = (
            total_postgres == procesados
            and total_postgres == total_despues
        )

        if aprobado:
            print("\nVALIDACION DE CONTEOS: APROBADA")
        else:
            print("\nVALIDACION DE CONTEOS: REVISAR")

        # 7. Verificar un documento migrado
        documento = migracion.mongo[
            "estudiantes"
        ].find_one({"_id": "2017100001"})

        if documento:
            print("\nESTUDIANTE DE REFERENCIA:")
            print("Matricula:", documento["_id"])
            print("Carrera:", documento.get("c_carrera"))
            print("Persona integrada:",
                  isinstance(documento.get("persona"), dict))
            print("Direccion integrada:",
                  isinstance(documento.get("direccion"), dict))
        else:
            print("\nEstudiante de referencia no encontrado")

    except Exception as error:
        print(f"\nERROR DURANTE LA MIGRACION: {error}")
        raise

    finally:
        migracion.f_cerrar_conexiones()
        print("\nConexiones cerradas.")


if __name__ == "__main__":
    f_probar_migracion_estudiantes()
