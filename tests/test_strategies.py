from types import SimpleNamespace

import pytest

from analysis.routes_analysis import RoutesAnalysisStrategy
from analysis.strategy_factory import StrategyFactory
from domain.exceptions import AnalysisError


def make_trip(**fields):
    # Las estrategias solo leen algunos atributos del viaje
    return SimpleNamespace(**fields)


# ---------- Demanda ----------

def test_demand_finds_peak_hour_and_day():
    trips = [
        make_trip(hour=8, day_of_week="Monday"),
        make_trip(hour=8, day_of_week="Monday"),
        make_trip(hour=9, day_of_week="Tuesday"),
    ]
    data = StrategyFactory.create("demand").analyze(trips).data
    assert data["peak_hour"] == 8
    assert data["peak_day"] == "Monday"


def test_demand_peak_hours_and_matrix():
    # Las horas 8 y 17 concentran los viajes; las demás tienen uno cada una
    trips = (
        [make_trip(hour=8, day_of_week="Monday") for _ in range(6)]
        + [make_trip(hour=17, day_of_week="Tuesday") for _ in range(6)]
        + [make_trip(hour=hour, day_of_week="Monday") for hour in (12, 13, 14, 15)]
    )
    data = StrategyFactory.create("demand").analyze(trips).data
    assert [row["hour"] for row in data["peak_hours"]] == [8, 17]
    matrix = {(r["day_of_week"], r["hour"]): r["trips"] for r in data["hour_day_matrix"]}
    assert matrix[("Monday", 8)] == 6
    assert len(matrix) == 6


def test_demand_rejects_empty_list():
    with pytest.raises(AnalysisError):
        StrategyFactory.create("demand").analyze([])


# ---------- Perfiles ----------

def test_profiles_counts_and_shares():
    trips = [
        make_trip(transport_mode="Metro", user_type="Regular", district="Panama"),
        make_trip(transport_mode="Metro", user_type="Estudiante", district="Panama"),
        make_trip(transport_mode="Metrobus", user_type="Regular", district="San Miguelito"),
        make_trip(transport_mode="Metro", user_type="Jubilado", district="Panama"),
    ]
    data = StrategyFactory.create("profiles").analyze(trips).data
    by_mode = {row["transport_mode"]: row["trips"] for row in data["by_mode"]}
    assert by_mode == {"Metro": 3, "Metrobus": 1}
    panama = next(r for r in data["by_district"] if r["district"] == "Panama")
    assert panama["share_percent"] == 75.0
    assert sum(r["share_percent"] for r in data["by_mode"]) == pytest.approx(100.0)


def test_profiles_missing_user_type_is_unknown():
    trips = [make_trip(transport_mode="Metro", user_type=None, district="Panama")]
    data = StrategyFactory.create("profiles").analyze(trips).data
    assert data["by_user_type"][0]["user_type"] == "Unknown"


def test_profiles_rejects_empty_list():
    with pytest.raises(AnalysisError):
        StrategyFactory.create("profiles").analyze([])


# ---------- Rutas ----------

def _route_trips():
    def trip(mode, route, origin, destination):
        return make_trip(
            transport_mode=mode, route_line=route, origin=origin, destination=destination
        )

    return (
        [trip("Metro", "Linea 1", "Albrook", "5 de Mayo") for _ in range(3)]
        + [trip("Metrobus", "Ruta A", "Tocumen", "Albrook") for _ in range(2)]
        + [trip("Metro", "Linea 2", "San Miguelito", "Albrook")]
    )


def test_routes_top_routes_origins_and_destinations():
    data = StrategyFactory.create("routes").analyze(_route_trips()).data
    assert data["total_trips"] == 6
    assert data["top_routes"][0]["route_line"] == "Linea 1"
    assert data["top_origins"][0]["origin"] == "Albrook"
    assert data["top_destinations"][0] == {
        "transport_mode": "Metro",
        "destination": "5 de Mayo",
        "trips": 3,
    }


def test_routes_respects_top_n():
    data = RoutesAnalysisStrategy(top_n=1).analyze(_route_trips()).data
    assert len(data["top_routes"]) == 1
    assert len(data["top_destinations"]) == 1


def test_routes_rejects_empty_list():
    with pytest.raises(AnalysisError):
        StrategyFactory.create("routes").analyze([])