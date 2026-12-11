# MoviData Panamá

## Descripción del proyecto

MoviData Panamá es un proyecto universitario de Big Data orientado al análisis de movilidad urbana en el transporte público de Panamá, específicamente Metro y Metrobus.

**Institución:** ITSE

**Asignatura:** Programación 2 (EID 1012)

## Objetivo general

Desarrollar una solución de análisis de datos para estudiar los patrones de movilidad urbana del transporte público de Panamá utilizando Python, MongoDB Atlas y patrones de diseño de software.

## Flujo general de la solución

```text
CSV  ->  MongoDB Atlas  ->  Python (Repository + Strategy)  ->  exports/ (CSV y JSON)  ->  Power BI
```

Power BI no se conecta a MongoDB. Lee los archivos CSV y JSON que genera Python en la carpeta `exports/`.

## Tecnologías utilizadas

- Python 3.14
- MongoDB Atlas
- PyMongo
- Pandas
- NumPy
- python-dotenv
- Power BI Desktop
- Git, GitHub y Jira
- Visual Studio Code

## Requisitos

- Python 3.14 (versión con la que se desarrolló y probó el proyecto)
- Acceso autorizado a MongoDB Atlas
- Git
- Visual Studio Code
- Conexión a Internet
- Dependencias incluidas en `requirements.txt`

## Instalación

### Clonar el repositorio

```powershell
git clone https://github.com/joelaguilar200305-ux/movidata.git
cd movidata
```

### Crear el entorno virtual

```powershell
python -m venv .venv
```

### Activar el entorno virtual

En Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Instalar dependencias

```powershell
python -m pip install -r requirements.txt
```

## Configuración de MongoDB Atlas

La conexión a MongoDB se administra mediante el archivo:

`config/mongo_connection.py`

Este componente implementa una conexión centralizada mediante el patrón Singleton.

### Variables de entorno

Crear un archivo `.env` en la raíz del proyecto con las siguientes variables:

```dotenv
MONGODB_URI=TU_URI_PRIVADA_DE_MONGODB_ATLAS
MONGODB_DATABASE=movidata
MONGODB_COLLECTION=viajes
```

La URI debe reemplazarse por la conexión real proporcionada por MongoDB Atlas.

**Importante:**

- El archivo `.env` contiene credenciales privadas.
- No debe subirse a GitHub.
- La configuración permite cambiar la base de datos y la colección sin modificar el código del Repository.
- La colección `viajes` corresponde a los datos actualmente cargados y al diagrama de flujo del proyecto.

## Generación del dataset

El proyecto contempla un dataset sintético de 2,000,000 de registros de viajes del transporte público de Panamá. Por el límite de almacenamiento del clúster gratuito de Atlas (512 MB), en la base de datos se cargaron y verificaron **1,000,000** de registros.

El archivo generado se almacena en:

`data/viajes_movidata.csv`

El CSV contiene información sobre:

- Identificadores de viajes.
- Tipo de transporte.
- Distrito.
- Ruta.
- Fecha y hora.
- Tipo de usuario y tarifa.
- Otros atributos de movilidad.

El archivo CSV no debe publicarse en GitHub debido a su tamaño.

## Arquitectura del proyecto

La arquitectura utiliza separación por capas y patrones de diseño para organizar las responsabilidades del sistema.

### Estructura de carpetas

