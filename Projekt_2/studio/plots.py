"""Rysowanie wykresów i obliczanie korelacji (laboratorium 7)."""



# Pandas służy do sprawdzania typów danych i przetwarzania tabel.
import pandas as pd

# Seaborn dostarcza gotowe funkcje rysowania wykresów statystycznych.
import seaborn as sns

# Figure to obiekt Matplotlib, który zawiera osie, tytuł i rysunek.
from matplotlib.figure import Figure





# Wspólne rysowanie czterech typów wykresu w trybie konsolowym i w GUI.
# Funkcja otrzymuje już przygotowane osie i zweryfikowane dane.
def draw_basic_axes(ax, frame, kind, x, y, source, title, console=False):

    # Histogram pokazuje liczbę wartości w kolejnych przedziałach.
    if kind == 'histogram':

        # Pomijamy NaN i dzielimy wartości na 30 przedziałów (bins).
        sns.histplot(frame[x].dropna(), bins=30, ax=ax, color='#2563eb')

        # xlabel i ylabel to podpisy odpowiednio osi X i Y.
        ax.set(xlabel=x, ylabel='Liczba rekordów')



    # Scatter pokazuje każdą kompletną parę wartości X i Y jako punkt.
    elif kind == 'scatter':

        # Wyciągamy tylko dwie wskazane kolumny i pomijamy niekompletne pary.
        points = frame[[x, y]].dropna()

        # W trybie konsolowym zachowujemy wcześniejszą kontrolę pustych par.
        if console and points.empty:

            # Zgłaszamy błąd, gdy nie ma czego narysować.
            raise ValueError('Brak kompletnych par obserwacji X/Y.')

        # s to rozmiar punktów, a alpha to ich przezroczystość.
        sns.scatterplot(data=points, x=x, y=y, ax=ax, s=15, alpha=0.45)

        # Tryb konsolowy jawnie ustawia opisy osi, GUI robi to przez Seaborn.
        if console:

            # Podpisujemy osie nazwami wybranych kolumn.
            ax.set(xlabel=x, ylabel=y)



    # Boxplot pokazuje kwartyle, medianę, wąsy i obserwacje odstające.
    elif kind == 'box':

        # Przekazujemy jedną kolumnę liczbową na pionową oś Y.
        sns.boxplot(y=frame[x], ax=ax, color='#93c5fd')

        # Ustawiamy podpisy osi.
        ax.set(xlabel='Rozkład wartości', ylabel=x)



    # Pozostałym dopuszczonym typem jest bar — wykres liczebności kategorii.
    else:

        # Pomijamy brakujące wartości.
        valid = frame[x].dropna()

        # Zachowujemy pierwotną walidację trybu konsolowego.
        if console and valid.empty:

            # Zgłaszamy błąd, gdy nie ma żadnej kategorii.
            raise ValueError('Kolumna słupkowa jest pusta.')

        # Zamieniamy wartości na tekst, zliczamy je i wybieramy 15 najczęstszych.
        counts = valid.astype(str).value_counts().head(15)

        # Nazwy kategorii są na X, a liczby wystąpień na Y.
        sns.barplot(x=counts.index, y=counts.values, ax=ax, color='#2563eb')

        # Podpisujemy osie.
        ax.set(xlabel=x, ylabel='Liczba rekordów')

        # Obracamy etykiety kategorii o 35 stopni, żeby się mniej nakładały.
        ax.tick_params(axis='x', rotation=35)



    # Jeżeli nie podano własnego tytułu, budujemy standardowy tytuł.
    if not title:

        # capitalize() zmienia pierwszą literę nazwy rodzaju wykresu na wielką.
        title = f'{kind.capitalize()}: {x}'

        # Kolumnę Y dopisujemy tylko wtedy, gdy została przekazana.
        if y:

            # += dopisuje tekst do dotychczasowego tytułu.
            title += f' vs {y}'

        # Na końcu dopisujemy źródło danych (raw lub current).
        title += f' ({source})'

    # Wyświetlamy własny albo zbudowany przed chwilą tytuł.
    ax.set_title(title)

    # Dodajemy delikatne poziome linie pomocnicze.
    ax.grid(axis='y', alpha=0.18)





