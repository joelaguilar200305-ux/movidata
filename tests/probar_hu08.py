
from time import perf_counter

from domain.trip import Trip
from repositories.mongo_trip_repository import MongoTripRepository


def main():

    repository = MongoTripRepository()

    try:
        print("=== PRUEBAS HU-08 MOVIDATA ===")

        # Obtener datos reales como referencia
        sample = repository.collection.find_one(
            {},
            {
                "_id": 0,
                "transport_mode": 1,
                "route_line": 1,
                "boarding_datetime": 1,
                "hour": 1
            },
            max_time_ms=15000
        )

        if sample is None:
            raise ValueError("No hay viajes para probar")

        mode = sample["transport_mode"]
        route = sample["route_line"]
        trip_date = str(sample["boarding_datetime"])[:10]
        hour = int(sample["hour"])

        pruebas = [
            ("Modo", {"modo": mode}),
            ("Ruta", {"ruta": route}),
            ("Fecha", {"fecha": trip_date}),
            ("Hora", {"hora": hour}),
            (
                "Combinados",
                {
                    "modo": mode,
                    "ruta": route,
                    "fecha": trip_date,
                    "hora": hour
                }
            )
        ]

        for name, parametros in pruebas:

            inicio = perf_counter()

            trips = repository.filter_trips(
                **parametros,
                limit=5
            )

            tiempo = (perf_counter() - inicio) * 1000

            assert 1 <= len(trips) <= 5

            for viaje in trips:

                assert isinstance(viaje, Trip)

                if "modo" in parametros:
                    assert viaje.transport_mode == mode

                if "ruta" in parametros:
                    assert viaje.route_line == route

                if "fecha" in parametros:
                    assert (
                        viaje.boarding_datetime.date().isoformat()
                        == trip_date
                    )

                if "hora" in parametros:
                    assert viaje.hour == hour

            print("\nFiltro:", name)
            print("Viajes encontrados:", len(trips))
            print("Tiempo (ms):", round(tiempo, 2))
            print("VALIDADO CORRECTAMENTE")

        print("\nHU-08: FILTROS VALIDADOS")

    finally:
        repository.close()


if __name__ == "__main__":
    main()
