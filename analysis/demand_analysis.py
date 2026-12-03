from collections import Counter

from analysis.analysis_result import AnalysisResult
from analysis.i_analysis_strategy import IAnalysisStrategy
from domain.exceptions import AnalysisError
from domain.viaje import Viaje
from utils.logging_config import get_logger

logger = get_logger(__name__)

# Una hora es "pico" si supera el promedio de viajes por hora por este factor
PEAK_FACTOR = 1.5


class DemandAnalysisStrategy(IAnalysisStrategy):
    """Analiza la demanda de viajes por hora y por día de la semana (HU-09)."""

    def analyze(self, data: list[Viaje]) -> AnalysisResult:
        if not data:
            raise AnalysisError("There are no trips to analyze")

        logger.info("Analyzing demand for %s trips", len(data))

        trips_by_hour = Counter(trip.hour for trip in data)
        trips_by_day = Counter(trip.day_of_week for trip in data)
        trips_by_hour_day = Counter((trip.day_of_week, trip.hour) for trip in data)

        peak_hour = max(trips_by_hour, key=trips_by_hour.get)
        peak_day = max(trips_by_day, key=trips_by_day.get)

        # Horas pico: las que superan el promedio por el factor definido arriba
        average = len(data) / len(trips_by_hour)
        peak_hours = [
            {"hour": hour, "trips": trips}
            for hour, trips in sorted(trips_by_hour.items())
            if trips >= average * PEAK_FACTOR
        ]
        if not peak_hours:
            peak_hours = [{"hour": peak_hour, "trips": trips_by_hour[peak_hour]}]

        # Una fila por cada combinación de día y hora (mapa de calor)
        hour_day_matrix = [
            {"day_of_week": day, "hour": hour, "trips": trips}
            for (day, hour), trips in sorted(trips_by_hour_day.items())
        ]

        logger.info("Peak hour: %s | Peak day: %s", peak_hour, peak_day)

        return AnalysisResult(
            kind="demand",
            data={
                "trips_by_hour": dict(sorted(trips_by_hour.items())),
                "trips_by_day": dict(trips_by_day),
                "peak_hour": peak_hour,
                "peak_day": peak_day,
                "peak_hours": peak_hours,
                "hour_day_matrix": hour_day_matrix,
            },
        )