# Funkcja zachowuje wcześniejszy interfejs używany przez main.py i testy Lab 7.
def make_figure(session, kind, x, y=None, source='current', title=None):

    # Pobieramy wybrane źródło danych z sesji.
    frame = session._source(source)

    # Akceptujemy wyłącznie cztery rodzaje zwykłych wykresów.
    if kind not in ('histogram', 'scatter', 'box', 'bar'):

        # ValueError oznacza nieprawidłową wartość argumentu.
        raise ValueError('Rodzaj wykresu: histogram, scatter, box, bar.')

    # Sprawdzamy, czy wskazana kolumna X istnieje w zbiorze.
    if x not in frame.columns:

        # !r w f-stringu pokazuje reprezentację nazwy razem z cudzysłowami.
        raise ValueError(f'Nie istnieje kolumna {x!r}.')

    # Wykres punktowy wymaga także istniejącej kolumny Y.
    if kind == 'scatter' and (not y or y not in frame.columns):

        # Zatrzymujemy funkcję z komunikatem.
        raise ValueError('Scatter wymaga istniejącej kolumny Y.')

    # Tworzymy osobną figurę konsolową: 8 × 5 cali, 110 DPI.
    fig = Figure(figsize=(8, 5), dpi=110)

    # 111 oznacza siatkę 1 × 1 i pierwsze (jedyne) pole wykresu.
    ax = fig.add_subplot(111)

    # Histogram, scatter i boxplot muszą otrzymać niestałe dane liczbowe.
    if kind in ('histogram', 'scatter', 'box'):

        # Zaczynamy od sprawdzenia kolumny X.
        cols = [x]

        # Scatter wymaga też sprawdzenia kolumny Y.
        if kind == 'scatter':

            # append dopisuje element na końcu listy.
            cols.append(y)

        # Sprawdzamy każdą z używanych kolumn.
        for col in cols:

            # is_numeric_dtype zwraca True dla liczbowego typu kolumny.
            if not pd.api.types.is_numeric_dtype(frame[col]):

                # Odrzucamy kolumnę tekstową.
                raise ValueError(f'Wykres {kind} wymaga kolumn liczbowych: {col}.')

            # Konwertujemy wartości na liczby i odrzucamy braki.
            valid = pd.to_numeric(frame[col], errors='coerce').dropna()

            # Pusta kolumna nie nadaje się do rysowania.
            if valid.empty:

                # Informujemy, której kolumny dotyczy problem.
                raise ValueError(f'Brak wartości liczbowych w kolumnie {col}.')

            # nunique liczy różne wartości; 0 lub 1 oznacza brak zmienności.
            if valid.nunique() < 2:

                # Informujemy użytkownika, że trzeba wybrać inną zmienną.
                raise ValueError(f'Kolumna {col} jest stała; wybierz zmienną o różnych wartościach.')

    # Korzystamy ze wspólnej funkcji rysującej (console=True zachowuje zachowanie Lab 7).
    draw_basic_axes(ax, frame, kind, x, y, source, title, console=True)

    # Dopasowujemy marginesy do wykresu i podpisów.
    fig.tight_layout()

    # Zwracamy figurę, którą można zapisać jako PNG lub PDF.
    return fig





# Oblicza korelacje Pearsona (nie dowodzą one związku przyczynowego).
def correlation_table(session, source='current'):

    # Pobieramy wyłącznie kolumny o typach liczbowych.
    numeric = session._source(source).select_dtypes(include='number')

    # loc[:, ...] oznacza wszystkie wiersze i tylko kolumny spełniające warunek.
    numeric = numeric.loc[:, numeric.nunique(dropna=True) > 1]

    # shape[1] to liczba kolumn — do korelacji potrzeba co najmniej dwóch.
    if numeric.shape[1] < 2:

        # Odrzucamy zbiór, który nie pozwala na taką analizę.
        raise ValueError('Do korelacji potrzebne są dwie niestałe kolumny liczbowe.')

    # corr oblicza współczynniki Pearsona dla par kolumn, pomijając braki parami.
    return numeric.corr(method='pearson')





# Wspólna funkcja rysująca macierz korelacji dla obu trybów programu.
def draw_correlation_axes(ax, corr, source, title=None, rotate_labels=False):

    # annot=True wpisuje liczby do komórek; fmt='.2f' pokazuje dwa miejsca po przecinku.
    # coolwarm oznacza skalę kolorów, center=0 i vmin/vmax ustawiają zakres od -1 do 1.
    sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0, vmin=-1, vmax=1, ax=ax)

    # Jeśli pole tytułu jest puste, używamy standardowego opisu.
    if not title:

        # Ostrzeżenie przypomina, że korelacja nie oznacza przyczynowości.
        title = f'Korelacje Pearsona ({source}) — nie oznaczają przyczynowości'

    # Ustawiamy tytuł macierzy.
    ax.set_title(title)

    # GUI dotychczas obracało etykiety X o 90 stopni; zachowujemy tę różnicę.
    if rotate_labels:

        # Pionowe podpisy ograniczają ich nakładanie się w podglądzie.
        ax.tick_params(axis='x', labelrotation=90)





# Tworzy osobną macierz korelacji dla trybu konsolowego.
def correlation_figure(session, source='current'):

    # Obliczamy macierz wartości.
    corr = correlation_table(session, source)

    # Tworzymy figurę o rozmiarze używanym wcześniej w Lab 7.
    fig = Figure(figsize=(9, 7), dpi=110)

    # Dodajemy jeden obszar osi.
    ax = fig.add_subplot(111)

    # Rysujemy macierz wspólną funkcją; zachowujemy konsolowy układ etykiet.
    draw_correlation_axes(ax, corr, source)

    # Dopasowujemy marginesy.
    fig.tight_layout()

    # Zwracamy gotową figurę.
    return fig

