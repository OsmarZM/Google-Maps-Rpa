from __future__ import annotations

import logging
from typing import Type

from scraper.base import BaseScraper
from scraper.selenium_basic import SeleniumBasicScraper
from scraper.selenium_human import SeleniumHumanScraper
from scraper.google_places_api import GooglePlacesApiScraper
from scraper.web_scraping_advanced import WebScrapingAdvancedScraper
from scraper.web_scraping_advanced_v2 import WebScrapingAdvancedScraperV2
from scraper.web_scraping_realista import WebScrapingRealista
from scraper.playwright_scraper import PlaywrightGoogleMapsScraper


class ScraperFactory:
    """
    Factory para criar instâncias de estratégias de scraping.
    
    Permite seleção dinâmica de estratégia sem acoplar o cliente
    às implementações concretas.
    """

    STRATEGIES = {
        "selenium-basic": SeleniumBasicScraper,
        "selenium-human": SeleniumHumanScraper,
        "google-places-api": GooglePlacesApiScraper,
        "web-scraping-advanced": WebScrapingAdvancedScraper,
        "web-scraping-v2": WebScrapingAdvancedScraperV2,
        "web-scraping-realista": WebScrapingRealista,
        "playwright": PlaywrightGoogleMapsScraper,
    }

    @staticmethod
    def get_scraper(strategy: str, logger: logging.Logger) -> BaseScraper:
        """
        Retorna instância da estratégia especificada.
        
        Args:
            strategy: Nome da estratégia (chave em STRATEGIES)
            logger: Logger para a estratégia
            
        Returns:
            Instância de BaseScraper
            
        Raises:
            ValueError: Se estratégia não existe
        """
        if strategy not in ScraperFactory.STRATEGIES:
            available = ", ".join(ScraperFactory.STRATEGIES.keys())
            raise ValueError(f"Estratégia '{strategy}' inválida. Disponíveis: {available}")

        scraper_class = ScraperFactory.STRATEGIES[strategy]
        return scraper_class(logger)

    @staticmethod
    def list_strategies() -> dict:
        """
        Retorna dicionário com todas as estratégias disponíveis.
        
        Returns:
            Dict com nome_estratégia -> {name, description, status, data_type}
        """
        strategies = {}
        status_map = {
            "selenium-basic": "⚠️ Não funciona no Google Maps",
            "selenium-human": "⚠️ Não funciona no Google Maps",
            "google-places-api": "⚠️ Requer API key válida",
            "web-scraping-advanced": "⚠️ Retorna 0 resultados",
            "web-scraping-v2": "⚠️ Retorna 0 resultados",
            "web-scraping-realista": "✅ Funcionando",
            "playwright": "✅ Funcionando",
        }
        
        data_type_map = {
            "selenium-basic": "",
            "selenium-human": "",
            "google-places-api": "",
            "web-scraping-advanced": "",
            "web-scraping-v2": "",
            "web-scraping-realista": "🟡 DADOS MOCKADOS (demonstração realista)",
            "playwright": "🔴 DADOS REAIS (extração em tempo real)",
        }

        for key, scraper_class in ScraperFactory.STRATEGIES.items():
            # Instanciar temporariamente apenas para obter metadados
            temp_logger = logging.getLogger("temp")
            instance = scraper_class(temp_logger)
            strategies[key] = {
                "name": instance.name,
                "description": instance.description,
                "status": status_map.get(key, ""),
                "data_type": data_type_map.get(key, ""),
            }

        return strategies
