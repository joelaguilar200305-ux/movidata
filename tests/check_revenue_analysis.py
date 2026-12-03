from datetime import datetime

from analysis.analysis_result import AnalysisResult
from analysis.strategy_factory import StrategyFactory
from domain.exceptions import AnalysisError
from domain.viaje import Viaje


def make_trip(trip_id, mode, route, day, user_type, fare):
    return Viaje(
        trip_id=trip_id,
        card_id="TRJ0001",
        transport_mode=mode,
        route_line=route,
        origin="A",
        destination="B",
        boarding_datetime=datetime(2024, 6, 3, 8, 0),
        day_of_week=day,
        hour=8,
        distance_km=5.0,
        duration_min=20.0,
        fare=fare,
        payment_method="Tarjeta_Metro",
        weather="Soleado",
        user_type=user_type,
        district="Panama",
    )


def main():
    trips = [
        make_trip("VJE1", "Metro", "Linea 1", "Monday", "Regular", 0.30),
        make_trip("VJE2", "Metro", "Linea 1", "Monday", "Estudiante", 0.15),
        make_trip("VJE3", "Metrobus", "C800", "Tuesday", "Regular", 0.30),
        make_trip("VJE4", "Metrobus", "C800", "Tuesday", "Jubilado", 0.15),
    ]

    result = StrategyFactory.create("revenue").analyze(trips)
    assert isinstance(result, AnalysisResult)
    assert result.kind == "revenue"
    print("Factory creates 'revenue': OK")

    data = result.data
    assert data["total_trips"] == 4
    assert data["total_revenue"] == 0.9
    assert data["average_fare"] == 0.225
    print("Totals: OK")

    by_mode = {row["transport_mode"]: row for row in data["by_mode"]}
    assert by_mode["Metro"]["revenue"] == 0.45
    assert by_mode["Metrobus"]["trips"] == 2
    print("Revenue by mode: OK")

    by_user = {row["user_type"]: row for row in data["by_user_type"]}
    assert by_user["Regular"]["average_fare"] == 0.3
    assert by_user["Estudiante"]["average_fare"] == 0.15
    assert by_user["Jubilado"]["average_fare"] == 0.15
    print("Student and retiree discounts: OK")

    assert [row["day_of_week"] for row in data["by_day"]] == ["Monday", "Tuesday"]
    assert len(data["by_route"]) == 2
    print("By day and by route: OK")

    try:
        StrategyFactory.create("revenue").analyze([])
    except AnalysisError:
        print("Empty list rejected: OK")
    else:
        raise AssertionError("An empty list must raise AnalysisError")


if __name__ == "__main__":
    main()