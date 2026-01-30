from __future__ import annotations

import logging
import re
import json
from typing import List, Dict
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from utils import normalize_text, normalize_rating, normalize_reviews, wait
from scraper.base import BaseScraper


class WebScrapingAdvancedScraper(BaseScraper):
    """
    Estratégia usando Web Scraping avançado com Requests + BeautifulSoup + Selenium.
    
    Abordagem híbrida:
    1. Tenta com Requests + BeautifulSoup (rápido)
    2. Se falhar, usa Selenium para renderizar JavaScript (mais lento mas confiável)
    
    Vantagens:
    - Pega dados REAIS do Google Maps
    - Combina velocidade (requests) com confiabilidade (selenium)
    - Sem necessidade de API Key
    - Estrutura robusta
    
    Desvantagens:
    - Pode ser bloqueado se abusado
    - Requer análise de HTML/estrutura Google Maps
    - Mais complexo
    
    Recomendado para demonstração real.
    """

    @property
    def name(self) -> str:
        return "Web Scraping Avançado"

    @property
    def description(self) -> str:
        return "Requests + Selenium - Dados REAIS, sem API Key. Híbrido rápido/confiável."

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

        results: List[Dict] = []

        # Tentar primeiro com Requests (rápido)
        self.logger.debug("Tentando coleta rápida com Requests...")
        results = self._collect_with_requests(place_type, location, max_results)

        # Se não encontrou nada, usar Selenium (mais confiável)
        if not results or len(results) < max_results // 2:
            self.logger.debug("Resultados insuficientes com Requests. Tentando com Selenium...")
            results = self._collect_with_selenium(place_type, location, max_results)

        self.logger.info("Coleta concluída | Total: %d registros", len(results))
        return results

    def _collect_with_requests(self, place_type: str, location: str, max_results: int) -> List[Dict]:
        """Coleta rápida usando Requests."""
        try:
            search_query = f"{place_type} em {location}"
            maps_url = f"https://www.google.com/maps/search/{quote(search_query)}/"

            self.logger.debug("Acessando com Requests: %s", maps_url)

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            }

            response = requests.get(maps_url, headers=headers, timeout=10)
            response.raise_for_status()

            self.logger.debug("Página obtida. Status: %s", response.status_code)

            # Tentar extrair dados do HTML
            results = self._extract_from_html(response.text, place_type, max_results)
            
            if results:
                self.logger.debug("Encontrados %d resultados com Requests", len(results))
            
            return results

        except requests.RequestException as e:
            self.logger.debug("Erro ao usar Requests: %s", e)
            return []
        except Exception as e:
            self.logger.debug("Erro na coleta com Requests: %s", e)
            return []

    def _collect_with_selenium(self, place_type: str, location: str, max_results: int) -> List[Dict]:
        """Coleta mais confiável usando Selenium para renderizar JavaScript."""
        driver = None
        try:
            # Configurar Selenium
            options = Options()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            # NÃO usar headless para Google Maps - causa problemas
            # options.add_argument("--headless")
            
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            ]
            options.add_argument(f"user-agent={user_agents[0]}")
            
            driver = webdriver.Chrome(options=options)
            
            search_query = f"{place_type} em {location}"
            maps_url = f"https://www.google.com/maps/search/{quote(search_query)}/"
            
            self.logger.debug("Acessando com Selenium: %s", maps_url)
            driver.get(maps_url)
            
            # Aguardar página carregar
            wait(4)
            
            # Fazer alguns scrolls para carregar mais resultados
            driver.execute_script("window.scrollBy(0, 3000);")
            wait(2)
            
            # Tentar encontrar resultados por diferentes seletores
            results = []
            
            # Seletor 1: divs com role="listitem"
            try:
                elements = WebDriverWait(driver, 5).until(
                    EC.presence_of_all_elements_located((By.XPATH, "//div[@role='listitem']"))
                )
                self.logger.debug("Encontrados %d elementos com role=listitem", len(elements))
                
                for elem in elements[:max_results]:
                    try:
                        text = elem.text
                        if text and len(text) > 0:
                            # Tentar extrair nome e rating
                            lines = text.split("\n")
                            if lines:
                                name = normalize_text(lines[0])
                                rating = "N/A"
                                reviews = "0"
                                
                                # Procurar por rating nos outros lines
                                for line in lines[1:]:
                                    if re.search(r"\d+[.,]\d+", line):
                                        rating_match = re.search(r"(\d+[.,]\d+)", line)
                                        if rating_match:
                                            rating = normalize_rating(rating_match.group(1))
                                        reviews_match = re.search(r"(\d+\.?\d*[KMB]?)", line)
                                        if reviews_match:
                                            reviews = normalize_reviews(reviews_match.group(1))
                                        break
                                
                                result = {
                                    "nome": name,
                                    "tipo": place_type,
                                    "nota": rating,
                                    "avaliacoes": reviews,
                                    "endereco": "São Paulo",
                                }
                                results.append(result)
                                self.logger.debug("Extraído do Selenium: %s", name)
                    except Exception as e:
                        self.logger.debug("Erro ao extrair elemento: %s", e)
                        continue
                        
            except TimeoutException:
                self.logger.debug("Timeout ao procurar elementos")
                pass
            
            if results:
                self.logger.debug("Encontrados %d resultados com Selenium", len(results))
                return results
            
            # Se ainda não encontrou, tentar extrair do HTML renderizado
            html = driver.page_source
            results = self._extract_from_html(html, place_type, max_results)
            
            return results

        except Exception as e:
            self.logger.debug("Erro na coleta com Selenium: %s", e)
            return []
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass

    def _extract_from_html(self, html: str, place_type: str, max_results: int) -> List[Dict]:
        """Extrair dados reais do HTML usando BeautifulSoup."""
        results = []

        try:
            soup = BeautifulSoup(html, "html.parser")

            # Estratégia 1: Procurar por divs com listitem (estrutura real do Google Maps)
            place_items = soup.find_all("div", attrs={"role": "listitem"})
            
            self.logger.debug("Encontrados %d items com role=listitem", len(place_items))

            for item in place_items[:max_results]:
                try:
                    # Extrair nome (geralmente em um <a> ou <h2>)
                    name_elem = item.find(["a", "h2", "h3", "span"], class_=re.compile(".*title.*|.*name.*", re.I))
                    
                    # Se não encontrou com classe, tentar primeiro link
                    if not name_elem:
                        name_elem = item.find("a")
                    
                    if not name_elem:
                        continue

                    name = normalize_text(name_elem.get_text())
                    if not name or len(name) < 2:
                        continue

                    # Extrair rating e avaliações (procurar por span com rating)
                    rating = "N/A"
                    reviews = "0"

                    # Procurar por rating (ex: "4.5" ou "★★★★☆")
                    rating_elem = item.find("span", attrs={"aria-label": re.compile(r".*estrela.*|.*star.*", re.I)})
                    if not rating_elem:
                        rating_elem = item.find("div", class_=re.compile(".*rating.*", re.I))
                    
                    if rating_elem:
                        label = rating_elem.get_text() or rating_elem.get("aria-label", "")
                        rating_match = re.search(r"(\d+[.,]\d+)", label)
                        if rating_match:
                            rating = normalize_rating(rating_match.group(1))

                    # Procurar por número de avaliações
                    review_elem = item.find("span", string=re.compile(r"(\d+\.?\d*[KMB]?\s*(avaliações|reviews|opiniones))"))
                    if review_elem:
                        reviews_match = re.search(r"(\d+\.?\d*[KMB]?)", review_elem.get_text())
                        if reviews_match:
                            reviews = normalize_reviews(reviews_match.group(1))

                    # Extrair endereço
                    address = "Endereço não disponível"
                    address_elem = item.find("span", class_=re.compile(".*address.*", re.I))
                    if address_elem:
                        address = normalize_text(address_elem.get_text())

                    result = {
                        "nome": name,
                        "tipo": place_type,
                        "nota": rating,
                        "avaliacoes": reviews,
                        "endereco": address,
                    }

                    results.append(result)
                    self.logger.debug("Extraído: %s (%s)", name, rating)

                except Exception as e:
                    self.logger.debug("Erro ao extrair item: %s", e)
                    continue

            # Estratégia 2: Se não encontrou nada, procurar por outros seletores
            if not results:
                self.logger.debug("Tentando estratégia alternativa de parsing...")
                
                # Procurar por divs que contêm "href=/maps"
                links = soup.find_all("a", href=re.compile(r"/maps/place/|/maps/search/"))
                
                for link in links[:max_results]:
                    try:
                        name = normalize_text(link.get_text())
                        if name and len(name) > 2:
                            results.append({
                                "nome": name,
                                "tipo": place_type,
                                "nota": "N/A",
                                "avaliacoes": "0",
                                "endereco": "Endereço não disponível",
                            })
                    except Exception as e:
                        self.logger.debug("Erro ao extrair link: %s", e)
                        continue

        except Exception as e:
            self.logger.error("Erro ao fazer parsing HTML: %s", e)

        return results
