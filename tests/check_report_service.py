import json
import os
import tempfile
from types import SimpleNamespace

from domain.exceptions import AnalysisError
from services.report_service import ReportService


class FakeRepository:
    """Repositorio falso en memoria para probar sin conectarse a Atlas."""

    def __init__(self, trips):
        self._trips = trips

    def get_page(self, limite, despues_de=None):
        pending = [t for t in self._trips if despues_de is None or t.trip_id > despues_de]
        return pending[:limite]


def build_trips(total):
    """Crea viajes de ejemplo con lo mínimo que usan las estrategias."""
    return [
        SimpleNamespace(
            trip_id=f"VJE{i:09d}",
            transport_mode="Metro" if i % 2 == 0 else "Metrobus",
            route_line="Linea 1" if i % 2 == 0 else "Ruta 5",
            origin="Albrook" if i % 3 == 0 else "Gran Estacion",
            destination="5 de Mayo" if i % 2 == 0 else "Corredor Sur",
            hour=8,
            day_of_week="Lunes",
        )
        for i in range(total)
    ]


with tempfile.TemporaryDirectory() as folder:
    service = ReportService(FakeRepository(build_trips(2500)), folder=folder)

    assert len(service.load_trips(2500)) == 2500
    assert len(service.load_trips(1200)) == 1200
    print("Pagination: OK")

    result = service.run_analysis("routes", max_trips=2500)
    assert result.kind == "routes"
    assert result.data["total_trips"] == 2500
    print("Run analysis: OK")

    paths = service.export_result(result)
    for name in ("routes_top_routes.csv", "routes_top_origins.csv", "routes_summary.csv", "routes.json"):
        assert os.path.exists(os.path.join(folder, name)), name
    with open(os.path.join(folder, "routes.json"), encoding="utf-8") as file:
        assert json.load(file)["total_trips"] == 2500
    
    
    print("Export CSV and JSON: OK")
    demand = service.run_analysis("demand", max_trips=2500)
    assert demand.kind == "demand"
    assert demand.data["peak_hour"] == 8
    service.export_result(demand)
    assert os.path.exists(os.path.join(folder, "demand_trips_by_hour.csv"))
    print("Demand analysis and export: OK")

    try:
        service.run_analysis("unknown")
        raise SystemExit("Unsupported kind was not rejected")
    except AnalysisError:
        print("Unsupported kind rejected: OK")
        
        