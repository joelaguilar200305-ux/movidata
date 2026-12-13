

from repositories.mongo_trip_repository import 	MongoTripRepository


def main():
    repository = None

    try:
        repository = 	MongoTripRepository()

        print("=== CONSULTAS AVANZADAS MOVIDATA ===")

        # 1. FILTRO POR DISTRITO
        print("\n1. Viajes en San Miguelito")

        trips = repository.find_by_filter(
            {"district": "San Miguelito"},
            limit=5
        )

        for viaje in trips:
            print(
                viaje.trip_id,
                viaje.transport_mode
            )

        # 2. FILTRO POR TRANSPORTE
        print("\n2. Total de viajes en Metrobus")

        total = repository.count_documents(
            {"transport_mode": "Metrobus"}
        )

        print("Total Metrobus:", total)

        # 3. FILTRO POR RUTA
        print("\n3. Viajes de la ruta Tumba Muerto")

        viajes_ruta = repository.find_by_filter(
            {"route_line": "Tumba Muerto"},
            limit=5
        )

        for viaje in viajes_ruta:
            print(
                viaje.trip_id,
                viaje.route_line
            )

        # 4. AGREGACION POR DISTRITO
        print("\n4. Top 5 distritos con mas viajes")

        pipeline_distritos = [
            {
                "$group": {
                    "_id": "$district",
                    "total": {"$sum": 1}
                }
            },
            {"$sort": {"total": -1}},
            {"$limit": 5}
        ]

        results = repository.aggregate(
            pipeline_distritos
        )

        for result in results:
            print(result)

        # 5. AGREGACION POR HORA
        print("\n5. Distribucion de viajes por hora")

        pipeline_horas = [
            {
                "$group": {
                    "_id": {
                        "$toInt": "$hour"
                    },
                    "total": {
                        "$sum": 1
                    }
                }
            },
            {
                "$sort": {
                    "_id": 1
                }
            }
        ]

        results = repository.aggregate(
            pipeline_horas
        )

        for result in results:
            print(result)

        print("\nCONSULTAS FINALIZADAS")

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