```text
movidata/
|
|-- config/
|   |-- mongo_connection.py          Conexión centralizada (Singleton)
|
|-- domain/
|   |-- trip.py                   Entidad Trip
|   |-- exceptions.py              Jerarquía de excepciones del proyecto
|
|-- repositories/
|   |-- i_trip_repository.py      Interfaz del Repository
|   |-- mongo_trip_repository.py  Implementación con MongoDB
|
|-- analysis/
|   |-- analysis_result.py         Resultado de un análisis
|   |-- i_analysis_strategy.py     Interfaz Strategy
|   |-- strategy_factory.py        Factory Method de estrategias
|   |-- demand_analysis.py         Demanda por hora y día
|   |-- profiles_analysis.py       Perfiles por modo, usuario y distrito
|   |-- revenue_analysis.py        Recaudación
|   |-- routes_analysis.py         Rutas, orígenes y destinos
|
|-- services/
|   |-- report_service.py          Carga de viajes y exportación de resultados
|
|-- utils/
|   |-- logging_config.py          Configuración del registro de eventos
|
|-- scripts/
|   |-- export_reports.py          Genera los archivos de exports/
|
|-- tests/                         Pruebas del proyecto
|-- docs/                          Documentación técnica
|-- data/                          Dataset (no se sube a GitHub)
|-- exports/                       Resultados para Power BI (no se sube a GitHub)
|
|-- MOVIDATA.pbix                  Dashboard de Power BI
|-- load_to_mongo.py                 Carga progresiva del CSV a Atlas
|-- .env                           Credenciales (no se sube a GitHub)
|-- .gitignore
|-- requirements.txt
|-- README.md
```

### Patrón Repository

El acceso a los datos se organiza mediante una interfaz y una implementación concreta.

**Interfaz:** `repositories/i_trip_repository.py` (clase `ITripRepository`)

**Implementación MongoDB:** `repositories/mongo_trip_repository.py` (clase `MongoTripRepository`)

El patrón Repository permite separar la lógica de acceso a datos del resto de la aplicación.

### Métodos del Repository

- `find_by_id()`
- `find_by_filter()`
- `count_documents()`
- `aggregate()`
- `find_with_projection()`
- `get_page()`: lee los viajes por páginas, usado para procesar 1,000,000 de viajes sin saturar la memoria.

También se dispone del método `close()` para administrar el cierre de la conexión.

### Patrón Strategy

Cada análisis es una estrategia que implementa `IAnalysisStrategy`, recibe la lista de viajes y devuelve un `AnalysisResult`.

| Estrategia | Tipo | Qué calcula |
| --- | --- | --- |
| `DemandAnalysisStrategy` | `demand` | Viajes por hora y por día, hora y día pico, horas pico y matriz hora por día |
| `ProfilesAnalysisStrategy` | `profiles` | Viajes y porcentaje por modo, tipo de usuario y distrito |
| `RoutesAnalysisStrategy` | `routes` | Rutas, orígenes y destinos con más viajes |
| `RevenueAnalysisStrategy` | `revenue` | Recaudación y tarifa promedio por modo, día, tipo de usuario y ruta |

### Patrón Factory Method

`StrategyFactory` crea la estrategia a partir de su nombre. Para agregar un análisis nuevo basta con crear la estrategia y registrarla en la fábrica.

```python
from analysis.strategy_factory import StrategyFactory

strategy = StrategyFactory.create("demand")
resultado = strategy.analyze(viajes)
```

Si el tipo no existe, la fábrica lanza un error del proyecto.

### Conexión centralizada

La clase `MongoConnection`, ubicada en `config/mongo_connection.py`, administra la conexión con MongoDB Atlas y obtiene los parámetros desde el archivo `.env`.

El objetivo es evitar que los repositorios mantengan nombres fijos de base de datos, colección o credenciales.

### Manejo de errores

Las excepciones del proyecto parten de `AppError` y se dividen en `DataLoadError`, `RepositoryError` y `AnalysisError`. Cuando una capa captura un error de otra, lo relanza con `raise ... from error` para conservar la causa original.

### Registro de eventos

Los módulos obtienen su registro con `get_logger` (`utils/logging_config.py`). Las líneas `INFO` que se ven al ejecutar los análisis y las pruebas son normales.

## Exportación de resultados para Power BI

El servicio `ReportService` carga los viajes por páginas desde el Repository, ejecuta los análisis y guarda los resultados como CSV y JSON en `exports/`.

### Ejecutar la exportación

Con el entorno virtual activo y el archivo `.env` configurado:

```powershell
python -m scripts.export_reports
```

