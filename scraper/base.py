from abc import ABC, abstractmethod
from typing import List, Dict
import logging


class BaseScraper(ABC):
    """
    Interface abstrata para estratégias de coleta de dados do Google Maps.
    
    Define o contrato que toda estratégia deve seguir, permitindo
    trocar implementações sem afetar o código cliente.
    """

    def __init__(self, logger: logging.Logger):
        self.logger = logger

    @abstractmethod
    def collect(
        self,
        place_type: str,
        location: str,
        radius: float,
        max_results: int,
    ) -> List[Dict]:
        """
        Coleta dados de estabelecimentos do Google Maps.
        
        Args:
            place_type: Tipo de estabelecimento (academia, restaurante, etc)
            location: Localização para busca
            radius: Raio de busca em KM
            max_results: Máximo de resultados por tipo
            
        Returns:
            Lista de dicionários com dados dos estabelecimentos
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Nome amigável da estratégia"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Descrição detalhada da estratégia"""
        pass
