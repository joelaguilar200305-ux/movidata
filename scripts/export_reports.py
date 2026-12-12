from repositories.mongo_trip_repository import MongoTripRepository
from services.report_service import ReportService

# Análisis que se exportan para alimentar el dashboard de Power BI
KINDS = ("demand", "profiles", "routes", "revenue")

# Se leen todos los viajes cargados en Atlas
MAX_TRIPS = 1000000


def main():
    """Genera los archivos de exports/ a partir de los viajes de Atlas."""
    repository = MongoTripRepository()
    try:
        service = ReportService(repository)
        # Los viajes se leen una sola vez y se reutilizan en cada análisis
        trips = service.load_trips(MAX_TRIPS)
        for kind in KINDS:
            result = service.factory.create(kind).analyze(trips)
            for path in service.export_result(result):
                print(f"Archivo generado: {path}")
    finally:
        repository.close()


if __name__ == "__main__":
    main()