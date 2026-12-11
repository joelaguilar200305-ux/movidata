
from repositories.mongo_trip_repository import 	MongoTripRepository


def main():
    repositorio = None

    try:
        repositorio = 	MongoTripRepository()

        print("=== PRUEBAS REPOSITORY MOVIDATA ===")

        print("\n1. Consultar 5 viajes")
        viajes = repositorio.find_by_filter({}, limite=5)

        for viaje in viajes:
            print(
                viaje.trip_id,
                viaje.transport_mode,
            )

        print("\n2. Contar viajes de Metrobus")
        total = repositorio.count_documents(
            {"transport_mode": "Metrobus"}
        )
        print("Total Metrobus:", total)

        print("\n3. Agrupar viajes por transporte")
        resultados = repositorio.aggregate([
            {
                "$group": {
                    "_id": "$transport_mode",
                    "total": {"$sum": 1}
                }
            },
            {
                "$sort": {"total": -1}
            }
        ])

        for resultado in resultados:
            print(resultado)

        print("\nPRUEBAS FINALIZADAS")

    except Exception as error:
        print(
            "ERROR:",
            type(error).__name__,
            str(error)
        )
        raise

    finally:
        if repositorio is not None:
            repositorio.close()


if __name__ == "__main__":
    main()
