
from repositories.mongo_trip_repository import 	MongoTripRepository


def main():
    repository = None

    try:
        repository = 	MongoTripRepository()

        print("=== PRUEBA DE PROYECCION MOVIDATA ===")

        trips = repository.find_with_projection(
            {"district": "San Miguelito"},
            ["trip_id", "district"],
            limit=5
        )

        print("\nViajes encontrados:", len(trips))

        for viaje in trips:
            print(viaje)

        assert len(trips) == 5, (
            "Se esperaban 5 viajes"
        )

        for viaje in trips:
            assert set(viaje.keys()) == {
                "trip_id", "district"
            }, "La proyeccion contiene campos incorrectos"

        print("\nPROYECCION VALIDADA CORRECTAMENTE")

    except Exception as error:
        print("ERROR:", str(error))
        raise

    finally:
        if repository is not None:
            repository.close()


if __name__ == "__main__":
    main()
