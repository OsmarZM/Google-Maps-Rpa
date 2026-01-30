from __future__ import annotations

import os
from typing import Tuple


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_header() -> None:
    print("\n" + "=" * 70)
    print("🗺️  GOOGLE MAPS RPA - COLETA DE ESTABELECIMENTOS".center(70))
    print("=" * 70 + "\n")


def use_default_config() -> bool:
    print("\n" + "=" * 70)
    print("⚙️  MODO DE EXECUÇÃO".center(70))
    print("=" * 70)
    print("\n[1] Usar configurações padrão (config.py)")
    print("[2] Customizar filtros (localização, raio, tipos)\n")

    choice = input("Escolha uma opção (1 ou 2): ").strip()

    if choice == "1":
        return True
    elif choice == "2":
        return False
    else:
        print("⚠️  Escolha 1 ou 2!")
        return use_default_config()


def get_location() -> str:
    print("📍 LOCALIZAÇÃO")
    print("-" * 70)
    location = input(
        "Digite a localização (cidade/endereço):\n> "
    ).strip()

    if not location:
        print("⚠️  Localização não pode estar vazia!")
        return get_location()

    return location


def get_radius() -> float:
    print("\n📏 RAIO DE BUSCA")
    print("-" * 70)
    print("Digite o raio em KM (padrão: 5 KM)")
    print("Exemplos: 1, 5, 10, 25")

    try:
        radius_input = input("> ").strip()
        radius = float(radius_input) if radius_input else 5.0

        if radius <= 0:
            print("⚠️  O raio deve ser maior que 0!")
            return get_radius()

        return radius

    except ValueError:
        print("⚠️  Digite um número válido!")
        return get_radius()


def get_place_types() -> list[str]:
    print("\n🏢 TIPOS DE ESTABELECIMENTOS")
    print("-" * 70)

    default_types = ["academia", "restaurante", "sorveteria"]
    print(f"Tipos padrão: {', '.join(default_types)}")
    print("Digite os tipos separados por vírgula ou deixe em branco para usar os padrões")

    custom_input = input("> ").strip()

    if not custom_input:
        return default_types

    types = [t.strip().lower() for t in custom_input.split(",") if t.strip()]

    if not types:
        print("⚠️  Nenhum tipo válido fornecido!")
        return get_place_types()

    return types


def get_headless_mode() -> bool:
    print("\n🎬 MODO DE EXECUÇÃO")
    print("-" * 70)
    print("Deseja executar em modo headless? (sem interface do navegador)")
    print("[1] Sim (recomendado para servidores)")
    print("[2] Não (mostra o navegador)")

    choice = input("> ").strip()

    if choice == "1":
        return True
    elif choice == "2":
        return False
    else:
        print("⚠️  Escolha 1 ou 2!")
        return get_headless_mode()


def get_max_results() -> int:
    print("\n📊 MÁXIMO DE RESULTADOS")
    print("-" * 70)
    print("Digite a quantidade máxima de resultados por tipo (padrão: 20)")
    print("Exemplos: 10, 20, 50")

    try:
        max_input = input("> ").strip()
        max_results = int(max_input) if max_input else 20

        if max_results <= 0:
            print("⚠️  O máximo deve ser maior que 0!")
            return get_max_results()

        return max_results

    except ValueError:
        print("⚠️  Digite um número inteiro válido!")
        return get_max_results()


def confirm_config(
    location: str, radius: float, place_types: list[str], headless: bool, max_results: int
) -> bool:
    print("\n" + "=" * 70)
    print("📋 RESUMO DA CONFIGURAÇÃO".center(70))
    print("=" * 70)
    print(f"📍 Localização: {location}")
    print(f"📏 Raio: {radius} KM")
    print(f"🏢 Tipos: {', '.join(place_types)}")
    print(f"📊 Máximo por tipo: {max_results}")
    print(f"🎬 Modo headless: {'Sim' if headless else 'Não'}")
    print("=" * 70)

    confirm = input("\n✅ Confirma as configurações? (s/n): ").strip().lower()

    return confirm == "s"


def interactive_custom_config() -> Tuple[str, float, list[str], bool, int]:
    clear_screen()
    print_header()

    while True:
        location = get_location()
        radius = get_radius()
        place_types = get_place_types()
        headless = get_headless_mode()
        max_results = get_max_results()

        if confirm_config(location, radius, place_types, headless, max_results):
            print("\n✅ Iniciando coleta em 3 segundos...\n")
            import time

            time.sleep(3)
            return location, radius, place_types, headless, max_results

        clear_screen()
        print_header()
        print("⚙️  Reconfigurando...\n")


def get_headless_for_default() -> bool:
    print("\n🎬 MODO DE EXECUÇÃO")
    print("-" * 70)
    print("Deseja executar em modo headless? (sem interface do navegador)")
    print("[1] Sim (recomendado para servidores)")
    print("[2] Não (mostra o navegador)")

    choice = input("> ").strip()

    if choice == "1":
        return True
    elif choice == "2":
        return False
    else:
        print("⚠️  Escolha 1 ou 2!")
        return get_headless_for_default()


def get_scraper_strategy(strategies: dict) -> str:
    print("\n⚙️  ESTRATÉGIA DE SCRAPING")
    print("-" * 70)
    print("Escolha a estratégia de coleta:\n")

    strategy_list = list(strategies.keys())

    for idx, (key, info) in enumerate(strategies.items(), 1):
        status = info.get('status', '')
        data_type = info.get('data_type', '')
        print(f"[{idx}] {info['name']}")
        print(f"    {info['description']}")
        if status:
            print(f"    Status: {status}")
        if data_type:
            print(f"    {data_type}\n")

    choice = input("Escolha uma estratégia (número): ").strip()

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(strategy_list):
            selected = strategy_list[idx]
            print(f"✓ Estratégia selecionada: {strategies[selected]['name']}")
            return selected
        else:
            print("⚠️  Opção inválida!")
            return get_scraper_strategy(strategies)
    except ValueError:
        print("⚠️  Digite um número válido!")
        return get_scraper_strategy(strategies)

