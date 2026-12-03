from collections import Counter

from analysis.analysis_result import AnalysisResult
from analysis.i_analysis_strategy import IAnalysisStrategy
from domain.exceptions import AnalysisError
from domain.viaje import Viaje
from utils.logging_config import get_logger

logger = get_logger(__name__)

UNKNOWN = "Unknown"


class ProfilesAnalysisStrategy(IAnalysisStrategy):
    """Analiza los perfiles de los viajes: modo, tipo de usuario y distrito."""

    def analyze(self, data: list[Viaje]) -> AnalysisResult:
        if not data:
            raise AnalysisError("Cannot analyze profiles: no trips provided")

        total_trips = len(data)
        by_mode = Counter(trip.transport_mode for trip in data)
        by_user_type = Counter(trip.user_type or UNKNOWN for trip in data)
        by_district = Counter(trip.district or UNKNOWN for trip in data)

        logger.info("Profiles analysis finished: %d trips", total_trips)
        return AnalysisResult(
            "profiles",
            {
                "total_trips": total_trips,
                "by_mode": self._table(by_mode, "transport_mode", total_trips),
                "by_user_type": self._table(by_user_type, "user_type", total_trips),
                "by_district": self._table(by_district, "district", total_trips),
            },
        )

    @staticmethod
    def _table(counter: Counter, name: str, total: int) -> list[dict]:
        """Convierte un contador en filas con cantidad y porcentaje."""
        return [
            {
                name: value,
                "trips": count,
                "share_percent": round(count / total * 100, 2),
            }
            for value, count in counter.most_common()
        ]