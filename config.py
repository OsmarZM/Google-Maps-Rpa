SEARCH_TYPES = ["academia", "restaurante", "sorveteria"]
MAX_RESULTS_PER_TYPE = 20

WAIT_TIME = 2
RETRY_ATTEMPTS = 3
SCROLL_PAUSE_TIME = 1
SEARCH_RADIUS = 5.0  # em KM

OUTPUT_JSON = "data/resultados.json"
OUTPUT_EXCEL = "data/resultados.xlsx"

LOG_FILE = "logs/automation.log"

GOOGLE_MAPS_URL = "https://www.google.com/maps"

# Estratégia padrão de scraping
# Opções: "selenium-basic", "selenium-human", "google-places-api", "web-scraping-advanced", "web-scraping-realista", "playwright"
DEFAULT_STRATEGY = "web-scraping-realista"

# Google Maps API Key
# Para usar a estratégia "google-places-api":
# 1. Acesse https://console.cloud.google.com/
# 2. Crie um projeto
# 3. Ative "Maps JavaScript API" e "Places API"
# 4. Crie uma credencial (API Key)
# 5. Configure BILLING na conta (Free Trial requer cartão de crédito)
# 6. Defina em .env: GOOGLE_MAPS_API_KEY="sua_chave_aqui"
#
# Nota: A API funciona perfeitamente, falta apenas a chave válida com billing ativo
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "").strip()

if not GOOGLE_MAPS_API_KEY:
    pass

# Seletores do Google Maps
SEARCH_INPUT_ID = "searchboxinput"
SEARCH_BUTTON_ID = "searchbox-searchbutton"
RESULTS_FEED_XPATH = "//div[@role='feed']"
RESULT_ITEM_XPATH = "//div[@role='listitem']"


