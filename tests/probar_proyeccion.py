
from repositories.mongo_trip_repository import 	MongoTripRepository


def main():
    repositorio = None

    try:
        repositorio = 	MongoTripRepository()

        print("=== PRUEBA DE PROYECCION MOVIDATA ===")

        viajes = repositorio.find_with_projection(
            {"district": "San Miguelito"},
            ["trip_id", "district"],
            limite=5
        )

        print("\nViajes encontrados:", len(viajes))

        for viaje in viajes:
            print(viaje)

        assert len(viajes) == 5, (
            "Se esperaban 5 viajes"
        )

        for viaje in viajes:
            assert set(viaje.keys()) == {
                "trip_id", "district"
            }, "La proyeccion contiene campos incorrectos"

        print("\nPROYECCION VALIDADA CORRECTAMENTE")

    except Exception as error:
        print("ERROR:", str(error))
        raise

    finally:
        if repositorio is not None:
            repositorio.close()


if __name__ == "__main__":
    main()
