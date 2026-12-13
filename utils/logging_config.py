"""Configuración de logging del proyecto MoviData Panamá.

Envía los mensajes por niveles (DEBUG, INFO, WARNING, ERROR) a la consola
y al archivo logs/movidata.log.
"""

import logging
from pathlib import Path

LOGS_FOLDER = Path("logs")
LOG_FILE = LOGS_FOLDER / "movidata.log"
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Devuelve un logger configurado con salida a consola y a archivo."""
    LOGS_FOLDER.mkdir(exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Evita duplicar mensajes si se llama varias veces con el mismo nombre
    if not logger.handlers:
        format_string = logging.Formatter(LOG_FORMAT)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(format_string)

        file = logging.FileHandler(LOG_FILE, encoding="utf-8")
        file.setFormatter(format_string)

        logger.addHandler(console_handler)
        logger.addHandler(file)

    return logger