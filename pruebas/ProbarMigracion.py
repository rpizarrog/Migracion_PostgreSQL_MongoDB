
from clases.CMigracion import Migracion


def f_probar_conexiones():
    print("=" * 60)
    print("PRUEBA DE CONEXIONES: POSTGRESQL Y MONGODB")
    print("=" * 60)

    migracion = Migracion()

    try:
        # 1. Conectar a PostgreSQL
        print("\n1. Conectando a PostgreSQL...")
        migracion.f_conectar_postgres()

        # 2. Conectar a MongoDB
        print("\n2. Conectando a MongoDB...")
        migracion.f_conectar_mongo()

        # 3. Confirmar configuración
        print("\n3. Configuración:")
        print(f"   PostgreSQL: {migracion.base_postgres}")
        print(f"   MongoDB:    {migracion.base_mongo}")
        print(f"   Lote:       {migracion.tamano_lote}")

        print("\nRESULTADO: CONEXIONES CORRECTAS")

    except Exception as error:
        print(f"\nERROR DE CONEXIÓN: {error}")
        raise

    finally:
        migracion.f_cerrar_conexiones()
        print("\nConexiones cerradas.")


if __name__ == "__main__":
    f_probar_conexiones()