La exportación de 1,000,000 de viajes tarda unos minutos y genera 22 archivos. La carpeta `exports/` no se sube a GitHub: los archivos se entregan al equipo de Power BI en un zip.

### Archivos generados

| Archivo | Columnas | Contenido |
| --- | --- | --- |
| `demand_trips_by_hour.csv` | key, value | Viajes por hora (key = hora) |
| `demand_trips_by_day.csv` | key, value | Viajes por día de la semana |
| `demand_peak_hours.csv` | hour, trips | Horas pico (al menos 1.5 veces el promedio por hora) |
| `demand_hour_day_matrix.csv` | day_of_week, hour, trips | Viajes por día y hora (mapa de calor) |
| `demand_summary.csv` | metric, value | Hora y día pico |
| `profiles_by_mode.csv` | transport_mode, trips, share_percent | Viajes por modo |
| `profiles_by_user_type.csv` | user_type, trips, share_percent | Viajes por tipo de usuario |
| `profiles_by_district.csv` | district, trips, share_percent | Viajes por distrito |
| `profiles_summary.csv` | metric, value | Total de viajes |
| `routes_top_routes.csv` | transport_mode, route_line, trips, share_percent | Rutas con más viajes |
| `routes_top_origins.csv` | transport_mode, origin, trips | Orígenes con más viajes |
| `routes_top_destinations.csv` | transport_mode, destination, trips | Destinos con más viajes |
| `routes_summary.csv` | metric, value | Total de viajes |
| `revenue_by_mode.csv` | transport_mode, trips, revenue, average_fare | Recaudación por modo |
| `revenue_by_day.csv` | day_of_week, trips, revenue, average_fare | Recaudación por día |
| `revenue_by_user_type.csv` | user_type, trips, revenue, average_fare | Recaudación por tipo de usuario |
| `revenue_by_route.csv` | transport_mode, route_line, trips, revenue, average_fare | Recaudación por ruta |
| `revenue_summary.csv` | metric, value | Total de viajes, recaudación y tarifa promedio |
| `demand.json`, `profiles.json`, `routes.json`, `revenue.json` | | Resultado completo de cada análisis |

### Notas para el dashboard

- Los días de la semana vienen en inglés (Monday a Sunday) y deben ordenarse en Power BI.
- Los archivos con columnas `key, value` son diccionarios; `key` es la hora o el día según el archivo.
- Las tarifas ya incluyen los descuentos de estudiantes y jubilados.

## Flujo de procesamiento de datos

El proyecto contempla las siguientes etapas:

1. Generación del dataset sintético.
2. Lectura de registros CSV.
3. Procesamiento y validación mediante Python.
4. Conexión a MongoDB Atlas.
5. Inserción progresiva por bloques.
6. Control de duplicados mediante `trip_id`.
7. Verificación de documentos almacenados.
8. Consultas mediante el patrón Repository.
9. Análisis de movilidad urbana mediante estrategias.
10. Exportación de resultados a `exports/` para la visualización en Power BI.

## Base de datos

**Motor:** MongoDB Atlas

**Base de datos:** movidata

**Colección:** viajes

**Identificador de viaje:** trip_id

**Documentos cargados y verificados:** 1,000,000

Los campos se almacenan como texto; la entidad `Trip` convierte la hora, la tarifa, la distancia y la duración a sus tipos numéricos.

### Índices existentes

Se identificaron dos índices:

- `_id_`: índice predeterminado de MongoDB.
- `trip_id_1`: índice único para identificar los viajes.

No se crearon índices adicionales para distrito o transporte debido a las limitaciones de almacenamiento del clúster gratuito.

## Carga progresiva de datos

La carga de registros se realizó utilizando el archivo:

`load_to_mongo.py`

### Parámetros

- `--inicio`: posición inicial del CSV.
- `--cantidad`: cantidad de registros a procesar.

### Ejemplo de ejecución

```powershell
python load_to_mongo.py --inicio 100000 --cantidad 10000
```

