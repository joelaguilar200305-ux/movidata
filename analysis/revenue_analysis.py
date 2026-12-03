from analysis.analysis_result import AnalysisResult
from analysis.i_analysis_strategy import IAnalysisStrategy
from domain.exceptions import AnalysisError
from domain.viaje import Viaje
from utils.logging_config import get_logger

logger = get_logger(__name__)

# Orden de los días de la semana, tal como vienen en Atlas
DAY_ORDER = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
]


class RevenueAnalysisStrategy(IAnalysisStrategy):
    """Calcula la recaudación por modo, día, tipo de usuario y ruta.

    La tarifa de cada viaje ya incluye el descuento de estudiante y jubilado,
    así que al sumarla se refleja el efecto de esos descuentos.
    """

    def analyze(self, data: list[Viaje]) -> AnalysisResult:
        if not data:
            raise AnalysisError("Cannot analyze revenue: no trips provided")

        total_revenue = sum(trip.fare for trip in data)

        by_mode = self._table(data, lambda t: (t.transport_mode,), ("transport_mode",))
        by_mode.sort(key=lambda row: row["revenue"], reverse=True)

        by_day = self._table(data, lambda t: (t.day_of_week,), ("day_of_week",))
        by_day.sort(key=self._day_position)

        by_user_type = self._table(
            data, lambda t: (t.user_type or "Unknown",), ("user_type",)
        )
        by_user_type.sort(key=lambda row: row["revenue"], reverse=True)

        by_route = self._table(
            data,
            lambda t: (t.transport_mode, t.route_line),
            ("transport_mode", "route_line"),
        )
        by_route.sort(key=lambda row: row["revenue"], reverse=True)

        logger.info(
            "Revenue analysis finished: %s trips, total %.2f",
            len(data),
            total_revenue,
        )
        return AnalysisResult(
            "revenue",
            {
                "total_trips": len(data),
                "total_revenue": round(total_revenue, 2),
                "average_fare": round(total_revenue / len(data), 3),
                "by_mode": by_mode,
                "by_day": by_day,
                "by_user_type": by_user_type,
                "by_route": by_route,
            },
        )

    def _table(self, trips, key_function, names):
        """Agrupa los viajes y devuelve una fila por grupo con sus totales."""
        groups = {}
        for trip in trips:
            entry = groups.setdefault(key_function(trip), [0, 0.0])
            entry[0] += 1
            entry[1] += trip.fare
        rows = []
        for key, (count, revenue) in groups.items():
            row = dict(zip(names, key))
            row["trips"] = count
            row["revenue"] = round(revenue, 2)
            row["average_fare"] = round(revenue / count, 3)
            rows.append(row)
        return rows

    def _day_position(self, row):
        """Posición del día en la semana, para ordenar de lunes a domingo."""
        day = row["day_of_week"]
        return DAY_ORDER.index(day) if day in DAY_ORDER else len(DAY_ORDER)