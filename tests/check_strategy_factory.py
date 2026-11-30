from datetime import datetime

from analysis.analysis_result import AnalysisResult
from analysis.strategy_factory import StrategyFactory
from domain.exceptions import AnalysisError
from domain.viaje import Viaje


def make_trip(
    trip_id: str, hour: int, day: str, mode: str, route: str, origin: str
) -> Viaje:
    return Viaje(
        trip_id=trip_id,
        card_id="TRJ0001",
        transport_mode=mode,
        route_line=route,
        origin=origin,
        destination="Destino",
        boarding_datetime=datetime(2024, 6, 1, hour, 0),
        day_of_week=day,
        hour=hour,
        distance_km=5.0,
        duration_min=20.0,
        fare=0.3,
        payment_method="Tarjeta_Metro",
        weather="Soleado",
    )


def main() -> None:
    trips = [
        make_trip("VJE1", 8, "Lunes", "Metro", "Linea 1", "A"),
        make_trip("VJE2", 8, "Lunes", "Metro", "Linea 1", "A"),
        make_trip("VJE3", 17, "Martes", "Metro", "Linea 2", "B"),
    ]

    for kind in ("demand", "routes"):
        result = StrategyFactory.create(kind).analyze(trips)
        assert isinstance(result, AnalysisResult)
        assert result.kind == kind
        print(f"Factory creates '{kind}': OK")

    demand = StrategyFactory.create("demand").analyze(trips)
    assert demand.data["peak_hour"] == 8
    assert demand.data["peak_day"] == "Lunes"
    print("Demand results: OK")

    try:
        StrategyFactory.create("unknown")
    except AnalysisError:
        print("Unsupported kind rejected: OK")
    else:
        raise AssertionError("An unknown kind must raise AnalysisError")


if __name__ == "__main__":
    main()