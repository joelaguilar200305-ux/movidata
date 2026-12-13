
import os
from types import SimpleNamespace
from unittest.mock import Mock, patch

from repositories.mongo_trip_repository import MongoTripRepository


def probar_guardado_simulado():

    print("\n=== PRUEBA DE INSERCION SIMULADA ===")

    # Crear Repository sin conexion real
    repository = object.__new__(MongoTripRepository)
    repository.collection = Mock()

    records = [
        {"trip_id": "PRUEBA001"},
        {"trip_id": "PRUEBA002"},
        {"trip_id": "PRUEBA001"}
    ]

    # Comprobar que las escrituras estan bloqueadas
    with patch.dict(
        os.environ,
        {"MOVIDATA_HABILITAR_ESCRITURA": "false"}
    ):
        try:
            repository.save_batch(records)
            raise AssertionError(
                "La escritura no fue bloqueada"
            )
        except PermissionError:
            print("Proteccion de escritura: CORRECTA")

    repository.collection.bulk_write.assert_not_called()

    # Simular el resultado de MongoDB sin conectar
    repository.collection.bulk_write.return_value = (
        SimpleNamespace(upserted_count=2)
    )

    with patch.dict(
        os.environ,
        {"MOVIDATA_HABILITAR_ESCRITURA": "true"}
    ):
        result = repository.save_batch(records)

    operations = (
        repository.collection.bulk_write.call_args.args[0]
    )

    assert len(operations) == 2
    assert result["procesados"] == 3
    assert result["insertados"] == 2
    assert result["existentes_o_repetidos"] == 1

    print("Registros recibidos:", result["procesados"])
    print("Inserciones simuladas:", result["insertados"])
    print("Duplicados simulados: 1")
    print("INSERCION SIMULADA CORRECTA")


def probar_paginacion():

    print("\n=== PRUEBA DE PAGINACION REAL ===")

    repository = MongoTripRepository()

    try:
        page1 = repository.get_page(limit=5)

        assert len(page1) == 5

        last_id = page1[-1].trip_id

        page2 = repository.get_page(
            limit=5,
            after_id=last_id
        )

        assert len(page2) == 5

        ids1 = {viaje.trip_id for viaje in page1}
        ids2 = {viaje.trip_id for viaje in page2}

        assert ids1.isdisjoint(ids2)

        print("Primera pagina:")
        for viaje in page1:
            print(viaje.trip_id)

        print("\nSegunda pagina:")
        for viaje in page2:
            print(viaje.trip_id)

        print("\nPAGINACION VALIDADA CORRECTAMENTE")

        total = repository.count_documents()

        print("\nDocumentos en MongoDB:", total)

        assert total == 1000000, (
            "El total no coincide con el esperado"
        )

        print("MILLON DE DOCUMENTOS VERIFICADO")

    finally:
        repository.close()


def main():

    print("=== VALIDACION HU-07 MOVIDATA ===")

    probar_guardado_simulado()
    probar_paginacion()

    print("\nHU-07: PRUEBAS FINALIZADAS")


if __name__ == "__main__":
    main()
