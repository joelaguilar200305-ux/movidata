from types import SimpleNamespace

from analysis.strategy_factory import StrategyFactory


def make_trip(hour, day):
    # La estrategia de demanda solo usa la hora y el día
    return SimpleNamespace(hour=hour, day_of_week=day)


def main():
    # Las horas 8 y 17 concentran los viajes; las demás tienen uno cada una
    trips = (
        [make_trip(8, "Monday") for _ in range(6)]
        + [make_trip(17, "Tuesday") for _ in range(6)]
        + [make_trip(hour, "Monday") for hour in (12, 13, 14, 15)]
    )

    data = StrategyFactory.create("demand").analyze(trips).data

    assert data["peak_hour"] == 8
    assert data["peak_day"] == "Monday"
    print("Original keys keep working: OK")

    assert [row["hour"] for row in data["peak_hours"]] == [8, 17]
    print("Peak hours: OK")

    matrix = {(row["day_of_week"], row["hour"]): row["trips"] for row in data["hour_day_matrix"]}
    assert matrix[("Monday", 8)] == 6
    assert matrix[("Tuesday", 17)] == 6
    assert matrix[("Monday", 12)] == 1
    assert len(matrix) == 6
    print("Hour x day matrix: OK")


if __name__ == "__main__":
    main()