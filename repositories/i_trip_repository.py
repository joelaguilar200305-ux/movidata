
from abc import ABC, abstractmethod
from typing import Any, Optional

from domain.trip import Trip


class ITripRepository(ABC):

    # 1. BUSCAR VIAJE POR ID
    @abstractmethod
    def find_by_id(
        self,
        trip_id: str
    ) -> Optional[Trip]:
        pass

    # 2. BUSCAR VIAJES POR FILTROS
    @abstractmethod
    def find_by_filter(
        self,
        filtros: dict[str, Any],
        limite: int = 100
    ) -> list[Trip]:
        pass

    # 3. CONTAR DOCUMENTOS
    @abstractmethod
    def count_documents(
        self,
        filtros: Optional[dict[str, Any]] = None
    ) -> int:
        pass

    # 4. EJECUTAR AGREGACIONES
    @abstractmethod
    def aggregate(
        self,
        pipeline: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        pass

    # 5. BUSCAR CON PROYECCION
    @abstractmethod
    def find_with_projection(
        self,
        filtros: dict[str, Any],
        campos: list[str],
        limite: int = 100
    ) -> list[dict[str, Any]]:
        pass

    # 6. HU-07: INSERTAR VIAJES POR LOTES
    @abstractmethod
    def save_batch(
        self,
        registros: list[dict[str, Any] | Trip]
    ) -> dict[str, int]:
        pass

    # 7. HU-07: CONSULTAR VIAJES POR PAGINAS
    @abstractmethod
    def get_page(
        self,
        limite: int = 100,
        despues_de: Optional[str] = None
    ) -> list[Trip]:
        pass

    # 8. HU-08: FILTRAR VIAJES POR MODO, RUTA, DIA Y HORA
    @abstractmethod
    def filter_trips(
        self,
        modo: Optional[str] = None,
        ruta: Optional[str] = None,
        fecha: Optional[str] = None,
        hora: Optional[int] = None,
        limite: int = 100
    ) -> list[Trip]:
        pass
