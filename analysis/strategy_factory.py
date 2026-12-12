from analysis.demand_analysis import DemandAnalysisStrategy
from analysis.i_analysis_strategy import IAnalysisStrategy
from analysis.revenue_analysis import RevenueAnalysisStrategy
from analysis.routes_analysis import RoutesAnalysisStrategy
from analysis.profiles_analysis import ProfilesAnalysisStrategy
from domain.exceptions import AnalysisError



class StrategyFactory:
    """Crea estrategias de análisis según su nombre (Factory Method)."""

    # Registro: nombre del tipo -> clase de la estrategia
    _registry: dict[str, type[IAnalysisStrategy]] = {
        "demand": DemandAnalysisStrategy,
        "profiles": ProfilesAnalysisStrategy,
        "revenue": RevenueAnalysisStrategy,
        "routes": RoutesAnalysisStrategy,
    }

    @classmethod
    def create(cls, kind: str) -> IAnalysisStrategy:
        try:
            return cls._registry[kind]()
        except KeyError as error:
            raise AnalysisError(f"Unsupported analysis kind: {kind}") from error
        