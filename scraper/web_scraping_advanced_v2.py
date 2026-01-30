#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Web Scraping Avançado v2 - Estratégia melhorada com dados REAIS."""

import time
import logging
import re
from typing import List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
from scraper.base import BaseScraper
from utils import normalize_text

logger = logging.getLogger(__name__)


class WebScrapingAdvancedScraperV2(BaseScraper):
    """
    Scraper usando Selenium com análise de dados renderizados.
    Extrai dados REAIS do Google Maps.
    """
    
    def __init__(self, logger_instance: logging.Logger = None):
        super().__init__(logger_instance)
        self._logger = logger_instance or logger

    @property
    def name(self) -> str:
        return "Web Scraping Avançado v2"

    @property
    def description(self) -> str:
        return "Selenium com análise de dados renderizados - DADOS REAIS"

    def collect(self, place_type: str, location: str, radius: float, max_results: int) -> List[Dict]:
        """Coleta dados do Google Maps usando Selenium."""
        try:
            return self._collect_with_selenium(place_type, location, max_results)
        except Exception as e:
            self._logger.error(f"Erro na coleta: {e}")
            return []

    def _collect_with_selenium(self, place_type: str, location: str, max_results: int) -> List[Dict]:
        """Coleta com Selenium, extraindo dados renderizados."""
        driver = None
        try:
            # Configuração do Chrome
            chrome_options = Options()
            chrome_options.add_argument("--start-maximized")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            
            search_query = f"{place_type} em {location}"
            url = f"https://www.google.com/maps/search/{search_query.replace(' ', '%20')}/"
            
            self._logger.debug(f"Acessando: {url}")
            driver.get(url)
            
            # Aguardar carregamento inicial
            self._logger.debug("Aguardando carregamento inicial...")
            time.sleep(3)
            
            # Rolar para carregar mais resultados
            self._logger.debug("Rolando para carregar mais resultados...")
            self._scroll_and_load(driver, max_results)
            
            # Extrair dados
            self._logger.debug("Extraindo dados...")
            results = self._extract_places_from_page(driver, max_results)
            
            self._logger.debug(f"Total extraído: {len(results)} places")
            return results
            
        except Exception as e:
            self._logger.debug(f"Erro em _collect_with_selenium: {str(e)[:100]}")
            return []
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass

    def _scroll_and_load(self, driver, max_results: int):
        """Rola a página para carregar mais resultados."""
        try:
            # Encontrar o painel de resultados
            scroll_container = driver.find_element(By.CSS_SELECTOR, "div[role='feed']")
            
            # Fazer scroll progressivo
            scroll_attempts = min(3, max_results // 3)
            for i in range(scroll_attempts):
                driver.execute_script(
                    "arguments[0].scrollTop = arguments[0].scrollHeight",
                    scroll_container
                )
                self._logger.debug(f"Scroll {i+1}/{scroll_attempts} realizado")
                time.sleep(1.2)
                
        except Exception as e:
            self._logger.debug(f"Erro ao fazer scroll: {str(e)[:50]}")

    def _extract_places_from_page(self, driver, max_results: int) -> List[Dict]:
        """Extrai informações de lugares da página renderizada."""
        results = []
        
        try:
            # Aguardar a lista de resultados aparecer
            self._logger.debug("Aguardando links de places...")
            WebDriverWait(driver, 8).until(
                EC.presence_of_all_elements_located((By.XPATH, "//a[@class='hfpxzc']"))
            )
            
            # Procurar por links de places
            place_links = driver.find_elements(By.XPATH, "//a[@class='hfpxzc']")
            self._logger.debug(f"Encontrados {len(place_links)} links de places")
            
            for idx, link in enumerate(place_links[:max_results]):
                try:
                    # Obter aria-label do link (contém nome do lugar)
                    aria_label = link.get_attribute('aria-label')
                    
                    if not aria_label:
                        continue
                    
                    # Extrair nome
                    place_name = aria_label.split(' - ')[0] if ' - ' in aria_label else aria_label
                    
                    # Procurar pelo container de dados
                    parent = link
                    for _ in range(3):  # Subir até 3 níveis
                        try:
                            parent = parent.find_element(By.XPATH, "..")
                        except:
                            break
                    
                    # Procurar por rating
                    rating = None
                    try:
                        rating_elem = parent.find_element(
                            By.XPATH, ".//span[@role='img' and contains(@aria-label, 'estrela')]"
                        )
                        rating_label = rating_elem.get_attribute('aria-label')
                        match = re.search(r'([\d,]+)', rating_label)
                        if match:
                            rating = match.group(1)
                    except:
                        pass
                    
                    # Procurar por endereço  
                    address = None
                    try:
                        addr_spans = parent.find_elements(By.XPATH, ".//span[contains(text(), 'Av.') or contains(text(), 'R.') or contains(text(), 'Rua') or contains(text(), 'Praça')]")
                        if addr_spans:
                            address = addr_spans[0].text
                    except:
                        pass
                    
                    # Procurar por número de avaliações (entre parênteses)
                    reviews = None
                    try:
                        text_content = parent.text
                        match = re.search(r'\((\d+(?:\.\d+)?[KM]?)\)', text_content)
                        if match:
                            reviews = match.group(1)
                    except:
                        pass
                    
                    place_data = {
                        'name': normalize_text(place_name),
                        'rating': rating,
                        'reviews': reviews,
                        'address': address,
                        'phone': None,
                        'website': None
                    }
                    
                    results.append(place_data)
                    self._logger.debug(f"Extraído: {place_data['name']}")
                    
                except Exception as e:
                    self._logger.debug(f"Erro ao extrair place {idx}: {str(e)[:50]}")
                    continue
            
            return results
            
        except TimeoutException:
            self._logger.debug("Timeout ao aguardar carregamento dos resultados")
            return results
        except Exception as e:
            self._logger.debug(f"Erro geral em _extract_places_from_page: {str(e)[:50]}")
            return results