### Configuración de carga

- Bloques internos de 1,000 registros.
- Máximo de 10,000 registros por ejecución.
- Control de duplicados mediante `trip_id`.
- Operaciones de escritura utilizando `bulk_write`.
- Inserción progresiva con seguimiento de resultados.

### Resultado final de la carga

Se completó y verificó la carga de:

**1,000,000 de documentos en MongoDB Atlas.**

Las cargas anteriores de 200,000, 250,000 y 500,000 documentos corresponden a etapas del proceso.

Actualmente no se realizarán nuevas cargas masivas debido al almacenamiento disponible en el clúster gratuito.

## Consultas y agregaciones

Se implementaron consultas sobre datos reales de movilidad urbana.

### Consultas disponibles

- Búsqueda de viajes por identificador.
- Búsqueda de viajes por distrito.
- Búsqueda de viajes por tipo de transporte.
- Búsqueda de viajes por ruta.
- Conteo de documentos.
- Agrupación de viajes por distrito.
- Agrupación de viajes por hora.
- Recuperación selectiva de campos.

### Operadores MongoDB utilizados

- `$match`
- `$group`
- `$sum`
- `$sort`
- `$limit`
- `$toInt`

La conversión `$toInt` se utiliza para ordenar correctamente las horas almacenadas como texto.

## Resultados del análisis

### Distribución por tipo de transporte

Resultados obtenidos sobre 1,000,000 de documentos:

| Transporte | Total de viajes |
| ---------- | --------------: |
| Metrobus   |         550,533 |
| Metro      |         449,467 |
| Total      |       1,000,000 |

### Distribución por tipo de usuario

| Tipo de usuario | Viajes | Porcentaje |
| --------------- | -----: | ---------: |
| Regular         | 682,717 |      68.27 |
| Estudiante      | 198,404 |      19.84 |
| Jubilado        |  88,794 |       8.88 |
| Turista         |  30,085 |       3.01 |

### Horas pico

Las horas pico son las 7, 8, 17 y 18, con cerca de 172,000 viajes cada una.

### Distritos con mayor cantidad de viajes

| Distrito      |   Total |
| ------------- | ------: |
| Panamá        | 460,154 |
| San Miguelito | 219,913 |
| Arraiján      | 138,092 |
| La Chorrera   | 131,826 |
| Colón         |  50,015 |

Estas cifras corresponden a los resultados obtenidos mediante agregaciones ejecutadas en MongoDB Atlas.

## Validación de calidad de datos

Se desarrollaron pruebas para evaluar la estructura y consistencia de los documentos almacenados.

### Resultados

- Documentos evaluados: 1,000,000.
- Campos obligatorios faltantes o vacíos: 0.
- Tipos de datos incorrectos en los seis campos evaluados: 0.
- Horas con formato inválido: 0.
- Fechas con formato inválido: 0.
- Índice único sobre `trip_id`: confirmado.

La validación de fechas comprueba su formato textual, pero no garantiza por sí sola la validez de todas las fechas del calendario.

## Optimización de consultas

Se incorporó el método:

`find_with_projection()`

Este método permite recuperar únicamente los campos necesarios de cada documento.

### Ejemplo de uso

```python
viajes = repositorio.find_with_projection(
    {"district": "San Miguelito"},
    ["trip_id", "district"],
    limite=5
)
```

La proyección reduce la información transferida y procesada por Python, sin modificar los documentos almacenados.

No sustituye el uso de índices para consultas que necesitan examinar grandes cantidades de registros.

## Evaluación de rendimiento

Se realizaron pruebas utilizando `explain()`.

### Búsquedas limitadas

| Consulta       | Documentos examinados | Claves examinadas |
| -------------- | --------------------: | ----------------: |
| Por trip_id    |                     1 |                 1 |
| Por distrito   |                    21 |                 0 |
| Por transporte |                     8 |                 0 |

### Consultas de conteo completo

