"""Lightweight Tableau Hyper API reader/writer helpers for EpiScope 360."""
from __future__ import annotations
import datetime as dt
import math
from pathlib import Path
from typing import Iterable, List, Optional, Tuple
import pandas as pd
from tableauhyperapi import (
    Connection, CreateMode, HyperProcess, Inserter, Nullability,
    SqlType, TableDefinition, TableName, Telemetry,
)

DEFAULT_LOG_DIR = Path("automation") / "hyper_logs"

def _ensure_log_dir(log_dir: Optional[Path] = None) -> str:
    target = Path(log_dir) if log_dir else DEFAULT_LOG_DIR
    target.mkdir(parents=True, exist_ok=True)
    return str(target.resolve())

def inspect_hyper(hyper_path: str | Path, log_dir: Optional[Path] = None) -> dict:
    path = Path(hyper_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Hyper extract not found: {path}")
    info = {"path": str(path), "size_bytes": path.stat().st_size, "schemas": {}}
    with HyperProcess(telemetry=Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU,
                      parameters={"log_dir": _ensure_log_dir(log_dir)}) as hyper:
        with Connection(endpoint=hyper.endpoint, database=str(path)) as conn:
            for schema in conn.catalog.get_schema_names():
                sname = schema.name.unescaped
                tables_info = {}
                for tbl in conn.catalog.get_table_names(schema):
                    tdef = conn.catalog.get_table_definition(tbl)
                    cnt = conn.execute_scalar_query(f"SELECT COUNT(*) FROM {tbl}")
                    tables_info[tbl.name.unescaped] = {
                        "row_count": int(cnt),
                        "columns": [{"name": c.name.unescaped, "type": str(c.type), "nullability": str(c.nullability)} for c in tdef.columns],
                    }
                info["schemas"][sname] = tables_info
    return info

def read_hyper_table(hyper_path: str | Path, schema: str = "Extract", table: str = "Extract", log_dir: Optional[Path] = None) -> pd.DataFrame:
    path = Path(hyper_path).resolve()
    tbl_name = TableName(schema, table)
    with HyperProcess(telemetry=Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU,
                      parameters={"log_dir": _ensure_log_dir(log_dir)}) as hyper:
        with Connection(endpoint=hyper.endpoint, database=str(path)) as conn:
            tdef = conn.catalog.get_table_definition(tbl_name)
            cols = [c.name.unescaped for c in tdef.columns]
            rows = conn.execute_list_query(f"SELECT * FROM {tbl_name}")
    return pd.DataFrame(rows, columns=cols)

def _infer_kind(series: pd.Series, col_name: str) -> str:
    if col_name == "Date_reported" or col_name.lower().endswith("date") or col_name.lower().endswith("cutoff") or col_name.lower().endswith("observation"):
        return "date"
    if pd.api.types.is_bool_dtype(series):
        return "bool"
    if pd.api.types.is_integer_dtype(series):
        return "int"
    if pd.api.types.is_float_dtype(series):
        return "float"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"
    return "text"

def write_dataframe_to_hyper(
    df: pd.DataFrame, hyper_path: str | Path, schema: str = "Extract", table: str = "Extract",
    date_cols: Optional[Iterable[str]] = None, int_cols: Optional[Iterable[str]] = None,
    float_cols: Optional[Iterable[str]] = None, bool_cols: Optional[Iterable[str]] = None,
    log_dir: Optional[Path] = None,
) -> dict:
    out_path = Path(hyper_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    dset, iset, fset, bset = set(date_cols or []), set(int_cols or []), set(float_cols or []), set(bool_cols or [])
    kind_map = {"date": SqlType.date(), "int": SqlType.big_int(), "float": SqlType.double(), "bool": SqlType.bool(), "text": SqlType.text()}
    columns, col_types = [], []
    for col in df.columns:
        if col in dset: k = "date"
        elif col in iset: k = "int"
        elif col in fset: k = "float"
        elif col in bset: k = "bool"
        else: k = _infer_kind(df[col], col)
        col_types.append(k)
        columns.append(TableDefinition.Column(col, kind_map[k], Nullability.NULLABLE))
    tbl_name = TableName(schema, table)
    tdef = TableDefinition(tbl_name, columns)

    def _conv(val, k: str):
        if val is None: return None
        try:
            if pd.isna(val): return None
        except Exception:
            pass
        if k == "date":
            if isinstance(val, dt.date) and not isinstance(val, dt.datetime): return val
            return pd.to_datetime(val).date()
        if k == "int": return int(round(float(val)))
        if k == "float":
            f = float(val)
            return None if (math.isnan(f) or math.isinf(f)) else f
        if k == "bool": return bool(val)
        s = str(val)
        return s if s != "" else None

    rows: List[Tuple] = [tuple(_conv(v, k) for v, k in zip(tup, col_types)) for tup in df.itertuples(index=False, name=None)]
    with HyperProcess(telemetry=Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU,
                      parameters={"log_dir": _ensure_log_dir(log_dir)}) as hyper:
        with Connection(endpoint=hyper.endpoint, database=str(out_path), create_mode=CreateMode.CREATE_AND_REPLACE) as conn:
            conn.catalog.create_schema_if_not_exists(schema)
            conn.catalog.create_table(tdef)
            with Inserter(conn, tdef) as ins:
                ins.add_rows(rows)
                ins.execute()
            cnt = int(conn.execute_scalar_query(f"SELECT COUNT(*) FROM {tbl_name}"))
    return {"path": str(out_path), "schema": schema, "table": table, "row_count": cnt, "columns": list(df.columns), "size_bytes": out_path.stat().st_size}
