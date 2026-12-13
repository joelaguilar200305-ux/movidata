
import os
from unittest.mock import Mock, patch

from pymongo.errors import PyMongoError

from domain.exceptions import RepositoryError
from repositories.mongo_trip_repository import MongoTripRepository


def comprobar_error(name, operacion):

    try:
        operacion()

    except RepositoryError as error:
        assert isinstance(error.__cause__, PyMongoError)
        print(name, ": CORRECTO")

    else:
        raise AssertionError(
            "No se genero RepositoryError"
        )


def main():

    print("=== PRUEBAS DE EXCEPCIONES HU-07 ===")

    # Repository simulado, sin conexion a Atlas
    repository = object.__new__(MongoTripRepository)

    # 1. SIMULAR ERROR DE BUSQUEDA
    repository.collection = Mock()
    repository.collection.find_one.side_effect = PyMongoError(
        "Error simulado de consulta"
    )

    comprobar_error(
        "Busqueda por ID",
        lambda: repository.find_by_id("PRUEBA001")
    )

    # 2. SIMULAR ERROR DE PAGINACION
    repository.collection = Mock()
    repository.collection.find.side_effect = PyMongoError(
        "Error simulado de paginacion"
    )

    comprobar_error(
        "Paginacion",
        lambda: repository.get_page(limit=5)
    )

    # 3. VERIFICAR BLOQUEO DE ESCRITURA
    repository.collection = Mock()

    with patch.dict(
        os.environ,
        {"MOVIDATA_HABILITAR_ESCRITURA": "false"}
    ):
        try:
            repository.save_batch([
                {"trip_id": "PRUEBA001"}
            ])

        except PermissionError:
            print("Proteccion de escritura: CORRECTA")

        else:
            raise AssertionError(
                "La escritura no fue bloqueada"
            )

    repository.collection.bulk_write.assert_not_called()

    # 4. SIMULAR ERROR DE INSERCION
    repository.collection = Mock()
    repository.collection.bulk_write.side_effect = PyMongoError(
        "Error simulado de insercion"
    )

    with patch.dict(
        os.environ,
        {"MOVIDATA_HABILITAR_ESCRITURA": "true"}
    ):
        comprobar_error(
            "Insercion por lotes",
            lambda: repository.save_batch([
                {"trip_id": "PRUEBA001"}
            ])
        )

    print("\nHU-07: EXCEPCIONES VALIDADAS")


if __name__ == "__main__":
    main()
