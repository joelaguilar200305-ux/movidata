from domain.viaje import Viaje

# Documento tal como está guardado en Atlas (todos los valores son texto)
DOCUMENT = {
    "boarding_datetime": "2024-08-19 13:37:00",
    "card_id": "TRJ0014553",
    "day_of_week": "Monday",
    "destination": "Villa Lucre",
    "distance_km": "15.76",
    "district": "San Miguelito",
    "duration_min": "50.1",
    "fare": "0.12",
    "hour": "13",
    "origin": "Aeropuerto",
    "payment_method": "Tarjeta_Metro",
    "route_line": "M500-Las Cumbres",
    "transport_mode": "Metrobus",
    "trip_id": "VJE000000001",
    "user_type": "Estudiante",
    "weather": "Lluvia",
}

trip = Viaje.desde_documento(DOCUMENT)
assert trip.fare == 0.12 and trip.hour == 13
assert trip.user_type == "Estudiante"
assert trip.district == "San Miguelito"
print("Document with user_type and district: OK")

# Un documento sin esos campos sigue funcionando
incomplete = {k: v for k, v in DOCUMENT.items() if k not in ("user_type", "district")}
trip = Viaje.desde_documento(incomplete)
assert trip.user_type is None and trip.district is None
print("Document without user_type and district: OK")