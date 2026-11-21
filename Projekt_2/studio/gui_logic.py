"""Walidacja ustawień i dynamiczne listy kolumn dla warstwy GUI."""
from __future__ import annotations
import math
import pandas as pd
from .session import DataSession

CHART_TYPES = {'Histogram':'histogram','Punktowy (scatter)':'scatter','Pudełkowy (box)':'box','Słupkowy (bar)':'bar','Macierz korelacji':'correlation'}


def chart_columns(session: DataSession, kind: str, source: str='current') -> tuple[list[str], list[str]]:
    df = session._source(source)
    numeric = [str(c) for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and df[c].notna().any() and df[c].nunique(dropna=True)>1]
    if kind=='correlation': return [],[]
    if kind=='bar': return [str(c) for c in df.columns if df[c].notna().any()],[]
    if kind=='scatter': return numeric,numeric
    if kind in ('histogram','box'): return numeric,[]
    raise ValueError('Nieznany rodzaj wykresu.')


def parse_number(value: str, label: str) -> float:
    try: n=float(value.strip().replace(',','.'))
    except (AttributeError,ValueError) as exc: raise ValueError(f'{label}: wpisz poprawną liczbę.') from exc
    if not math.isfinite(n): raise ValueError(f'{label}: wymagana jest skończona liczba.')
    return n
