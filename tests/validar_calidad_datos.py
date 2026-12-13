
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")


def main():
    uri = os.getenv("MONGODB_URI")

    if not uri:
        raise ValueError("Falta MONGODB_URI en .env")

    with MongoClient(
        uri,
        serverSelectionTimeoutMS=5000
    ) as client:

        client.admin.command("ping")
        collection = client["movidata"]["viajes"]

        print("=== CALIDAD DE DATOS MOVIDATA ===")

        total = collection.count_documents({})
        print("Total documentos:", total)

        print("\n1. VALIDACION DE INDICE UNICO")

        indices = list(collection.list_indexes())
        indice_unico = any(
            indice.get("key", {}).get("trip_id") == 1
            and indice.get("unique", False)
            for indice in indices
        )

        print("trip_id unico:", indice_unico)


        print("\n2. VALIDACION DE TIPOS")

        campos_texto = [
            "trip_id",
            "boarding_datetime",
            "transport_mode",
            "district",
            "route_line"
        ]

        for field in campos_texto:
            incorrectos = collection.count_documents({
                field: {"$not": {"$type": "string"}}
            })

            print(field, "tipos diferentes de string:", incorrectos)

        incorrectos_hora = collection.count_documents({
            "hour": {"$not": {"$type": "string"}}
        })

        print("hour tipos diferentes de numero:", incorrectos_hora)



        print("\n3. VALIDACION DE HORAS")

        pipeline_horas = [
            {
                "$match": {
                    "hour": {
                        "$not": {
                            "$regex": r"^(?:[01]?\d|2[0-3])$"
                        }
                    }
                }
            },
            {"$count": "invalidas"}
        ]

        result = list(
            collection.aggregate(pipeline_horas)
        )

        invalidas = (
            result[0]["invalidas"]
            if result else 0
        )

        print("Horas invalidas:", invalidas)

        print("\n4. VALIDACION DE FECHAS")

        pipeline_fechas = [
            {
                "$match": {
                    "boarding_datetime": {
                        "$not": {
                            "$regex":
                            r"^\d{4}-\d{2}-\d{2} "
                            r"\d{2}:\d{2}:\d{2}$"
                        }
                    }
                }
            },
            {"$count": "invalidas"}
        ]

        result = list(
            collection.aggregate(pipeline_fechas)
        )

        invalidas = (
            result[0]["invalidas"]
            if result else 0
        )

        print("Fechas con formato invalido:", invalidas)

        print("\nVALIDACION FINALIZADA")


if __name__ == "__main__":
    main()
