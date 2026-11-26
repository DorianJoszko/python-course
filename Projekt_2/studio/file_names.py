"""Schemat nazw i bezkolizyjny, atomowy eksport wykresów."""

# Importuje funkcje systemowe, m.in. rozpoznanie Windows i zapis na dysk.
import os

# Importuje Path do wygodnej pracy ze ścieżkami.
from pathlib import Path

# Ustawia zbiór nazw zarezerwowanych przez Windows w _RESERVED.
_RESERVED = {'CON', 'PRN', 'AUX', 'NUL'}

# Pętla for: dla każdego elementu z range(1, 10) podstawia number i wykonuje blok.
for number in range(1, 10):

    # Dodaje element (_RESERVED).
    _RESERVED.add('COM' + str(number))

    # Dodaje element (_RESERVED).
    _RESERVED.add('LPT' + str(number))



# Zamienia znaki niedozwolone w Windows i sprawdza nazwę pliku.
def clean_filename(name):

    # Lista znaków, których Windows nie dopuszcza w nazwach plików.
    forbidden = '<>:"/\\|?*'

    # Budujemy poprawioną nazwę znak po znaku, zamiast używać wyrażeń regularnych.
    cleaned = ''

    # strip() usuwa białe znaki na początku i na końcu nazwy.
    for character in name.strip():

        # ord zwraca kod znaku; kody poniżej 32 to znaki sterujące.
        if character in forbidden or ord(character) < 32:

            # Niedozwolony znak zastępujemy podkreśleniem.
            cleaned += '_'

        # Zwykłych znaków, w tym polskich liter, nie zmieniamy.
        else:

            # Dopisujemy prawidłowy znak do wyniku.
            cleaned += character

    # Windows nie dopuszcza kropki ani spacji na końcu nazwy.
    cleaned = cleaned.rstrip(' .')

    # Wykonuje poniższy blok tylko wtedy, gdy not cleaned or cleaned in {'.', '..'}.
    if not cleaned or cleaned in {'.', '..'}:

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError('Nazwa pliku nie może być pusta.')

    # Wykonuje poniższy blok tylko wtedy, gdy cleaned.split('.')[0].upper() in _RESERVED.
    if cleaned.split('.')[0].upper() in _RESERVED:

        # Ustawia nazwę po usunięciu niedozwolonych znaków w cleaned.
        cleaned = '_' + cleaned

    # Zwraca wynik do miejsca, z którego wywołano funkcję: cleaned[:150].rstrip(' .').
    return cleaned[:150].rstrip(' .')



# Buduje nazwę z typu, źródła oraz użytych kolumn X/Y.
def automatic_name(kind, source, x='', y=''):

    # Ustawia słownik tłumaczący typ wykresu na składnik nazwy w kinds.
    kinds = {

        'histogram': 'histogram',

        'scatter': 'scatter',

        'box': 'box',

        'bar': 'bar',

        'correlation': 'korelacja'

    }

    # Wykonuje poniższy blok tylko wtedy, gdy kind not in kinds or source not in {'raw', 'current'}.
    if kind not in kinds or source not in {'raw', 'current'}:

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError('Nieobsługiwane parametry nazwy wykresu.')

    # Ustawia części automatycznej nazwy pliku w parts.
    parts = [kinds[kind], source]

    # Wykonuje poniższy blok tylko wtedy, gdy kind != 'correlation'.
    if kind != 'correlation':

        # Bez kolumny X nie da się utworzyć nazwy danego wykresu.
        if not x:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Brak kolumny X.')

        # Dodaje element na końcu listy (parts).
        parts.append(clean_filename(x))

    # Wykres punktowy wymaga dwóch kolumn liczbowych.
    if kind == 'scatter':

        # Scatter wymaga również kolumny Y.
        if not y:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Brak kolumny Y.')

        # Dodaje element na końcu listy (parts).
        parts.append(clean_filename(y))

    # Zwraca wynik do miejsca, z którego wywołano funkcję: '-'.join(parts).
    return '-'.join(parts)



# Wybiera nazwę własną, a gdy pole jest puste — automatyczną.
def export_base(custom, kind, source, x='', y=''):

    # Przypisuje do custom wartość potrzebną w następnych instrukcjach.
    custom = (custom or '').strip()

    # Pusta nazwa własna oznacza użycie automatycznego schematu.
    if not custom:

        # Zwraca wynik do miejsca, z którego wywołano funkcję: automatic_name(kind, source, x, y).
        return automatic_name(kind, source, x, y)

    # Wykonuje poniższy blok tylko wtedy, gdy custom.lower().endswith(('.png', '.pdf')).
    if custom.lower().endswith(('.png', '.pdf')):

        # Przypisuje do custom wartość potrzebną w następnych instrukcjach.
        custom = custom.rsplit('.', 1)[0]

    # Zwraca wynik do miejsca, z którego wywołano funkcję: clean_filename(custom).
    return clean_filename(custom)



