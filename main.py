from __future__ import annotations

import argparse
import sys
import io
import time

# Forçar UTF-8 para output em Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from config import SEARCH_TYPES, OUTPUT_JSON, OUTPUT_EXCEL, LOG_FILE, DEFAULT_STRATEGY
from exporter import export_excel, export_json
from logger import setup_logger
from scraper import ScraperFactory
from utils import format_duration
from interface import (
    use_default_config,
    interactive_custom_config,
    get_headless_for_default,
    get_scraper_strategy,
    clear_screen,
    print_header,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Google Maps RPA - Automação de coleta de estabelecimentos",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Exemplos:\n  python main.py\n  python main.py --quick\n  python main.py --headless\n  python main.py --quick --headless",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Usa configurações padrão sem interação",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Executa em modo headless (sem interface do navegador)",
    )
    return parser.parse_args()


def show_config_summary(
    location: str,
    radius: float,
    place_types: list[str],
    headless: bool,
    max_results: int,
    strategy: str,
    strategy_name: str,
):
    print("\n" + "=" * 70)
    print("📋 RESUMO DA CONFIGURAÇÃO".center(70))
    print("=" * 70)
    print(f"📍 Localização: {location}")
    print(f"📏 Raio: {radius} KM")
    print(f"🏢 Tipos: {', '.join(place_types)}")
    print(f"📊 Máximo por tipo: {max_results}")
    print(f"🎬 Modo headless: {'Sim' if headless else 'Não'}")
    print(f"⚙️  Estratégia: {strategy_name}")
    print("=" * 70 + "\n")


def main() -> int:
    args = parse_args()
    logger = setup_logger(LOG_FILE)

    start_time = time.time()
    logger.info("=" * 70)
    logger.info("Início da automação Google Maps RPA")
    logger.info("=" * 70)

    all_results = []

    try:
        # Obter estratégias disponíveis
        strategies = ScraperFactory.list_strategies()

        if args.quick:
            # Modo rápido - usa tudo padrão
            location = "São Paulo"
            radius = 5.0
            place_types = SEARCH_TYPES
            max_results = 20
            headless = args.headless
            strategy = DEFAULT_STRATEGY
            logger.info("Modo rápido ativado | Estratégia: %s", strategy)
        else:
            # Modo interativo
            clear_screen()
            print_header()

            use_default = use_default_config()

            if use_default:
                # Usar config.py padrão
                location = "São Paulo"
                radius = 5.0
                place_types = SEARCH_TYPES
                max_results = 20
                headless = args.headless if args.headless else get_headless_for_default()
                strategy = get_scraper_strategy(strategies)

                logger.info("Modo padrão (config.py) | Local: %s | Estratégia: %s", location, strategy)
            else:
                # Customizar filtros
                location, radius, place_types, headless, max_results = interactive_custom_config()
                if args.headless:
                    headless = True
                strategy = get_scraper_strategy(strategies)

        strategy_name = strategies[strategy]["name"]
        show_config_summary(location, radius, place_types, headless, max_results, strategy, strategy_name)

        logger.info("Configuração:")
        logger.info("  📍 Local: %s", location)
        logger.info("  📏 Raio: %.1f KM", radius)
        logger.info("  🏢 Tipos: %s", ", ".join(place_types))
        logger.info("  📊 Máximo por tipo: %s", max_results)
        logger.info("  🎬 Headless: %s", headless)
        logger.info("  ⚙️  Estratégia: %s", strategy_name)

        # Criar instância da estratégia
        scraper = ScraperFactory.get_scraper(strategy, logger)
        logger.info("Estratégia carregada: %s", strategy_name)

        print("⏳ Iniciando coleta...\n")

        for place_type in place_types:
            logger.info("Iniciando busca por: %s", place_type)
            print(f"🔍 Buscando: {place_type} em {location}...")

            data = scraper.collect(
                place_type=place_type,
                location=location,
                radius=radius,
                max_results=max_results,
            )
            all_results.extend(data)
            logger.info("Concluído: %s (%s registros)", place_type, len(data))
            print(f"   ✅ {len(data)} registros encontrados\n")

        if not all_results:
            logger.warning("Nenhum resultado coletado")
            print("⚠️  Nenhum resultado foi coletado. Verifique a localização e tente novamente.")
            return 1

        logger.info("Exportando dados...")
        print("💾 Exportando dados...")
        export_json(all_results, OUTPUT_JSON, logger)
        export_excel(all_results, OUTPUT_EXCEL, logger)

        elapsed = time.time() - start_time
        logger.info("=" * 70)
        logger.info("Total de registros coletados: %s", len(all_results))
        logger.info("Tempo total de execução: %s", format_duration(elapsed))
        logger.info("Automação finalizada com sucesso")
        logger.info("=" * 70)

        print("\n" + "=" * 70)
        print("✅ COLETA CONCLUÍDA COM SUCESSO!".center(70))
        print("=" * 70)
        print(f"📊 Total de registros: {len(all_results)}")
        print(f"⏱️  Tempo total: {format_duration(elapsed)}")
        print(f"📁 JSON: {OUTPUT_JSON}")
        print(f"📁 Excel: {OUTPUT_EXCEL}")
        print("=" * 70 + "\n")
        return 0

    except KeyboardInterrupt:
        logger.warning("Automação interrompida pelo usuário")
        print("\n⚠️  Automação interrompida!")
        return 130
    except Exception as exc:
        logger.error("Erro fatal na automação: %s", exc, exc_info=True)
        print(f"\n❌ Erro: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
