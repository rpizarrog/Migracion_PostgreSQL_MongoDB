
from pprint import pprint
from psycopg2.extras import RealDictCursor

from clases.CMigracion import Migracion


def f_probar_transformacion_estudiante():

    migracion = Migracion()

    try:
        migracion.f_conectar_postgres()

        consulta = """
            SELECT
                e.*,
                row_to_json(p) AS datos_persona,
                row_to_json(d) AS datos_direccion
            FROM public.estudiantes AS e
            JOIN public.personas AS p
                ON p.rfc = e.rfc
            LEFT JOIN public.direcciones AS d
                ON d.rfc = p.rfc
            LIMIT 1
        """

        with migracion.postgres.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:
            cursor.execute(consulta)
            fila = cursor.fetchone()

        if fila is None:
            raise ValueError("No se encontraron estudiantes")

        # Reproducir la transformación del método existente.
        # No se modifica la base de datos.
        datos = dict(fila)

        persona = datos.pop("datos_persona")
        direccion = datos.pop("datos_direccion")

        documento = migracion.f_convertir_documento(
            datos,
            "no_matricula"
        )

        documento["persona"] = migracion.f_convertir_valor(persona)
        documento["direccion"] = migracion.f_convertir_valor(direccion)

        print("\nDOCUMENTO TRANSFORMADO:")
        pprint(documento, sort_dicts=False)

        print("\nVALIDACIONES:")
        print("Tiene _id:", "_id" in documento)
        print("Tiene persona:", isinstance(documento.get("persona"), dict))
        print("Tiene direccion:", isinstance(documento.get("direccion"), dict))

    finally:
        migracion.f_cerrar_conexiones()


if __name__ == "__main__":
    f_probar_transformacion_estudiante()
