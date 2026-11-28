
from datetime import datetime
from pprint import pprint
from time import perf_counter

from clases.CMigracion import Migracion


def f_probar_migrar_inscripciones():
    migracion = Migracion()
    inicio = None

    try:
        # 1. Conectar con los gestores
        migracion.f_conectar_postgres()
        migracion.f_conectar_mongo()

        print("\n" + "=" * 65)
        print("PRUEBA DE MIGRACION: INSCRIPCIONES E HISTORIAL")
        print("=" * 65)

        # 2. Verificar registros de origen
        with migracion.postgres.cursor() as cursor:

            cursor.execute(
                "SELECT COUNT(*) FROM public.inscripciones"
            )
            total_inscripciones = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM public.historial"
            )
            total_historial = cursor.fetchone()[0]

            # Comprobar duplicados en historial
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1
                    FROM public.historial
                    GROUP BY id_inscripcion
                    HAVING COUNT(*) > 1
                )
            """)
            hay_duplicados = cursor.fetchone()[0]

            # Comprobar inscripciones sin historial
            cursor.execute("""
                SELECT COUNT(*)
                FROM public.inscripciones AS i
                LEFT JOIN public.historial AS h
                    ON h.id_inscripcion = i.id_inscripcion
                WHERE h.id_inscripcion IS NULL
            """)
            sin_historial = cursor.fetchone()[0]

        print("\nDATOS DE POSTGRESQL")
        print(f"Inscripciones: {total_inscripciones:,}")
        print(f"Historial: {total_historial:,}")
        print(f"Duplicados en historial: {hay_duplicados}")
        print(f"Sin historial: {sin_historial}")

        # 3. Verificar integridad antes de migrar
        if (
            hay_duplicados
            or sin_historial > 0
            or total_inscripciones != total_historial
        ):
            print("\nERROR: revisar relaciones de origen.")
            return False

        # 4. Revisar colección destino
        coleccion = migracion.mongo["inscripciones"]

        total_antes = coleccion.count_documents({})

        print("\nDATOS DE MONGODB")
        print(f"Documentos antes: {total_antes:,}")
        print(f"Tamaño de lote: {migracion.tamano_lote:,}")

        # 5. Ejecutar migración
        print("\nINICIANDO MIGRACION...")
        print("Fecha de inicio:", datetime.now())

        inicio = perf_counter()

        total_procesados = migracion.f_migrar_inscripciones()

        duracion = perf_counter() - inicio

        # 6. Verificar documentos almacenados
        total_mongo = coleccion.count_documents({})

        total_con_calificacion = coleccion.count_documents({
            "calificacion": {"$exists": True}
        })

        # 7. Mostrar resultados
        print("\n" + "=" * 65)
        print("RESULTADOS")
        print("=" * 65)

        print(f"PostgreSQL: {total_inscripciones:,}")
        print(f"Procesados: {total_procesados:,}")
        print(f"MongoDB: {total_mongo:,}")
        print(
            f"Con campo calificacion: "
            f"{total_con_calificacion:,}"
        )

        print(f"Tiempo: {duracion:.2f} segundos")
        print(f"Tiempo: {duracion / 60:.2f} minutos")

        if duracion > 0:
            velocidad = total_procesados / duracion
            print(
                f"Velocidad: "
                f"{velocidad:,.2f} documentos/segundo"
            )

        # 8. Validar migración
        correcta = (
            total_inscripciones
            == total_procesados
            == total_mongo
            == total_con_calificacion
        )

        if correcta:
            print("\nMIGRACION INSCRIPCIONES: CORRECTA")
        else:
            print("\nMIGRACION INSCRIPCIONES: REVISAR")

        # 9. Mostrar documento de ejemplo
        documento = coleccion.find_one()

        if documento:
            print("\nEJEMPLO DE DOCUMENTO:")
            pprint(documento)

        return correcta

    except Exception as error:
        print(f"\nERROR DURANTE LA PRUEBA: {error}")
        return False

    finally:
        migracion.f_cerrar_conexiones()
        print("\nConexiones cerradas.")


if __name__ == "__main__":
    resultado = f_probar_migrar_inscripciones()
    print("\nRESULTADO FINAL:", "APROBADO" if resultado else "NO APROBADO")
