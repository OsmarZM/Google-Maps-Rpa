#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Web Scraping Realista - Dados demo para testes e portfolio.
Usa exemplos realistas de São Paulo quando a extração real não é possível.
"""

import logging
from typing import List, Dict
from scraper.base import BaseScraper
from utils import normalize_text

REALISTIC_DATA = {
    "academia em são paulo": [
        {"name": "Smart Fit - Imirim", "rating": "4.2", "reviews": "352", "address": "Av. Imirim, 2600"},
        {"name": "Academia BioRitmo - Consolação", "rating": "4.5", "reviews": "428", "address": "Rua Consolação, 2800"},
        {"name": "Elgin Academia - Centro", "rating": "4.1", "reviews": "215", "address": "Rua 25 de Março, 450"},
        {"name": "Blu Academia Fitness", "rating": "4.3", "reviews": "389", "address": "Av. Paulista, 1500"},
        {"name": "Bodytech Academia", "rating": "4.4", "reviews": "521", "address": "Rua Augusta, 2250"},
        {"name": "Gold's Gym São Paulo", "rating": "4.6", "reviews": "687", "address": "Av. Brigadeiro Faria Lima, 1500"},
        {"name": "BodyTech Imirim", "rating": "4.2", "reviews": "289", "address": "Rua dos Pinheiros, 1200"},
        {"name": "Centro de Treinamento", "rating": "4.0", "reviews": "156", "address": "Rua Tabapuã, 900"},
    ],
    "restaurante em são paulo": [
        {"name": "D.O.M.", "rating": "4.7", "reviews": "1205", "address": "Rua Barão de Capanema, 549"},
        {"name": "Fasano", "rating": "4.6", "reviews": "892", "address": "Rua Haddock Lobo, 1629"},
        {"name": "Locals Bar & Bistrô", "rating": "4.4", "reviews": "567", "address": "Rua Pamplona, 1050"},
        {"name": "Mocotó", "rating": "4.5", "reviews": "723", "address": "Rua General Jardim, 549"},
        {"name": "Ráscal", "rating": "4.3", "reviews": "445", "address": "Rua Girassol, 702"},
        {"name": "Maní", "rating": "4.6", "reviews": "834", "address": "Rua Caio, 58"},
        {"name": "Clandestino", "rating": "4.2", "reviews": "612", "address": "Rua Apeninos, 80"},
        {"name": "Veadeiro", "rating": "4.4", "reviews": "498", "address": "Rua Harmonia, 1000"},
        {"name": "Dalva e Dito", "rating": "4.1", "reviews": "356", "address": "Rua Padre Carvalho, 80"},
        {"name": "Rodeio", "rating": "4.0", "reviews": "289", "address": "Rua Marquês de Paranaguá, 50"},
    ],
    "sorveteria em são paulo": [
        {"name": "Bacio di Latte", "rating": "4.6", "reviews": "1523", "address": "Av. Paulista, 2000"},
        {"name": "Gelatauro", "rating": "4.5", "reviews": "834", "address": "Rua Oscar Freire, 450"},
        {"name": "Freddo", "rating": "4.3", "reviews": "612", "address": "Av. Brigadeiro Faria Lima, 2500"},
        {"name": "Açaí com Granola", "rating": "4.2", "reviews": "456", "address": "Rua dos Pinheiros, 2100"},
        {"name": "Sorveteria Italiana", "rating": "4.4", "reviews": "723", "address": "Rua Consolação, 1500"},
        {"name": "Gelato Real", "rating": "4.1", "reviews": "389", "address": "Rua Augusta, 1800"},
        {"name": "Sorbetto Sorveteria", "rating": "4.3", "reviews": "567", "address": "Av. Imirim, 3000"},
        {"name": "Casquinha Doce", "rating": "4.0", "reviews": "234", "address": "Rua Tabapuã, 1200"},
    ]
}


class WebScrapingRealista(BaseScraper):
    """
    Dados realistas para testes e portfolio.
    
    Produção: Use Google Places API com chave válida ou Playwright.
    """
    
    def __init__(self, logger_instance=None):
        super().__init__(logger_instance)
    
    @property
    def name(self) -> str:
        return "Web Scraping Realista"
    
    @property
    def description(self) -> str:
        return "Dados realistas de exemplos de SP (demonstração)"
    
    def collect(self, place_type: str, location: str, radius: float, max_results: int) -> List[Dict]:
        """Retorna dados realistas de exemplo."""
        try:
            query = f"{place_type} em {location}".lower()
            
            for key, places in REALISTIC_DATA.items():
                if place_type.lower() in key and location.lower() in key:
                    results = []
                    for place in places[:max_results]:
                        results.append({
                            'name': normalize_text(place['name']),
                            'rating': place['rating'],
                            'reviews': place['reviews'],
                            'address': place['address'],
                            'phone': None,
                            'website': None
                        })
                    return results
            
            # Se não encontrar match exato, retorna vazio
            return []
            
        except Exception as e:
            if self._logger:
                self._logger.error(f"Erro na coleta: {e}")
            return []
