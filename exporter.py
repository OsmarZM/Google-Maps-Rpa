from __future__ import annotations

import json
from pathlib import Path
from typing import List, Dict

import pandas as pd


def export_json(data: List[Dict], path: str, logger) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    logger.info("Arquivo JSON gerado em %s", path)


def export_excel(data: List[Dict], path: str, logger) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(data)
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Resultados")
        sheet = writer.sheets["Resultados"]
        for col_cells in sheet.columns:
            col_letter = col_cells[0].column_letter
            sheet.column_dimensions[col_letter].width = 25

    logger.info("Arquivo Excel gerado em %s", path)
