import json
import os

import pandas as pd

from analysis.strategy_factory import StrategyFactory
from domain.exceptions import AnalysisError
from utils.logging_config import get_logger

logger = get_logger(__name__)

# Cantidad de viajes que se piden al repositorio en cada consulta
PAGE_SIZE = 1000


class ReportService:
    """Coordina los análisis y exporta sus resultados para Power BI."""

    def __init__(self, repository, folder="exports", factory=StrategyFactory):
        # El repositorio y la fábrica se reciben desde fuera (inyección de dependencias)
        self.repository = repository
        self.folder = folder
        self.factory = factory

    def load_trips(self, max_trips):
        """Lee viajes del repositorio por páginas hasta llegar a max_trips."""
        trips = []
        last_id = None
        while len(trips) < max_trips:
            limit = min(PAGE_SIZE, max_trips - len(trips))
            page = self.repository.obtener_pagina(limit, last_id)
            if not page:
                break
            trips.extend(page)
            last_id = page[-1].trip_id
        logger.info("Loaded %s trips from the repository", len(trips))
        return trips

    def run_analysis(self, kind, max_trips=20000):
        """Ejecuta la estrategia pedida sobre los viajes del repositorio."""
        strategy = self.factory.create(kind)
        trips = self.load_trips(max_trips)
        result = strategy.analyze(trips)
        logger.info("Analysis '%s' finished", kind)
        return result

    def export_result(self, result):
        """Guarda el resultado como tablas planas CSV y un JSON completo."""
        paths = []
        metrics = {}
        try:
            for key, value in result.data.items():
                if isinstance(value, list):
                    table = pd.DataFrame(value)
                elif isinstance(value, dict):
                    table = pd.DataFrame(
                        {"key": list(value.keys()), "value": list(value.values())}
                    )
                else:
                    # Los valores sueltos (total, hora pico...) van juntos en un resumen
                    metrics[key] = value
                    continue
                paths.append(
                    self.export_csv(table, f"{result.kind}_{key}.csv", index=False)
                )
            if metrics:
                 table = pd.DataFrame(
                    {
                        "metric": list(metrics.keys()),
                        # El tipo object evita que los enteros se vuelvan decimales
                        "value": pd.Series(list(metrics.values()), dtype="object"),
                    }
                 )
            
                 paths.append(
                    self.export_csv(table, f"{result.kind}_summary.csv", index=False)
                )
            json_path = os.path.join(self.folder, f"{result.kind}.json")
            with open(json_path, "w", encoding="utf-8") as file:
                json.dump(result.data, file, ensure_ascii=False, indent=2, default=str)
            paths.append(json_path)
        except (OSError, TypeError, ValueError) as error:
            logger.error("Could not export result: %s", error)
            raise AnalysisError("Could not export result") from error
        logger.info("Result '%s' exported: %s files", result.kind, len(paths))
        return paths

    def generate_summary(self, data):
        """Calcula el resumen general y la tabla por modo a partir de un DataFrame."""
        try:
            summary = {
                "total_trips": len(data),
                "total_revenue": round(data["fare"].sum(), 2),
                "average_duration": round(data["duration_min"].mean(), 1),
            }
            by_mode = data.groupby("transport_mode").agg(
                trips=("fare", "size"),
                revenue=("fare", "sum"),
            ).round(2)
        except (KeyError, ValueError) as error:
            logger.error("Could not generate summary: %s", error)
            raise AnalysisError("Could not generate summary") from error
        logger.info("Summary generated for %s trips", summary["total_trips"])
        return summary, by_mode

    def export_csv(self, table, filename, index=True):
        """Guarda una tabla en un CSV dentro de la carpeta de exportación."""
        try:
            os.makedirs(self.folder, exist_ok=True)
            path = os.path.join(self.folder, filename)
            table.to_csv(path, index=index, encoding="utf-8-sig")
        except OSError as error:
            logger.error("Could not export CSV: %s", error)
            raise AnalysisError("Could not export CSV") from error
        logger.info("Report exported to %s", path)
        return path