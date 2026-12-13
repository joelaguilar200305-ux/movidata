
from repositories.mongo_trip_repository import 	MongoTripRepository


def main():
    repository = None

    try:
        repository = 	MongoTripRepository()

        print("=== PRUEBAS REPOSITORY MOVIDATA ===")

        print("\n1. Consultar 5 viajes")
        trips = repository.find_by_filter({}, limit=5)

        for viaje in trips:
            print(
                viaje.trip_id,
                viaje.transport_mode,
            )

        print("\n2. Contar viajes de Metrobus")
        total = repository.count_documents(
            {"transport_mode": "Metrobus"}
        )
        print("Total Metrobus:", total)

        print("\n3. Agrupar viajes por transporte")
        results = repository.aggregate([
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

        for result in results:
            print(result)

        print("\nPRUEBAS FINALIZADAS")

    except Exception as error:
        print(
            "ERROR:",
            type(error).__name__,
            str(error)
        )
        raise

    finally:
        if repository is not None:
            repository.close()


if __name__ == "__main__":
    main()
