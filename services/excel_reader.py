# services/excel_reader.py

import pandas as pd
from io import BytesIO
from typing import List, Dict, Any


def read_attendance_excel(file_bytes: bytes) -> List[Dict[str, Any]]:
    """
    Equivalent of n8n 'Extract from File (xls)' with rawData=true
    Returns list of { json: row_dict }
    """

    # Read Excel without headers
    df = pd.read_excel(
        BytesIO(file_bytes),
        header=None,
        dtype=str
    )

    # Replace NaN with empty string
    df = df.fillna("")

    rows = []

    for _, row in df.iterrows():
        row_dict = {}

        for idx, value in enumerate(row):
            key = f"_EMPTY_{idx + 1}"
            row_dict[key] = value.strip() if isinstance(value, str) else value

        rows.append({"json": row_dict})

    return rows
