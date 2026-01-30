from __future__ import annotations

import logging
import random
import time
from typing import List, Dict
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


class SeleniumHumanScraper(BaseScraper):
    """
    Estratégia Selenium com simulação de comportamento humano.
    
    Aprimora o scraper básico adicionando:
    - Movimento e cliques de mouse realistas
    - Scroll com delays randômicos
    - Interação com a página (Page Down, setas)
    - Esperas variáveis para enganar anti-bot
    
    Funciona melhor em ambientes com bloqueio moderado do Google,
    mas ainda não é 100% confiável pois o Google pode detectar
    padrões mesmo com simulação humana.
    """

    @property
    def name(self) -> str:
        return "Selenium + Simulação Humana"

    @property
    def description(self) -> str:
        return "Selenium com mouse, scroll real e delays aleatórios. Mais robusto."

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
            self.logger.debug("Página carregada, simulando comportamento humano...")
            wait(WAIT_TIME + 3)

            # Fechar overlays
            self._close_overlays(driver)

            # Simular interação humana
            self._simulate_human_interaction(driver)

            # Extrair resultados
            results = self._extract_results(driver, place_type, max_results)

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
        options.add_argument("--start-maximized")

        return webdriver.Chrome(options=options)

    def _build_maps_url(self, place_type: str, location: str) -> str:
        query = quote(f"{place_type} {location}")
        return f"https://www.google.com/maps/search/{query}"

    def _close_overlays(self, driver: webdriver.Chrome) -> None:
        try:
            btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'Rejeitar')]")
            if btns:
                btns[0].click()
                wait(random.uniform(0.3, 0.7))
        except Exception:
            pass

    def _simulate_human_interaction(self, driver: webdriver.Chrome) -> None:
        """Simula comportamento humano: mouse, cliques, scroll, keys"""
        try:
            self.logger.debug("Simulando interação humana...")
            actions = ActionChains(driver)

            # Movimento de mouse realista
            actions.move_by_offset(
                random.randint(100, 500), random.randint(100, 400)
            ).perform()
            wait(random.uniform(0.5, 1.2))

            # Tentar clicar perto do primeiro resultado
            try:
                body = driver.find_element(By.TAG_NAME, "body")
                actions.move_to_element(body).click().perform()
                wait(random.uniform(0.8, 1.5))
            except Exception:
                pass

            # Page Down para carregar mais resultados
            self.logger.debug("Fazendo scroll com Page Down...")
            body = driver.find_element(By.TAG_NAME, "body")

            for _ in range(random.randint(5, 8)):
                body.send_keys(Keys.PAGE_DOWN)
                wait(random.uniform(0.8, 1.5))

            # Arrow Down adicional
            for _ in range(3):
                body.send_keys(Keys.DOWN)
                wait(random.uniform(0.3, 0.7))

        except Exception as exc:
            self.logger.debug("Erro ao simular interação: %s", exc)

    def _extract_results(
        self, driver: webdriver.Chrome, place_type: str, max_results: int
    ) -> List[Dict]:
        """Extrai resultados após simulação humana"""
        results = []

        try:
            # Aguardar elementos
            WebDriverWait(driver, 8).until(
                EC.presence_of_all_elements_located((By.XPATH, "//div[@role='listitem']"))
            )

            items = driver.find_elements(By.XPATH, "//div[@role='listitem']")
            self.logger.info("Encontrados %s itens para extrair", len(items))

            for i, item in enumerate(items[:max_results]):
                try:
                    data = self._extract_card(item, place_type)
                    if data["nome"] != "N/A":
                        results.append(data)
                        self.logger.debug("✓ Extraído: %s", data["nome"][:40])
                except Exception as exc:
                    self.logger.debug("✗ Erro ao extrair item %s: %s", i, exc)

        except TimeoutException:
            self.logger.warning("Timeout ao aguardar resultados")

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
