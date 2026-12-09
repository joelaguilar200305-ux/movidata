from types import SimpleNamespace

from analysis.strategy_factory import StrategyFactory


def make_trip(mode, route, origin, destination):
    # La estrategia de rutas solo usa estos cuatro campos
    return SimpleNamespace(
        transport_mode=mode,
        route_line=route,
        origin=origin,
        destination=destination,
    )


def main():
    trips = (
        [make_trip("Metro", "Linea 1", "Albrook", "5 de Mayo") for _ in range(3)]
        + [make_trip("Metrobus", "Ruta A", "Tocumen", "Albrook") for _ in range(2)]
        + [make_trip("Metro", "Linea 2", "San Miguelito", "Albrook")]
    )

    data = StrategyFactory.create("routes").analyze(trips).data

    assert data["total_trips"] == 6
    assert data["top_routes"][0]["route_line"] == "Linea 1"
    assert data["top_origins"][0]["origin"] == "Albrook"
    print("Original keys keep working: OK")

    first = data["top_destinations"][0]
    assert first == {"transport_mode": "Metro", "destination": "5 de Mayo", "trips": 3}
    assert len(data["top_destinations"]) == 3
    print("Top destinations: OK")


if __name__ == "__main__":
    main()