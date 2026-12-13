
import os
import csv
import argparse
from itertools import islice
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient, UpdateOne
from pymongo.errors import PyMongoError

# CONFIGURACION
BASE = Path(__file__).resolve().parent
load_dotenv(BASE / ".env")

URI = os.getenv("MONGODB_URI")
CSV_FILE = BASE / "data" / "viajes_movidata.csv"

BLOCK_SIZE = 1000
# Control de carga progresiva de MoviData
# Los registros se procesan en bloques de 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inicio", type=int, default=0)
    parser.add_argument("--cantidad", type=int, default=1000)
    args = parser.parse_args()

    if args.inicio < 0:
        print("ERROR: El inicio no puede ser negativo")
        return

    if args.cantidad < 1 or args.cantidad > 10000:
        print("ERROR: cantidad debe estar entre 1 y 10000")
        return

    if not URI:
        print("ERROR: Falta MONGODB_URI en .env")
        return

    if not CSV_FILE.exists():
        print("ERROR: No existe el archivo CSV")
        return

    client = None

    try:
        client = MongoClient(
            URI,
            serverSelectionTimeoutMS=5000
        )
        client.admin.command("ping")

        collection = client["movidata"]["viajes"]

        print("Conexion exitosa con MongoDB Atlas")
        print("Documentos iniciales:",
              collection.count_documents({}))

        # Evitar duplicados
        collection.create_index("trip_id", unique=True)

        processed = 0
        inserted = 0
        existing = 0

        with open(
            CSV_FILE,
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if "trip_id" not in (reader.fieldnames or []):
                raise ValueError("Falta la columna trip_id")

            rows = islice(
                reader,
                args.inicio,
                args.inicio + args.cantidad
            )

            while True:
                block = list(islice(rows, BLOCK_SIZE))

                if not block:
                    break

                operations = []

                for row in block:
                    identifier = row["trip_id"]

                    if not identifier:
                        raise ValueError("trip_id vacio")

                    operations.append(
                        UpdateOne(
                            {"trip_id": identifier},
                            {"$setOnInsert": row},
                            upsert=True
                        )
                    )

                result = collection.bulk_write(
                    operations,
                    ordered=False
                )

                processed += len(block)
                inserted += result.upserted_count
                existing += result.matched_count

                print(
                    "Procesados:", processed,
                    "| Nuevos:", inserted,
                    "| Existentes:", existing
                )

        print("\nCARGA FINALIZADA")
        print("Inicio:", args.inicio)
        print("Registros procesados:", processed)
        print("Nuevos insertados:", inserted)
        print("Ya existentes:", existing)
        print(
            "Total en MongoDB:",
            collection.count_documents({})
        )

    except (PyMongoError, OSError, ValueError) as error:
        print("ERROR:", type(error).__name__, str(error))

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
