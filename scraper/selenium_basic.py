from __future__ import annotations

import logging
import random
from typing import List, Dict, Optional
from urllib.parse import quote

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    StaleElementReferenceException,
)

from config import WAIT_TIME, RETRY_ATTEMPTS
from utils import wait, retry, normalize_text, normalize_rating, normalize_reviews
from scraper.base import BaseScraper


class SeleniumBasicScraper(BaseScraper):
    """
    Estratégia básica usando Selenium puro com waits simples.
    
    Demonstra abordagem tradicional: seletores diretos e waits explícitos.
    Funciona bem em sites estáticos, mas tem limitações em SPAs modernas
    como o Google Maps que renderizam dinamicamente e usam Shadow DOM.
    """

    @property
    def name(self) -> str:
        return "Selenium Básico"

    @property
    def description(self) -> str:
        return "Selenium puro com seletores diretos. Didático, mas limitado em SPAs."

    def collect(
        self,
        place_type: str,
        location: str,
        radius: float,
        max_results: int,
    ) -> List[Dict]:
        self.logger.info(
            "Coleta iniciada | Estratégia: %s | Local: %s | Tipo: %s",
            self.name,
            location,
            place_type,
        )

        driver = None
        results: List[Dict] = []

        try:
            driver = self._build_driver()
            url = self._build_maps_url(place_type, location)

            driver.get(url)
            self.logger.debug("Página carregada")
            wait(WAIT_TIME + 2)

            # Fechar overlays
            self._close_overlays(driver)

            # Tentar múltiplos seletores
            results = self._extract_with_selectors(driver, place_type, max_results)

        except Exception as exc:
            self.logger.error("Erro na coleta: %s", exc, exc_info=True)
        finally:
            if driver:
                driver.quit()

        return results

    def _build_driver(self) -> webdriver.Chrome:
        options = Options()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")

        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        ]
        options.add_argument(f"--user-agent={random.choice(user_agents)}")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        return webdriver.Chrome(options=options)

    def _build_maps_url(self, place_type: str, location: str) -> str:
        query = quote(f"{place_type} {location}")
        return f"https://www.google.com/maps/search/{query}"

    def _close_overlays(self, driver: webdriver.Chrome) -> None:
        try:
            btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'Rejeitar')]")
            if btns:
                btns[0].click()
                wait(0.5)
        except Exception:
            pass

    def _extract_with_selectors(
        self, driver: webdriver.Chrome, place_type: str, max_results: int
    ) -> List[Dict]:
        """Tenta múltiplos seletores para encontrar resultados"""
        results = []

        selectors = [
            "//div[@role='listitem']",
            "//a[@data-result-index]",
            "//div[contains(@class, 'Nv2PK')]",
        ]

        for selector in selectors:
            try:
                WebDriverWait(driver, 5).until(
                    EC.presence_of_all_elements_located((By.XPATH, selector))
                )
                items = driver.find_elements(By.XPATH, selector)

                if items:
                    self.logger.debug("Encontrados %s itens com selector: %s", len(items), selector)
                    results = self._extract_from_items(driver, items, place_type, max_results)
                    if results:
                        break
            except TimeoutException:
                continue

        return results

    def _extract_from_items(
        self, driver: webdriver.Chrome, items: list, place_type: str, max_results: int
    ) -> List[Dict]:
        results = []

        for i, item in enumerate(items[:max_results]):
            try:
                data = self._extract_card(item, place_type)
                if data["nome"] != "N/A":
                    results.append(data)
            except Exception as exc:
                self.logger.debug("Erro ao extrair item %s: %s", i, exc)

        return results

    def _extract_card(self, item, place_type: str) -> Dict:
        nome = "N/A"
        nota = None
        avaliacoes = None
        endereco = "N/A"

        try:
            nome_elem = item.find_element(By.XPATH, ".//div[contains(@class, 'fontHeadlineSmall')]")
            nome = normalize_text(nome_elem.text) or "N/A"
        except NoSuchElementException:
            pass

        try:
            rating_span = item.find_element(By.XPATH, ".//span[@role='img']")
            rating_text = rating_span.get_attribute("aria-label")
            if rating_text:
                parts = rating_text.split()
                if parts:
                    nota = normalize_rating(parts[0])
                    if len(parts) > 1:
                        avaliacoes = normalize_reviews(parts[1].strip("()"))
        except NoSuchElementException:
            pass

        try:
            endereco_elem = item.find_element(By.XPATH, ".//div[@class='fontBodySmall']")
            endereco = normalize_text(endereco_elem.text) or "N/A"
        except NoSuchElementException:
            pass

        return {
            "nome": nome,
            "tipo": normalize_text(place_type),
            "nota": nota,
            "avaliacoes": avaliacoes,
            "endereco": endereco,
        }
