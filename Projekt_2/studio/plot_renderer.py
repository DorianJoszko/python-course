"""Obsługa rysowania w istniejącej figurze GUI — podgląd i eksport."""



# Pandas pozwala sprawdzić, czy wybrane kolumny są liczbowe.
import pandas as pd

# Nie powtarzamy rysowania: korzystamy z funkcji z modułu plots.py.
from .plots import correlation_table, draw_basic_axes, draw_correlation_axes





# Otrzymujemy figurę, sesję, typ wykresu, kolumny, źródło i opcjonalny tytuł.
def draw_on_figure(fig, session, kind, x='', y='', source='current', title=''):

    # Pobieramy wybrane źródło danych (raw albo current).
    df = session._source(source)

    # Odrzucamy nieznane typy wykresów.
    if kind not in ('histogram', 'scatter', 'box', 'bar', 'correlation'):

        # ValueError zostanie przechwycony przez GUI i pokazany użytkownikowi.
        raise ValueError('Nieznany typ wykresu.')



    # Macierz korelacji analizuje wszystkie odpowiednie kolumny, bez wyboru X/Y.
    if kind == 'correlation':

        # Obliczamy ją przed wyczyszczeniem podglądu, aby błąd nie usunął starego rysunku.
        corr = correlation_table(session, source)

    # Pozostałe wykresy wymagają sprawdzenia wybranych kolumn.
    else:

        # X musi być niepustą nazwą istniejącej kolumny.
        if not x or x not in df:

            # Zgłaszamy błąd wyboru X.
            raise ValueError('Niepoprawna kolumna X.')

        # Dodatkowo sprawdzamy Y dla wykresu punktowego.
        if kind == 'scatter' and (not y or y not in df):

            # Zgłaszamy błąd wyboru Y.
            raise ValueError('Dla wykresu punktowego wymagana jest kolumna Y.')

        # Te trzy rodzaje wymagają niestałych kolumn liczbowych.
        if kind in ('histogram', 'scatter', 'box'):

            # Zawsze sprawdzamy kolumnę X.
            columns = [x]

            # Scatter potrzebuje również kolumny Y.
            if kind == 'scatter':

                # Dopisujemy nazwę drugiej kolumny do listy.
                columns.append(y)

            # Dla każdej używanej kolumny wykonujemy walidację.
            for col in columns:

                # Typ musi być liczbowy, a liczba różnych niepustych wartości co najmniej 2.
                if not pd.api.types.is_numeric_dtype(df[col]) or df[col].dropna().nunique() < 2:

                    # Nie pozwalamy rysować danych tekstowych ani stałych.
                    raise ValueError(f'Kolumna {col} musi być liczbowa i niestała.')

        # Wykres słupkowy musi mieć choć jedną niepustą kategorię.
        if kind == 'bar' and df[x].dropna().empty:

            # Zgłaszamy brak danych do rysowania.
            raise ValueError('Kolumna kategorii nie ma danych.')

        # Dla scatter musi istnieć co najmniej jedna kompletna para X/Y.
        if kind == 'scatter' and df[[x, y]].dropna().empty:

            # Informujemy o braku kompletnych par.
            raise ValueError('Brak kompletnych par X/Y.')



    # Dopiero po udanej walidacji usuwamy wszystkie osie figury, w tym colorbar.
    # Figure i FigureCanvasTkAgg w GUI pozostają tymi samymi obiektami.
    fig.clear()

    # Tworzymy świeży obszar osi wewnątrz tej samej figury.
    ax = fig.add_subplot(111)

    # Wybieramy wspólną funkcję odpowiednią do macierzy korelacji.
    if kind == 'correlation':

        # Zachowujemy pionowe etykiety i opcjonalny tytuł w GUI.
        draw_correlation_axes(ax, corr, source, title, rotate_labels=True)

    # Dla pozostałych wykresów wywołujemy wspólny renderer z plots.py.
    else:

        # Argumenty rysowania i wygląd pozostają identyczne jak wcześniej.
        draw_basic_axes(ax, df, kind, x, y, source, title)

    # Dopasowujemy marginesy figury do nowych osi.
    fig.tight_layout()

    # Zwracamy tę samą figurę, nie tworząc nowego canvasu.
    return fig