# Szuka pierwszej niezajętej nazwy, dodając kolejne numery.
def next_free_path(directory, basename, fmt):

    # Pobiera lub oblicza katalog docelowy i zapisuje w directory.
    directory = Path(directory)

    # Ustawia nazwę bez rozszerzenia w base.
    base = clean_filename(basename)

    # Ustawia format pliku (png/pdf) w fmt.
    fmt = fmt.lower().lstrip('.')

    # Wykonuje poniższy blok tylko wtedy, gdy fmt not in {'png', 'pdf'}.
    if fmt not in {'png', 'pdf'}:

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError('Dostępne formaty: PNG i PDF.')

    # Ustawia licznik kolejnych nazw w index.
    index = 0

    # Powtarza instrukcje aż do jawnego zakończenia przez break lub return.
    while True:

        # Pierwsza próba zapisu nie ma numeru w nawiasie.
        if index == 0:

            # Ustawia nazwę pliku lub tekstową nazwę wykresu w name.
            name = base + '.' + fmt

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Ustawia nazwę pliku lub tekstową nazwę wykresu w name.
            name = base + '(' + str(index) + ').' + fmt

        # Ustawia kolejną proponowaną ścieżkę w candidate.
        candidate = directory / name

        # Jeśli ścieżka jest wolna, można ją zaproponować do zapisu.
        if not candidate.exists():

            # Zwraca wynik do miejsca, z którego wywołano funkcję: candidate.
            return candidate

        # Zwiększa licznik index o 1.
        index += 1



# Zapisuje figurę bez nadpisywania wcześniejszych plików.
def save_unique(fig, chosen_path, fmt):

    """Zapis ekskluzywny: wybrana nazwa lub następna wolna (1), (2)..."""

    # Ustawia format pliku (png/pdf) w fmt.
    fmt = fmt.lower()

    # Wykonuje poniższy blok tylko wtedy, gdy fmt not in ('png', 'pdf').
    if fmt not in ('png', 'pdf'):

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError('Nieobsługiwany format.')

    # Pobiera lub oblicza ścieżkę wskazaną przez użytkownika i zapisuje w chosen.
    chosen = Path(chosen_path)

    # Wykonuje poniższy blok tylko wtedy, gdy not chosen.parent.is_dir().
    if not chosen.parent.is_dir():

        # Zgłasza wyjątek FileNotFoundError; wywołujący może go przechwycić przez except.
        raise FileNotFoundError(f'Brak katalogu: {chosen.parent}')

    # Wykonuje poniższy blok tylko wtedy, gdy chosen.suffix.lower() in ('.png', '.pdf').
    if chosen.suffix.lower() in ('.png', '.pdf'):

        # Ustawia nazwę pliku bez rozszerzenia w stem.
        stem = chosen.stem

    # W przeciwnym przypadku wykonuje alternatywną gałąź.
    else:

        # Ustawia nazwę pliku bez rozszerzenia w stem.
        stem = chosen.name

    # Ustawia nazwę pliku bez rozszerzenia w stem.
    stem = clean_filename(stem)

    # Rozdzielamy nazwę przy ostatnim otwierającym nawiasie, np. test(2).
    prefix, separator, ending = stem.rpartition('(')

    # Domyślnie rdzeń rodziny to cała nazwa bez rozszerzenia.
    family = stem

    # Rozpoznajemy końcówkę z cyframi w nawiasie; isdecimal sprawdza cyfry dziesiętne.
    if prefix and separator and ending.endswith(')') and ending[:-1].isdecimal():

        # Odrzucamy istniejący numer, żeby nie tworzyć test(1)(1).png.
        family = prefix

    # Ustawia ścieżkę docelową zapisu w target.
    target = chosen.parent / (stem + '.' + fmt)

    # Wykonuje poniższy blok tylko wtedy, gdy target.exists().
    if target.exists():

        # Pobiera lub oblicza ścieżkę docelową zapisu i zapisuje w target.
        target = next_free_path(chosen.parent, family, fmt)

    # Powtarza instrukcje aż do jawnego zakończenia przez break lub return.
    while True:

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Otwiera plik; with automatycznie zamknie uchwyt po wyjściu z bloku. Tryb xb tworzy nowy plik
            # wyłącznie, gdy nie istnieje.
            with target.open('xb') as handle:

                # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
                try:

                    # Zapisuje figurę do wybranego formatu (fig).
                    fig.savefig(handle, format=fmt, dpi=160, bbox_inches='tight')

                    # Opróżnia bufor zapisu pliku (handle).
                    handle.flush()

                    # Zleca systemowi zapis danych pliku na dysk (os).
                    os.fsync(handle.fileno())

                # Obsługuje BaseException zamiast przerywać działanie bez komunikatu.
                except BaseException:

                    # Zamyka uchwyt pliku (handle).
                    handle.close()

                    # Usuwa niepełny plik po nieudanym zapisie (target).
                    target.unlink(missing_ok=True)

                    # Przekazuje obsługiwany wyjątek dalej po wykonaniu sprzątania.
                    raise

            # Zwraca wynik do miejsca, z którego wywołano funkcję: target.
            return target

        # Obsługuje FileExistsError zamiast przerywać działanie bez komunikatu.
        except FileExistsError:

            # Pobiera lub oblicza ścieżkę docelową zapisu i zapisuje w target.
            target = next_free_path(chosen.parent, family, fmt)

