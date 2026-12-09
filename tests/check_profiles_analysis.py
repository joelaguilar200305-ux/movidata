from types import SimpleNamespace

from analysis.strategy_factory import StrategyFactory
from domain.exceptions import AnalysisError


def make_trip(mode, user_type, district):
    # La estrategia de perfiles solo usa estos tres campos
    return SimpleNamespace(transport_mode=mode, user_type=user_type, district=district)


def main():
    strategy = StrategyFactory.create("profiles")
    print("Factory creates profiles: OK")

    trips = [
        make_trip("Metro", "Regular", "Panama"),
        make_trip("Metro", "Estudiante", "Panama"),
        make_trip("Metrobus", "Regular", "San Miguelito"),
        make_trip("Metro", "Jubilado", "Panama"),
    ]
    data = strategy.analyze(trips).data

    by_mode = {row["transport_mode"]: row["trips"] for row in data["by_mode"]}
    assert by_mode == {"Metro": 3, "Metrobus": 1}
    print("By mode: OK")

    by_user_type = {row["user_type"]: row["trips"] for row in data["by_user_type"]}
    assert by_user_type == {"Regular": 2, "Estudiante": 1, "Jubilado": 1}
    print("By user type: OK")

    panama = next(row for row in data["by_district"] if row["district"] == "Panama")
    assert panama["trips"] == 3
    assert panama["share_percent"] == 75.0
    print("By district: OK")

    try:
        strategy.analyze([])
    except AnalysisError:
        print("Empty list rejected: OK")
    else:
        raise AssertionError("Expected AnalysisError for an empty list")


if __name__ == "__main__":
    main()