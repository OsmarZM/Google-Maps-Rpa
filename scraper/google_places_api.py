from __future__ import annotations

import logging
from typing import List, Dict

import googlemaps
from googlemaps import places

from config import GOOGLE_MAPS_API_KEY, SEARCH_RADIUS
from utils import normalize_text, normalize_rating, normalize_reviews, wait
from scraper.base import BaseScraper


class GooglePlacesApiScraper(BaseScraper):
    """
    Google Places API oficial.
    
    ✅ Dados estruturados, sem bloqueios
    ⚠️ Requer Google Cloud billing e API Key válida
    ⚠️ Free Trial sem crédito cartão não funciona
    """

    @property
    def name(self) -> str:
        return "Google Places API"

    @property
    def description(self) -> str:
        return "API oficial do Google - Mais confiável e rápido. Requer API Key."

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

        try:
            if not GOOGLE_MAPS_API_KEY:
                raise ValueError(
                    "GOOGLE_MAPS_API_KEY não configurada. "
                    "Defina em config.py ou variável de ambiente GOOGLE_MAPS_API_KEY"
                )

            # Inicializar cliente da API com tratamento de erro
            try:
                gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY)
            except ValueError as e:
                self.logger.error(
                    "Erro ao inicializar cliente: %s. "
                    "Verifique se a chave é válida e se as APIs estão ativadas.",
                    str(e)
                )
                raise

            # Geocodificar a localização
            self.logger.debug("Geocodificando localização: %s", location)
            geocode_result = gmaps.geocode(location)

            if not geocode_result:
                self.logger.warning("Localização não encontrada: %s", location)
                return results

            lat = geocode_result[0]["geometry"]["location"]["lat"]
            lng = geocode_result[0]["geometry"]["location"]["lng"]

            self.logger.debug("Localização geocodificada: %.4f, %.4f", lat, lng)

            # Buscar places
            location_tuple = (lat, lng)
            page_token = None
            collected = 0

            while collected < max_results:
                self.logger.debug(
                    "Buscando %s em raio de %.0f metros | Coletados: %d/%d",
                    place_type,
                    radius * 1000,
                    collected,
                    max_results,
                )

                try:
                    response = gmaps.places_nearby(
                        location=location_tuple,
                        radius=int(radius * 1000),
                        type=self._map_place_type(place_type),
                        page_token=page_token,
                    )

                    for place in response.get("results", []):
                        if collected >= max_results:
                            break

                        result = self._extract_place_data(place, place_type)
                        if result:
                            results.append(result)
                            collected += 1

                    # Verificar próxima página
                    page_token = response.get("next_page_token")
                    if not page_token:
                        break

                    wait(0.5)

                except Exception as e:
                    self.logger.error("Erro ao buscar página: %s", e)
                    break

            self.logger.info("Coleta concluída | Total: %d registros", len(results))

        except Exception as exc:
            self.logger.error("Erro na coleta: %s", exc, exc_info=True)

        return results

    def _map_place_type(self, place_type: str) -> str:
        """Mapear tipos locais para tipos Google Places API."""
        mapping = {
            "academia": "gym",
            "restaurante": "restaurant",
            "sorveteria": "ice_cream_shop",
            "café": "cafe",
            "pizzaria": "restaurant",
            "padaria": "bakery",
            "farmácia": "pharmacy",
            "supermercado": "supermarket",
            "hotel": "lodging",
            "hospital": "hospital",
        }
        return mapping.get(place_type.lower(), "point_of_interest")

    def _extract_place_data(self, place: dict, place_type: str) -> Dict | None:
        """Extrair dados de um place."""
        try:
            name = place.get("name", "").strip()
            address = place.get("vicinity", "").strip()

            if not name:
                return None

            rating = place.get("rating")
            user_ratings = place.get("user_ratings_total", 0)

            normalized_rating = (
                normalize_rating(str(rating)) if rating else "N/A"
            )
            normalized_reviews = (
                normalize_reviews(str(user_ratings)) if user_ratings else "0"
            )

            return {
                "nome": normalize_text(name),
                "tipo": place_type,
                "nota": normalized_rating,
                "avaliacoes": normalized_reviews,
                "endereco": normalize_text(address),
                "place_id": place.get("place_id", ""),
                "aberto": place.get("opening_hours", {}).get("open_now", None),
            }

        except Exception as e:
            self.logger.debug("Erro ao extrair dados do place: %s", e)
            return None
