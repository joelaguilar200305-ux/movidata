from repositories.mongo_viaje_repository import MongoViajeRepository
from services.report_service import ReportService

# Análisis que se exportan para alimentar el dashboard de Power BI
KINDS = ("demand", "profiles", "routes", "revenue")

# Se leen todos los viajes cargados en Atlas
MAX_TRIPS = 1000000


def main():
    """Genera los archivos de exports/ a partir de los viajes de Atlas."""
    repository = MongoViajeRepository()
    try:
        service = ReportService(repository)
        # Los viajes se leen una sola vez y se reutilizan en cada análisis
        trips = service.load_trips(MAX_TRIPS)
        for kind in KINDS:
            result = service.factory.create(kind).analyze(trips)
            for path in service.export_result(result):
                print(f"Archivo generado: {path}")
    finally:
        repository.cerrar()


if __name__ == "__main__":
    main()