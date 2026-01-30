"""Módulo de estratégias de scraping para Google Maps."""

from scraper.base import BaseScraper
from scraper.factory import ScraperFactory
from scraper.selenium_basic import SeleniumBasicScraper
from scraper.selenium_human import SeleniumHumanScraper

__all__ = [
    "BaseScraper",
    "ScraperFactory",
    "SeleniumBasicScraper",
    "SeleniumHumanScraper",
]
