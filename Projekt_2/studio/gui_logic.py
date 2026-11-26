"""Walidacja ustawień i dynamiczne listy kolumn dla warstwy GUI."""

# Importuje funkcje matematyczne, w tym sprawdzanie skończoności liczby.
import math

# Importuje Pandas (pd) do tabel DataFrame, statystyk i CSV.
import pandas as pd

# Ustawia mapowanie polskich etykiet GUI na identyfikatory wykresów w CHART_TYPES.
CHART_TYPES = {

    'Histogram': 'histogram',

    'Punktowy (scatter)': 'scatter',

    'Pudełkowy (box)': 'box',

    'Słupkowy (bar)': 'bar',

    'Macierz korelacji': 'correlation'

}



# Zwraca dwie listy dopuszczalnych kolumn X i Y.
def chart_columns(session, kind, source='current'):

    # Ustawia tabelę danych Pandas (DataFrame) w df.
    df = session._source(source)

    # Tworzy pustą kolekcję: listę niestałych kolumn liczbowych.
    numeric = []

    # Pętla for: dla każdego elementu z df.columns podstawia column i wykonuje blok.
    for column in df.columns:

        # Sprawdzamy, czy kolumna ma typ liczbowy.
        if not pd.api.types.is_numeric_dtype(df[column]):

            # Tekstowa kolumna nie nadaje się na oś liczbową — przechodzimy do następnej.
            continue

        # notna tworzy maskę niepustych wartości, any sprawdza, czy występuje chociaż jedna.
        has_data = df[column].notna().any()

        # nunique liczy różne niepuste wartości; wynik > 1 oznacza zmienność.
        if has_data and df[column].nunique(dropna=True) > 1:

            # Dopisujemy nazwę dopuszczalnej kolumny do listy.
            numeric.append(str(column))

    # Macierz korelacji analizuje wszystkie odpowiednie kolumny liczbowe.
    if kind == 'correlation':

        # Zwraca wynik do miejsca, z którego wywołano funkcję: ([], []).
        return ([], [])

    # Wykres słupkowy zlicza wystąpienia kategorii.
    if kind == 'bar':

        # Tworzy pustą kolekcję: listę kolumn, które zawierają dane.
        categories = []

        # Pętla for: dla każdego elementu z df.columns podstawia column i wykonuje blok.
        for column in df.columns:

            # Wykonuje poniższy blok tylko wtedy, gdy df[column].notna().any().
            if df[column].notna().any():

                # Dodaje element na końcu listy (categories).
                categories.append(str(column))

        # Zwraca wynik do miejsca, z którego wywołano funkcję: (categories, []).
        return (categories, [])

    # Wykres punktowy wymaga dwóch kolumn liczbowych.
    if kind == 'scatter':

        # Zwraca wynik do miejsca, z którego wywołano funkcję: (numeric, numeric).
        return (numeric, numeric)

    # Wykonuje poniższy blok tylko wtedy, gdy kind in ('histogram', 'box').
    if kind in ('histogram', 'box'):

        # Zwraca wynik do miejsca, z którego wywołano funkcję: (numeric, []).
        return (numeric, [])

    # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
    raise ValueError('Nieznany rodzaj wykresu.')



# Zamienia tekst na liczbę skończoną; obsługuje przecinek dziesiętny.
def parse_number(value, label):

    # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
    try:

        # Pobiera lub oblicza liczbę po konwersji tekstu i zapisuje w n.
        n = float(value.strip().replace(',', '.'))

    # Obsługuje (AttributeError, ValueError) zamiast przerywać działanie bez komunikatu.
    except (AttributeError, ValueError) as exc:

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError(f'{label}: wpisz poprawną liczbę.') from exc

    # Wykonuje poniższy blok tylko wtedy, gdy not math.isfinite(n).
    if not math.isfinite(n):

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError(f'{label}: wymagana jest skończona liczba.')

    # Zwraca wynik do miejsca, z którego wywołano funkcję: n.
    return n

