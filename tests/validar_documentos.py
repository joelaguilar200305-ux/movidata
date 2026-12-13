
import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

CAMPOS = [
    "trip_id",
    "boarding_datetime",
    "transport_mode",
    "district",
    "route_line",
    "hour"
]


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

        print("=== VALIDACION MOVIDATA ===")

        total = collection.count_documents({})
        print("Total documentos:", total)

        print("\n1. CAMPOS FALTANTES O VACIOS")

        for field in CAMPOS:
            cantidad = collection.count_documents({
                "$or": [
                    {field: {"$exists": False}},
                    {field: None},
                    {field: ""}
                ]
            })

            print(f"{field}: {cantidad}")

        print("\n2. TIPOS DE DATOS")

        document = collection.find_one(
            {},
            {"_id": 0}
        )

        if document:
            for field in CAMPOS:
                value = document.get(field)
                print(
                    field,
                    type(value).__name__,
                    repr(value)
                )

        print("\n3. DOCUMENTOS DE EJEMPLO")

        for document in collection.find(
            {},
            {"_id": 0, "trip_id": 1,
             "district": 1, "transport_mode": 1}
        ).limit(3):
            print(document)

        print("\nVALIDACION FINALIZADA")


if __name__ == "__main__":
    main()