| Consulta      | Documentos examinados | Tiempo registrado |
| ------------- | --------------------: | ----------------: |
| San Miguelito |             1,000,000 |            744 ms |
| Metrobus      |             1,000,000 |            644 ms |

Los tiempos corresponden a una ejecución y pueden variar.

Los resultados demuestran que las búsquedas limitadas y los conteos completos tienen costos diferentes.

## Control de almacenamiento

El proyecto utiliza un clúster gratuito de MongoDB Atlas.

**Capacidad observada:** 512 MB.

En una de las verificaciones realizadas:

- Consumo mostrado por Atlas: 454.23 MB.
- Porcentaje utilizado: aproximadamente 89 %.
- Espacio restante aproximado: 57.77 MB.

Estos valores corresponden a una medición del clúster y pueden cambiar.

### Decisiones técnicas

- Mantener los 1,000,000 de registros existentes.
- Evitar nuevas cargas masivas.
- No duplicar colecciones.
- No crear índices adicionales sin evaluar su costo.
- Priorizar consultas limitadas y proyecciones.
- Supervisar el almacenamiento disponible.

## Pruebas del proyecto

Las pruebas se encuentran en la carpeta `tests/` y se ejecutan desde la raíz del proyecto, con el entorno virtual activo. Las que consultan datos reales necesitan la conexión a MongoDB Atlas configurada.

### Pruebas automáticas con pytest

El proyecto tiene 29 pruebas automáticas, que no necesitan MongoDB ni internet:

| Archivo | Pruebas | Qué verifica |
| --- | ---: | --- |
| `tests/test_strategies.py` | 9 | Estrategias de demanda, perfiles y rutas, creadas con `StrategyFactory` |
| `tests/test_repository.py` | 17 | Métodos del repositorio con una colección falsa en memoria |
| `tests/test_data_loader.py` | 3 | Lectura y conversión de los datos del CSV |

Para ejecutarlas, con el entorno virtual activo:

```powershell
python -m pytest -q
```

Resultado esperado: `29 passed`.

### Pruebas de la capa de datos

```powershell
python -m tests.probar_repository
```

```powershell
python -m tests.probar_consultas_avanzadas
```

```powershell
python -m tests.probar_proyeccion
```

```powershell
python -m tests.validar_documentos
```

```powershell
python -m tests.validar_calidad_datos
```

```powershell
python -m tests.analizar_rendimiento
```

```powershell
python -m tests.comparar_rendimiento_indices
```

### Pruebas de las estrategias y los servicios

Estas pruebas no necesitan conexión a Atlas.

```powershell
python -m tests.check_trip
```

```powershell
python -m tests.check_strategy_factory
```

```powershell
python -m tests.check_demand_analysis
```

```powershell
python -m tests.check_profiles_analysis
```

```powershell
python -m tests.check_routes_analysis
```

```powershell
python -m tests.check_routes_destinations
```

```powershell
python -m tests.check_revenue_analysis
```

```powershell
python -m tests.check_report_service
```

### Otras pruebas

La carpeta `tests/` también incluye pruebas de la carga de datos y de las historias de usuario anteriores, que se ejecutan igual con `python -m tests.<nombre>`:

- `test_data_loader`: carga de datos.
- `probar_hu07`, `probar_hu07_conversion` y `probar_hu07_errores`: conversión y errores de la entidad de viajes (HU-07).
- `probar_hu08` y `probar_hu08_validaciones`: validaciones (HU-08).
- `probar_consultas_hu10` y `probar_consultas_hu11`: consultas de las historias HU-10 y HU-11.
- `analizar_rendimiento_conteos`: rendimiento de los conteos.

Después de cualquier modificación de arquitectura deben ejecutarse nuevamente para comprobar la compatibilidad de los componentes.

## Documentación técnica

Los principales documentos de arquitectura y optimización son:

- `docs/arquitectura_datos_fase2.md`
- `docs/optimizacion_consultas_fase2.md`

