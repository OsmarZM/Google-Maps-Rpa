#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PlaywrightScraper - Extrai dados REAIS do Google Maps com comportamento humano.
"""

from __future__ import annotations

import time
import random
import logging
from typing import List, Dict
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright, Page
except ImportError:
    raise ImportError(
        "Playwright não está instalado. Execute:\n"
        "  pip install 'playwright>=1.42'\n"
        "  python -m playwright install chromium"
    )

from scraper.base import BaseScraper
from utils import normalize_text

USER_DATA_DIR = "playwright_profile"


class PlaywrightGoogleMapsScraper(BaseScraper):
    """Extração REAL do Google Maps com comportamento humano."""

    def __init__(self, logger_instance=None):
        super().__init__(logger_instance)
        Path(USER_DATA_DIR).mkdir(exist_ok=True)

    @property
    def name(self) -> str:
        return "Playwright Real"

    @property
    def description(self) -> str:
        return "🔴 DADOS REAIS - Playwright com comportamento humano"

    def collect(
        self,
        place_type: str,
        location: str,
        radius: float,
        max_results: int,
    ) -> List[Dict]:
        """Coleta dados REAIS do Google Maps."""
        query = f"{place_type} {location}"
        results: List[Dict] = []

        if self.logger:
            self.logger.info(f"Iniciando Playwright para: {query}")

        try:
            with sync_playwright() as p:
                context = p.chromium.launch_persistent_context(
                    USER_DATA_DIR,
                    headless=False,  # 🔴 CRÍTICO - Google detecta headless=True
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--start-maximized",
                    ],
                    viewport=None,
                )

                page = context.new_page()

                # Acessar Google Maps
                if self.logger:
                    self.logger.debug("Acessando Google Maps...")
                page.goto("https://www.google.com/maps", timeout=60000)

                self._human_pause(2, 3)
                self._human_mouse_move(page)
                self._accept_consent_if_any(page)

                if self.logger:
                    self.logger.debug(f"Buscando: {query}")
                self._search(page, query)

                self._human_pause(2, 3)

                if self.logger:
                    self.logger.debug("Fazendo scroll para carregar resultados...")
                self._scroll_results(page, max_results)

                if self.logger:
                    self.logger.debug("Extraindo dados dos cards...")
                cards = page.locator("div[role='article']")
                count = min(cards.count(), max_results)

                if self.logger:
                    self.logger.debug(f"Encontrados {count} cards")

                for i in range(count):
                    try:
                        card = cards.nth(i)
                        data = self._extract_card(card, place_type)
                        if data:
                            results.append(data)
                            if self.logger:
                                self.logger.debug(f"Extraído: {data['name']}")
                    except Exception as e:
                        if self.logger:
                            self.logger.debug(f"Erro ao extrair card {i}: {e}")
                        continue

                context.close()

        except Exception as e:
            if self.logger:
                self.logger.error(f"Erro no Playwright: {e}")
            return []

        if self.logger:
            self.logger.info(f"Total extraído: {len(results)} places")

        return results

    # ==========================================================
    # 🧠 COMPORTAMENTO HUMANO
    # ==========================================================

    def _human_pause(self, a=0.4, b=1.2):
        """Pausa realista entre ações."""
        time.sleep(random.uniform(a, b))

    def _human_mouse_move(self, page: Page):
        """Move mouse de forma humana pela tela."""
        for _ in range(random.randint(3, 6)):
            x = random.randint(100, 800)
            y = random.randint(100, 600)
            page.mouse.move(x, y, steps=random.randint(5, 15))
            self._human_pause(0.1, 0.3)

    def _human_type(self, element, text: str):
        """Digita texto com timing humano (char por char)."""
        for char in text:
            element.type(char)
            time.sleep(random.uniform(0.05, 0.18))

    # ==========================================================
    # 🔍 BUSCA
    # ==========================================================

    def _search(self, page: Page, query: str):
        """Executa busca no Google Maps."""
        try:
            search_box = page.locator("input#searchboxinput")
            search_box.click()
            self._human_pause(0.5, 1)
            self._human_type(search_box, query)
            self._human_pause(0.5, 1)
            page.keyboard.press("Enter")
        except Exception as e:
            if self.logger:
                self.logger.debug(f"Erro na busca: {e}")

    # ==========================================================
    # 🧾 CONSENTIMENTO
    # ==========================================================

    def _accept_consent_if_any(self, page: Page):
        """Aceita cookie consent se aparecer."""
        try:
            btn = page.locator("button:has-text('Aceitar')")
            if btn.count() > 0:
                btn.first.click()
                self._human_pause(1, 2)
        except Exception:
            pass

    # ==========================================================
    # 🧭 SCROLL REAL (wheel, não JS)
    def _scroll_results(self, page: Page, max_results: int):
        """Scroll com mouse.wheel para parecer humano."""
        try:
            feed = page.locator("div[role='feed']")
            if feed.count() > 0:
                feed.first.click()
                self._human_pause(0.5, 1)

                scroll_iterations = max_results // 2 + 2
                for _ in range(scroll_iterations):
                    page.mouse.wheel(0, random.randint(800, 1200))
                    self._human_pause(0.8, 1.4)
        except Exception as e:
            if self.logger:
                self.logger.debug(f"Erro no scroll: {e}")

    def _extract_card(self, card, place_type: str) -> Dict | None:
        """Extrai dados de um card."""

        def safe_text(selector: str):
            try:
                el = card.locator(selector)
                return el.inner_text().strip() if el.count() > 0 else None
            except Exception:
                return None

        name = safe_text("div.fontHeadlineSmall")

        rating_text = safe_text("span[aria-label*='estrel']")
        rating = None
        reviews = None

        if rating_text:
            parts = rating_text.split(" ")
            try:
                # "4,5" ou "4.5" → número
                rating_str = parts[0].replace(",", ".")
                rating = float(rating_str)
                # Procurar por número entre parênteses (avaliacoes)
                import re
                match = re.search(r'\((\d+[KM]?)\)', rating_text)
                if match:
                    reviews = match.group(1)
            except Exception:
                pass

        # Endereço
        address = safe_text("div.fontBodyMedium")

        if not name:
            return None

        return {
            "name": normalize_text(name),
            "type": place_type,
            "rating": rating,
            "reviews": reviews,
            "address": address,
            "phone": None,
            "website": None,
        }
