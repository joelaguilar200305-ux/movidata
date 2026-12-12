import re
from types import SimpleNamespace

import pytest
from pymongo.errors import PyMongoError

from config.mongo_connection import MongoConnection
from domain.exceptions import RepositoryError
from domain.trip import Trip
from repositories.mongo_trip_repository import MongoTripRepository


def make_document(trip_id="VJE000000001", mode="Metro", hour="8"):
    # Documento tal como se guarda en Atlas: todos los campos son texto
    return {
        "trip_id": trip_id,
        "card_id": "TJ0001",
        "transport_mode": mode,
        "route_line": "Linea 1" if mode == "Metro" else "Ruta 5",
        "origin": "Albrook",
        "destination": "5 de Mayo",
        "boarding_datetime": "2024-06-01 08:15:00",
        "day_of_week": "Monday",
        "hour": hour,
        "distance_km": "5.2",
        "duration_min": "18.0",
        "fare": "0.295",
        "payment_method": "Tarjeta_Metro",
        "weather": "Soleado",
    }


def matches(document, query):
    # Soporta igualdad y los operadores $gt y $regex que usa el repositorio
    for key, value in query.items():
        if isinstance(value, dict) and "$gt" in value:
            if not document.get(key, "") > value["$gt"]:
                return False
        elif isinstance(value, dict) and "$regex" in value:
            if not re.search(value["$regex"], str(document.get(key, ""))):
                return False
        elif document.get(key) != value:
            return False
    return True


class FakeCursor:
    """Imita el cursor de PyMongo con los métodos que usa el repositorio."""

    def __init__(self, documents):
        self._documents = list(documents)

    def sort(self, key, direction=1):
        self._documents.sort(key=lambda doc: doc[key], reverse=direction == -1)
        return self

    def limit(self, amount):
        self._documents = self._documents[:amount]
        return self

    def max_time_ms(self, _milliseconds):
        return self

    def __iter__(self):
        return iter(self._documents)


class FakeCollection:
    """Colección en memoria: permite probar el repositorio sin MongoDB."""

    def __init__(self, documents):
        self.documents = list(documents)

    def find_one(self, query, projection=None, **options):
        for document in self.documents:
            if matches(document, query):
                return dict(document)
        return None

    def find(self, query=None, projection=None):
        selected = [dict(doc) for doc in self.documents if matches(doc, query or {})]
        fields = [key for key, value in (projection or {}).items() if value == 1]
        if fields:
            selected = [{key: doc[key] for key in fields if key in doc} for doc in selected]
        return FakeCursor(selected)

    def count_documents(self, query, **options):
        return sum(1 for doc in self.documents if matches(doc, query))

    def aggregate(self, pipeline, **options):
        return [{"_id": "Metro", "total": 2}]


@pytest.fixture
def repository(monkeypatch):
    collection = FakeCollection(
        [
            make_document("VJE000000001", "Metro"),
            make_document("VJE000000002", "Metrobus"),
            make_document("VJE000000003", "Metro"),
        ]
    )
    connection = SimpleNamespace(coleccion=collection, close=lambda: None)
    monkeypatch.setattr(MongoConnection, "get_instance", classmethod(lambda cls: connection))
    return MongoTripRepository()


def test_find_by_id_returns_trip(repository):
    trip = repository.find_by_id("VJE000000001")
    assert isinstance(trip, Trip)
    assert trip.trip_id == "VJE000000001"
    assert trip.hour == 8


def test_find_by_id_missing_returns_none(repository):
    assert repository.find_by_id("VJE999999999") is None


def test_find_by_filter_applies_limit(repository):
    trips = repository.find_by_filter({"transport_mode": "Metro"}, limite=1)
    assert len(trips) == 1
    assert trips[0].transport_mode == "Metro"


@pytest.mark.parametrize("limit", [0, 1001, True, "10"])
def test_find_by_filter_rejects_invalid_limit(repository, limit):
    with pytest.raises(ValueError):
        repository.find_by_filter({}, limite=limit)


def test_count_documents_with_and_without_filter(repository):
    assert repository.count_documents() == 3
    assert repository.count_documents({"transport_mode": "Metro"}) == 2


def test_aggregate_returns_results(repository):
    result = repository.aggregate([{"$group": {"_id": "$transport_mode", "total": {"$sum": 1}}}])
    assert result == [{"_id": "Metro", "total": 2}]


def test_aggregate_rejects_empty_and_write_stages(repository):
    with pytest.raises(ValueError):
        repository.aggregate([])
    with pytest.raises(ValueError):
        repository.aggregate([{"$out": "otra_coleccion"}])


def test_find_with_projection_returns_only_requested_fields(repository):
    rows = repository.find_with_projection({}, ["trip_id", "transport_mode"], limite=2)
    assert len(rows) == 2
    assert set(rows[0].keys()) == {"trip_id", "transport_mode"}


def test_find_with_projection_rejects_invalid_fields(repository):
    with pytest.raises(ValueError):
        repository.find_with_projection({}, [])
    with pytest.raises(ValueError):
        repository.find_with_projection({}, ["$where"])


def test_get_page_uses_cursor(repository):
    first_page = repository.get_page(limite=2)
    assert [trip.trip_id for trip in first_page] == ["VJE000000001", "VJE000000002"]
    second_page = repository.get_page(limite=2, despues_de="VJE000000002")
    assert [trip.trip_id for trip in second_page] == ["VJE000000003"]


def test_filter_trips_by_mode(repository):
    trips = repository.filter_trips(modo="Metro")
    assert [trip.trip_id for trip in trips] == ["VJE000000001", "VJE000000003"]


def test_filter_trips_validates_input(repository):
    with pytest.raises(ValueError):
        repository.filter_trips()
    with pytest.raises(ValueError):
        repository.filter_trips(hora=24)
    with pytest.raises(ValueError):
        repository.filter_trips(fecha="2024-13-45")


def test_save_batch_is_blocked_without_permission(repository, monkeypatch):
    monkeypatch.delenv("MOVIDATA_HABILITAR_ESCRITURA", raising=False)
    with pytest.raises(PermissionError):
        repository.save_batch([make_document("VJE000000004")])


def test_connection_failure_raises_repository_error(monkeypatch):
    def fail(cls):
        raise PyMongoError("sin conexion")

    monkeypatch.setattr(MongoConnection, "get_instance", classmethod(fail))
    with pytest.raises(RepositoryError):
        MongoTripRepository()