Estos archivos documentan el patrón Repository, las consultas, las validaciones y las decisiones técnicas.

La documentación completa (arquitectura, patrones y SOLID, análisis, excepciones y logging, dashboard y manual de usuario) está en la wiki del repositorio: https://github.com/joelaguilar200305-ux/movidata/wiki

Otros documentos de la carpeta `docs/`:

- `docs/data-dictionary.md`: diccionario de datos.
- `docs/eda.md` y `docs/eda_tablas.md`: análisis exploratorio de los datos, con sus gráficas (`eda_viajes_por_hora.png` y `eda_tarifa_por_tipo_usuario.png`).
- `docs/class-diagram.png`: diagrama de clases.
- `docs/evidencia-countdocuments.png`: evidencia del conteo de documentos en Atlas.

## Control de versiones

El proyecto utiliza Git y GitHub para el código, y Jira para el seguimiento de las historias de usuario.

### Repositorio

https://github.com/joelaguilar200305-ux/movidata

### Flujo de trabajo

- `main`: rama principal.
- `develop`: rama de integración del equipo.
- Cada historia de usuario se desarrolla en su propia rama `feature/...`, creada desde `develop`.
- Todo cambio llega a `develop` mediante un Pull Request.
- El título del Pull Request lleva la clave de Jira, por ejemplo `SCRUM-34 Exportaciones adicionales para el dashboard`.
- Cada Pull Request necesita 4 aprobaciones antes de integrarse; el autor no puede aprobar el suyo.
- La integración se hace con "Create a merge commit".

### Buenas prácticas

- Crear commits por cada avance.
- Trabajar en ramas independientes.
- Solicitar revisión mediante Pull Requests.
- No modificar directamente `develop` sin coordinación.
- No publicar contraseñas ni credenciales.
- Mantener `.env`, `exports/` y los datasets grandes fuera de GitHub.

## Integrantes y roles

| Integrante          | Rol                       |
| ------------------- | ------------------------- |
| Yoel Aguilar        | Líder técnico             |
| Rodrigo Sanchez     | Arquitecto de datos       |
| Pedro Garcia        | Desarrollador de ingesta  |
| Angel Cardenas      | Desarrollador de análisis |
| Fernando Santamaria | Documentación y BI        |

## Estado actual del proyecto

- Carga y verificación de 1,000,000 de documentos en MongoDB Atlas.
- Patrón Repository con consultas, agregaciones, validación de datos y análisis de rendimiento.
- Entidades `Trip` y `Card`, jerarquía de excepciones y registro de eventos.
- Estrategias de demanda, perfiles, rutas y recaudación, creadas desde `StrategyFactory`.
- Servicio de reportes y exportación de 22 archivos para Power BI.
- Dashboard interactivo en Power BI (`MOVIDATA.pbix`).
- 29 pruebas automáticas con pytest (HU-15).
- Código con identificadores en inglés y comentarios en español.
- Documentación técnica y manual de usuario en la wiki del repositorio.

## Trabajo futuro

- Análisis de duración, distancia y velocidad comercial por modo y ruta.
- Análisis de perfil y frecuencia de uso por tarjeta, y del efecto del clima en la demanda.
- Pares origen-destino más frecuentes.
- Patrón de diseño adicional (por ejemplo, Adapter para la escritura de resultados) y una clase exportadora separada de `ReportService`.
- Pruebas pytest para `RevenueAnalysisStrategy`, `StrategyFactory` y `ReportService`.
- Índices adicionales en MongoDB, si se amplía el almacenamiento del clúster.

## Conclusión

MoviData Panamá dispone de una base de datos de movilidad urbana con 1,000,000 de documentos cargados y verificados en MongoDB Atlas, de componentes para el acceso estructurado a datos y para el análisis con patrones de diseño, y de una exportación de resultados lista para el dashboard de Power BI.

El proyecto continúa su desarrollo siguiendo la arquitectura establecida por el profesor y las responsabilidades asignadas a cada integrante.