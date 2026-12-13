
import os
import re
from datetime import date, datetime
from typing import Any, Optional

from pymongo import UpdateOne
from pymongo.errors import PyMongoError

from config.mongo_connection import MongoConnection
from domain.trip import Trip
from domain.exceptions import RepositoryError
from repositories.i_trip_repository import ITripRepository
from utils.logging_config import get_logger


logger = get_logger(__name__)


class MongoTripRepository(ITripRepository):

    # 1. CONEXION CENTRALIZADA A MONGODB ATLAS
    def __init__(self):
        try:
            self.connection = MongoConnection.get_instance()
            self.collection = self.connection.collection
            logger.info("Repository de viajes conectado correctamente")
        except PyMongoError as error:
            logger.exception("No fue posible conectar el Repository a MongoDB")
            raise RepositoryError("No se pudo conectar con MongoDB") from error

    # 2. BUSCAR VIAJE POR ID
    def find_by_id(self, trip_id: str) -> Optional[Trip]:
        try:
            document = self.collection.find_one(
                {"trip_id": trip_id},
                {"_id": 0},
                max_time_ms=15000
            )
            return None if document is None else Trip.from_document(document)
        except PyMongoError as error:
            logger.exception("Error al buscar viaje por identificador")
            raise RepositoryError("No se pudo buscar el viaje") from error

    # 3. BUSCAR VIAJES UTILIZANDO FILTROS
    def find_by_filter(
        self,
        filters: dict[str, Any],
        limit: int = 100
    ) -> list[Trip]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("El limite debe estar entre 1 y 1000")

        try:
            documents = self.collection.find(
                filters,
                {"_id": 0}
            ).limit(limit).max_time_ms(15000)

            trips = [Trip.from_document(doc) for doc in documents]
            logger.info("Filtro de viajes ejecutado; resultados: %s", len(trips))
            return trips
        except PyMongoError as error:
            logger.exception("Error al consultar viajes con filtros")
            raise RepositoryError("No se pudo consultar viajes con filtros") from error

    # 4. CONTAR DOCUMENTOS
    def count_documents(
        self,
        filters: Optional[dict[str, Any]] = None
    ) -> int:
        try:
            total = self.collection.count_documents(
                filters if filters is not None else {},
                maxTimeMS=15000
            )
            logger.info("Conteo de viajes completado")
            return total
        except PyMongoError as error:
            logger.exception("Error al contar documentos")
            raise RepositoryError("No se pudieron contar los viajes") from error

    # 5. EJECUTAR AGREGACIONES
    def aggregate(self, pipeline: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not pipeline:
            raise ValueError("El pipeline no puede estar vacio")

        forbidden_stages = {"$out", "$merge"}
        for stage in pipeline:
            if any(operator in stage for operator in forbidden_stages):
                raise ValueError("No se permiten operaciones de escritura")

        try:
            cursor = self.collection.aggregate(
                pipeline,
                allowDiskUse=False,
                maxTimeMS=15000
            )
            results = list(cursor)
            logger.info("Agregacion completada; resultados: %s", len(results))
            return results
        except PyMongoError as error:
            logger.exception("Error al ejecutar agregacion")
            raise RepositoryError("No se pudo ejecutar la agregacion") from error

    # 6. BUSCAR VIAJES CON PROYECCION DE CAMPOS
    def find_with_projection(
        self,
        filters: dict[str, Any],
        fields: list[str],
        limit: int = 100
    ) -> list[dict[str, Any]]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("El limite debe estar entre 1 y 1000")
        if not fields:
            raise ValueError("Debes indicar al menos un campo")
        if any(
            not isinstance(field, str) or not field or field.startswith("$")
            for field in fields
        ):
            raise ValueError("Lista de campos invalida")

        projection = {field: 1 for field in fields}
        projection["_id"] = 0

        try:
            cursor = self.collection.find(
                filters,
                projection
            ).limit(limit).max_time_ms(15000)
            results = list(cursor)
            logger.info("Proyeccion completada; resultados: %s", len(results))
            return results
        except PyMongoError as error:
            logger.exception("Error al consultar con proyeccion")
            raise RepositoryError("No se pudo consultar con proyeccion") from error

    # AYUDANTE PARA CONVERTIR VIAJE A DOCUMENTO
    @staticmethod
    def _prepare_document(record: dict[str, Any] | Trip) -> dict[str, Any]:
        if isinstance(record, Trip):
            trip_date = record.boarding_datetime
            document = {
                "trip_id": record.trip_id,
                "card_id": record.card_id,
                "transport_mode": record.transport_mode,
                "route_line": record.route_line,
                "origin": record.origin,
                "destination": record.destination,
                "boarding_datetime": (
                    trip_date.strftime("%Y-%m-%d %H:%M:%S")
                    if isinstance(trip_date, datetime) else str(trip_date)
                ),
                "day_of_week": record.day_of_week,
                "hour": str(record.hour),
                "distance_km": record.distance_km,
                "duration_min": record.duration_min,
                "fare": record.fare,
                "payment_method": record.payment_method,
                "weather": record.weather
            }
        elif isinstance(record, dict):
            document = dict(record)
        else:
            raise ValueError("El registro debe ser un Trip o diccionario")

        document.pop("_id", None)
        trip_id = document.get("trip_id")
        if not isinstance(trip_id, str) or not trip_id.strip():
            raise ValueError("trip_id obligatorio")
        document["trip_id"] = trip_id.strip()
        return document

    # 7. HU-07: GUARDAR VIAJES POR LOTES
    def save_batch(
        self,
        records: list[dict[str, Any] | Trip]
    ) -> dict[str, int]:
        if not isinstance(records, list) or not 1 <= len(records) <= 1000:
            raise ValueError("El lote debe contener entre 1 y 1000 registros")

        # Por defecto no se permite modificar la coleccion de Atlas.
        if os.getenv("MOVIDATA_HABILITAR_ESCRITURA", "false").lower() != "true":
            logger.warning("Intento de escritura bloqueado por configuracion")
            raise PermissionError("La escritura esta deshabilitada por seguridad")

        operations = []
        identifiers = set()
        for record in records:
            document = self._prepare_document(record)
            trip_id = document["trip_id"]
            if trip_id in identifiers:
                continue
            identifiers.add(trip_id)
            operations.append(
                UpdateOne(
                    {"trip_id": trip_id},
                    {"$setOnInsert": document},
                    upsert=True
                )
            )

        try:
            result = self.collection.bulk_write(operations, ordered=False)
            logger.info("Lote procesado; documentos nuevos: %s", result.upserted_count)
            return {
                "procesados": len(records),
                "insertados": result.upserted_count,
                "existentes_o_repetidos": len(records) - result.upserted_count
            }
        except PyMongoError as error:
            logger.exception("Error al guardar lote de viajes")
            raise RepositoryError("No se pudo guardar el lote de viajes") from error

    # 8. HU-07: CONSULTAR VIAJES POR PAGINAS
    def get_page(
        self,
        limit: int = 100,
        after_id: Optional[str] = None
    ) -> list[Trip]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 1000:
            raise ValueError("El limite debe estar entre 1 y 1000")
        if after_id is not None and (
            not isinstance(after_id, str) or not after_id.strip()
        ):
            raise ValueError("El cursor debe ser un trip_id valido")

        filters = {}
        if after_id is not None:
            filters = {"trip_id": {"$gt": after_id}}

        try:
            logger.info("Consultando pagina de viajes; limite: %s", limit)
            documents = self.collection.find(
                filters,
                {"_id": 0}
            ).sort("trip_id", 1).limit(limit).max_time_ms(15000)

            trips = [Trip.from_document(doc) for doc in documents]
            logger.info("Pagina consultada; viajes obtenidos: %s", len(trips))
            return trips
        except PyMongoError as error:
            logger.exception("Error al consultar viajes por paginas")
            raise RepositoryError("No se pudo consultar la pagina de viajes") from error

    # 9. HU-08: FILTRAR VIAJES POR MODO, RUTA, DIA Y HORA
    def filter_trips(
        self,
        mode: Optional[str] = None,
        route: Optional[str] = None,
        trip_date: Optional[str] = None,
        hour: Optional[int] = None,
        limit: int = 100
    ) -> list[Trip]:

        # VALIDAR QUE EXISTA AL MENOS UN FILTRO
        if all(value is None for value in (mode, route, trip_date, hour)):
            raise ValueError("Debes indicar al menos un filtro")

        # CORRECCION HU-08: VALIDAR EL LIMITE
        if (
            isinstance(limit, bool)
            or not isinstance(limit, int)
            or not 1 <= limit <= 1000
        ):
            raise ValueError("El limite debe estar entre 1 y 1000")

        filters = {}

        # FILTRO POR MODO
        if mode is not None:
            if not isinstance(mode, str) or not mode.strip():
                raise ValueError("Modo de transporte invalido")
            filters["transport_mode"] = mode.strip()

        # FILTRO POR RUTA
        if route is not None:
            if not isinstance(route, str) or not route.strip():
                raise ValueError("Ruta invalida")
            filters["route_line"] = route.strip()

        # FILTRO POR FECHA
        if trip_date is not None:
            if not isinstance(trip_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", trip_date):
                raise ValueError("La fecha debe tener formato AAAA-MM-DD")
            try:
                date.fromisoformat(trip_date)
            except ValueError as error:
                raise ValueError("La fecha indicada no existe") from error
            filters["boarding_datetime"] = {"$regex": f"^{trip_date} "}

        # FILTRO POR HORA
        if hour is not None:
            if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
                raise ValueError("La hora debe estar entre 0 y 23")
            filters["hour"] = str(hour)

        return self.find_by_filter(filters, limit=limit)

    # 10. CERRAR CONEXION MONGODB
    def close(self):
        self.connection.close()
