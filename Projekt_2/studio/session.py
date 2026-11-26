"""Model sesji i jawne operacje jakości danych (laboratorium 6)."""

# Importuje czytnik CSV respektujący cudzysłowy i separatory.
import csv

# Importuje datetime do czasu wykonania operacji.
from datetime import datetime

# Importuje Path do wygodnej pracy ze ścieżkami.
from pathlib import Path

# Importuje NumPy (np) do obliczeń i wartości NaN.
import numpy as np

# Importuje Pandas (pd) do tabel DataFrame, statystyk i CSV.
import pandas as pd



# Klasa modelu danych: przechowuje oryginał, kopię roboczą i historię.
class DataSession:



    # Konstruktor: przygotowuje stan nowego obiektu (self to bieżący obiekt).
    def __init__(self, raw, audit_log=None):

        # Odrzucamy pustą tabelę lub tabelę bez kolumn (shape[1] = liczba kolumn).
        if raw.empty or raw.shape[1] == 0:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Zbiór nie zawiera rekordów lub kolumn.')

        # deep=True tworzy niezależną kopię oryginału, aby późniejsze zmiany nie dotknęły wejścia.
        self.raw = raw.copy(deep=True)

        # Tworzymy drugą niezależną kopię: tylko current jest modyfikowane przez czyszczenie.
        self.current = self.raw.copy(deep=True)

        # Wykonuje poniższy blok tylko wtedy, gdy audit_log is None.
        if audit_log is None:

            # Tworzy pustą kolekcję: listę wpisów historii operacji.
            self.audit_log = []

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Ustawia listę wpisów historii operacji w self.audit_log.
            self.audit_log = audit_log



    # Metoda klasy: sprawdza strukturę CSV, wczytuje dane i tworzy nową sesję.
    @classmethod

    def from_csv(cls, path):

        # Pobiera lub oblicza ścieżkę pliku lub katalogu i zapisuje w path.
        path = Path(path)

        # Sprawdzamy, czy wskazana ścieżka prowadzi do istniejącego pliku.
        if not path.is_file():

            # Zgłasza wyjątek FileNotFoundError; wywołujący może go przechwycić przez except.
            raise FileNotFoundError(f'Brak pliku: {path}. Wybierz istniejący plik CSV.')

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Otwiera plik; with automatycznie zamknie uchwyt po wyjściu z bloku.
            with path.open('r', encoding='utf-8-sig', newline='') as handle:

                # Odczytujemy pierwsze 8192 znaki, by wykryć separator bez wczytywania całego pliku.
                sample = handle.read(8192)

                # Po strip() pusty tekst oznacza brak znaków innych niż białe.
                if not sample.strip():

                    # Jeśli początek to same puste linie, sprawdzamy resztę pliku.
                    sample = handle.read()

                # Po strip() pusty tekst oznacza brak znaków innych niż białe.
                if not sample.strip():

                    # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
                    raise ValueError('Plik CSV jest pusty. Dodaj nagłówek i co najmniej jeden rekord.')

                # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
                try:

                    # Sniffer próbuje rozpoznać przecinek lub średnik z próbki tekstu.
                    delimiter = csv.Sniffer().sniff(sample, delimiters=',;').delimiter

                # Obsługuje csv.Error zamiast przerywać działanie bez komunikatu.
                except csv.Error:

                    # Pętla for: dla każdego elementu z sample.splitlines() podstawia line i wykonuje blok.
                    for line in sample.splitlines():

                        # Wykonuje poniższy blok tylko wtedy, gdy line.strip().
                        if line.strip():

                            # Ustawia pierwszą niepustą linię nagłówka w header_line.
                            header_line = line

                            # Przerywa najbliższą pętlę.
                            break

                    # Ustawia pola nagłówka rozdzielone przecinkiem w comma_fields.
                    comma_fields = next(csv.reader([header_line], delimiter=','))

                    # Ustawia pola nagłówka rozdzielone średnikiem w semicolon_fields.
                    semicolon_fields = next(csv.reader([header_line], delimiter=';'))

                    # Wykonuje poniższy blok tylko wtedy, gdy len(comma_fields) >= len(semicolon_fields).
                    if len(comma_fields) >= len(semicolon_fields):

                        # Ustawia separator pól CSV w delimiter.
                        delimiter = ','

                    # W przeciwnym przypadku wykonuje alternatywną gałąź.
                    else:

                        # Ustawia separator pól CSV w delimiter.
                        delimiter = ';'

                # Przestawia pozycję odczytu w pliku (handle).
                handle.seek(0)

                # Tworzymy czytnik CSV; strict=True zgłasza niepoprawne cytowanie, a newline zachowuje LF/CRLF.
                reader = csv.reader(handle, delimiter=delimiter, strict=True)

                # Ustawia header na None (brak obiektu lub wartości na tym etapie).
                header = None

                # Zerujemy licznik prawidłowo odczytanych rekordów (bez nagłówka).
                count = 0

                # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
                try:

                    # Powtarza instrukcje aż do jawnego zakończenia przez break lub return.
                    while True:

                        # Ustawia numer początku aktualnego rekordu w start_line.
                        start_line = reader.line_num + 1

                        # next pobiera kolejny rekord; na końcu pliku zwraca None.
                        row = next(reader, None)

                        # Brak kolejnego rekordu oznacza koniec pliku.
                        if row is None:

                            # Przerywa najbliższą pętlę.
                            break

                        # Wykonuje poniższy blok tylko wtedy, gdy not row or (len(row) == 1 and (not
                        # row[0].strip())).
                        if not row or (len(row) == 1 and (not row[0].strip())):

                            # Pomija pozostałą część bieżącego obiegu pętli.
                            continue

                        # Pierwszy niepusty rekord traktujemy jako nagłówek.
                        if header is None:

                            # Ustawia nagłówek CSV w header.
                            header = row

                            # Pomija pozostałą część bieżącego obiegu pętli.
                            continue

                        # Każdy rekord musi mieć tyle samo pól co nagłówek.
                        if len(row) != len(header):

                            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
                            raise ValueError(f'Niepoprawny wiersz CSV (linia {start_line}): {len(row)} pól zamiast {len(header)}. Sprawdź separatory i cudzysłowy; brakującą wartość zapisz jako puste pole.')

                        # Zwiększa licznik count o 1.
                        count += 1

                # Obsługuje csv.Error zamiast przerywać działanie bez komunikatu.
                except csv.Error as exc:

                    # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
                    raise ValueError(f'Niepoprawny wiersz CSV (linia {reader.line_num}): sprawdź domknięcie cudzysłowów i separatory.') from exc

                # Wykonuje poniższy blok tylko wtedy, gdy header is None or not count.
                if header is None or not count:

                    # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
                    raise ValueError('Plik CSV nie zawiera rekordów. Dodaj co najmniej jeden wiersz danych pod nagłówkiem.')

                # Przestawia pozycję odczytu w pliku (handle).
                handle.seek(0)

                # Pobiera lub oblicza tabelę danych Pandas (DataFrame) i zapisuje w df.
                df = pd.read_csv(handle, sep=delimiter, on_bad_lines='error')

        # Obsługuje UnicodeError zamiast przerywać działanie bez komunikatu.
        except UnicodeError as exc:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Nieprawidłowe kodowanie CSV. Zapisz plik jako UTF-8.') from exc

        # Obsługuje pd.errors.ParserError zamiast przerywać działanie bez komunikatu.
        except pd.errors.ParserError as exc:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError(f'Niepoprawny wiersz CSV: {exc}. Sprawdź separatory i cudzysłowy.') from exc

        # Obsługuje pd.errors.EmptyDataError zamiast przerywać działanie bez komunikatu.
        except pd.errors.EmptyDataError as exc:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Plik CSV nie ma danych. Dodaj nagłówek i rekordy.') from exc

        # Obsługuje OSError zamiast przerywać działanie bez komunikatu.
        except OSError as exc:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError(f'Nie można odczytać pliku CSV: {exc}. Sprawdź ścieżkę i uprawnienia.') from exc

        # Wykonuje poniższy blok tylko wtedy, gdy len(df.columns) == 1 and (',' in df.columns[0] or ';' in
        # df.columns[0]).
        if len(df.columns) == 1 and (',' in df.columns[0] or ';' in df.columns[0]):

            # Wykonuje poniższy blok tylko wtedy, gdy len(header) != 1.
            if len(header) != 1:

                # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
                raise ValueError('Nie udało się odczytać separatora CSV. Użyj przecinka lub średnika.')

        # Tworzy obiekt DataSession z poprawnie wczytaną tabelą i zwraca go.
        return cls(df)



    # Dodaje do historii czas, parametry i liczbę rekordów przed oraz po operacji.
    def _record(self, operation, before, affected, **params):

        # Dodaje element na końcu listy (self.audit_log).
        self.audit_log.append({

            'czas': datetime.now().isoformat(timespec='seconds'),

            'operacja': operation,

            'rekordy_przed': int(before),

            'rekordy_po': int(len(self.current)),

            'rekordy_dotkniete': int(affected),

            'parametry': str(params)

        })

        # Zwraca wynik do miejsca, z którego wywołano funkcję: int(affected).
        return int(affected)



    # Oblicza typy, braki, unikalność, duplikaty i statystyki bez zmiany danych.
    def profile(self, source='current'):

        # Ustawia tabelę danych Pandas (DataFrame) w df.
        df = self._source(source)

        # describe oblicza statystyki, transpose zamienia wiersze z kolumnami, replace zastępuje NaN przez None.
        description = df.describe(include='all').transpose().replace({np.nan: None})

        # Tworzymy tabelę profilu; dla każdej kolumny zapisujemy typ, braki i liczbę różnych wartości.
        summary = pd.DataFrame({

            # Typ kolumny zapisujemy jako czytelny tekst.
            'typ': df.dtypes.astype(str),

            # isna daje True dla braku; sum zlicza wartości True.
            'braki': df.isna().sum(),

            # Średnia maski to udział braków; mnożymy przez 100 i zaokrąglamy.
            'braki_proc': (df.isna().mean() * 100).round(2),

            # nunique liczy różne wartości bez uwzględniania NaN.
            'unikalne': df.nunique(dropna=True)

        })

        # Zwraca wynik do miejsca, z którego wywołano funkcję: {'wiersze': len(df), 'kolumny': df.shape[1],
        # 'duplikaty_pelne': int(df.duplicated().sum()), 'kolumny': summary.
        return {

            'wiersze': len(df),

            'kolumny': df.shape[1],

            'duplikaty_pelne': int(df.duplicated().sum()),

            'kolumny': summary,

            'statystyki': description

        }



    # Wybiera tabelę surową (raw) albo roboczą (current).
    def _source(self, source):

        # Wykonuje poniższy blok tylko wtedy, gdy source == 'raw'.
        if source == 'raw':

            # Zwraca wynik do miejsca, z którego wywołano funkcję: self.raw.
            return self.raw

        # Wykonuje poniższy blok tylko wtedy, gdy source == 'current'.
        if source == 'current':

            # Zwraca wynik do miejsca, z którego wywołano funkcję: self.current.
            return self.current

        # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
        raise ValueError('Źródło musi być raw albo current.')



    # Sprawdza, czy kolumna istnieje w tabeli roboczej.
    def _column(self, column):

        # Sprawdza istnienie kolumny; odrzuca nieprawidłowy wybór.
        if column not in self.current.columns:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError(f'Brak kolumny {column!r}. Dostępne: {list(self.current.columns)}')



    # Sprawdza typ kolumny i zwraca jej wartości liczbowe.
    def numeric(self, column, source='current'):

        # Ustawia tabelę danych Pandas (DataFrame) w df.
        df = self._source(source)

        # Wykonuje poniższy blok tylko wtedy, gdy column not in df.
        if column not in df:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError(f'Nie istnieje kolumna: {column}')

        # Sprawdza, czy typ danych jest liczbowy, a nie tekstowy.
        if not pd.api.types.is_numeric_dtype(df[column]):

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError(f'Kolumna {column} nie jest liczbowa.')

        # Zwraca wynik do miejsca, z którego wywołano funkcję: pd.to_numeric(df[column], errors='coerce').
        return pd.to_numeric(df[column], errors='coerce')



    # Usuwa całkowicie identyczne wiersze z kopii roboczej.
    def drop_exact_duplicates(self):

        # Pobiera lub oblicza liczbę rekordów przed operacją i zapisuje w before.
        before = len(self.current)

        # Pobiera lub oblicza maskę pełnych duplikatów i zapisuje w duplicate_mask.
        duplicate_mask = self.current.duplicated()

        # Usuwa pełne duplikaty z tabeli roboczej i zachowuje niezależną kopię.
        self.current = self.current.drop_duplicates().copy()

        # Zapisuje operację w historii i zwraca liczbę dotkniętych rekordów.
        return self._record('Usuwanie pełnych duplikatów', before, int(duplicate_mask.sum()))



    # Tworzy maskę True dla istniejących wartości poza podanym zakresem.
    def range_mask(self, column, lower, upper):

        # Sprawdza, czy kolumna istnieje w tabeli roboczej.
        self._column(column)

        # Wykonuje poniższy blok tylko wtedy, gdy not np.isfinite(lower) or not np.isfinite(upper) or lower >
        # upper.
        if not np.isfinite(lower) or not np.isfinite(upper) or lower > upper:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Zakres musi mieć skończone granice i dolna <= górna.')

        # Ustawia wartości wybranej kolumny w values.
        values = self.numeric(column)

        # notna daje True dla wartości istniejącej; between sprawdza obie granice włącznie.
        present = values.notna()

        # ~ odwraca maskę: True oznacza wartość poza zakresem.
        outside = ~values.between(lower, upper)

        # & łączy maski wiersz po wierszu (odpowiednik logicznego AND dla tabeli).
        return present & outside



    # Oznacza, zamienia na brak lub przycina wartości spoza zakresu.
    def apply_range(self, column, lower, upper, strategy='mark'):

        # Wykonuje poniższy blok tylko wtedy, gdy strategy not in ('mark', 'nan', 'clip').
        if strategy not in ('mark', 'nan', 'clip'):

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Strategia zakresu: mark, nan lub clip.')

        # Pobiera lub oblicza maskę logiczną (True wskazuje rekord spełniający warunek) i zapisuje w mask.
        mask = self.range_mask(column, lower, upper)

        # Pobiera lub oblicza liczbę rekordów przed operacją i zapisuje w before.
        before = len(self.current)

        # Strategia Oznacz dodaje kolumnę logiczną, nie zmieniając wartości źródłowych.
        if strategy == 'mark':

            # Zapisuje wynik tylko do wskazanych miejsc lub kolumny tabeli roboczej.
            self.current[f'{column}_poza_zakresem'] = mask

        # Strategia Zamień na brak wpisuje NaN w miejscach naruszeń.
        elif strategy == 'nan':

            # Zapisuje wynik tylko do wskazanych miejsc lub kolumny tabeli roboczej.
            self.current.loc[mask, column] = np.nan

        # Strategia Przytnij ogranicza wartości do ustalonych granic.
        elif strategy == 'clip':

            # Zapisuje wynik tylko do wskazanych miejsc lub kolumny tabeli roboczej.
            self.current[column] = self.numeric(column).clip(lower, upper)

        # Zapisuje operację w historii i zwraca liczbę dotkniętych rekordów.
        return self._record(

            'Reguła zakresu',

            before,

            mask.sum(),

            kolumna=column,

            minimum=lower,

            maksimum=upper,

            strategia=strategy

        )



    # Uzupełnia braki tylko w wybranej kolumnie średnią, medianą lub dominantą.
    def fill_missing(self, column, strategy='median'):

        # Sprawdza, czy kolumna istnieje w tabeli roboczej.
        self._column(column)

        # Wykonuje poniższy blok tylko wtedy, gdy strategy not in ('median', 'mean', 'mode').
        if strategy not in ('median', 'mean', 'mode'):

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Strategia braków: median, mean lub mode.')

        # Pobiera kolumnę jako Series (jednowymiarową tabelę Pandas).
        series = self.current[column]

        # Pobiera lub oblicza liczbę rekordów przed operacją i zapisuje w before.
        before = len(self.current)

        # Pobiera lub oblicza maskę logiczną (True wskazuje rekord spełniający warunek) i zapisuje w mask.
        mask = series.isna()

        # Jeśli żaden rekord nie ma braku, zapisujemy operację z zerową liczbą zmian.
        if not mask.any():

            # Zapisuje operację w historii i zwraca liczbę dotkniętych rekordów.
            return self._record('Uzupełnienie braków', before, 0, kolumna=column, strategia=strategy)

        # Wykonuje poniższy blok tylko wtedy, gdy strategy in ('median', 'mean').
        if strategy in ('median', 'mean'):

            # Ustawia wartości wybranej kolumny w values.
            values = self.numeric(column)

            # Sprawdza, czy wybrano strategię 'median'.
            if strategy == 'median':

                # Pobiera lub oblicza wartość zastępującą braki i zapisuje w replacement.
                replacement = values.median()

            # W przeciwnym przypadku wykonuje alternatywną gałąź.
            else:

                # Pobiera lub oblicza wartość zastępującą braki i zapisuje w replacement.
                replacement = values.mean()

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Pobiera lub oblicza najczęściej występujące wartości i zapisuje w modes.
            modes = series.mode(dropna=True)

            # Wykonuje poniższy blok tylko wtedy, gdy not modes.empty.
            if not modes.empty:

                # Ustawia wartość zastępującą braki w replacement.
                replacement = modes.iloc[0]

            # W przeciwnym przypadku wykonuje alternatywną gałąź.
            else:

                # Ustawia wartość zastępującą braki w replacement.
                replacement = np.nan

        # Wykonuje poniższy blok tylko wtedy, gdy pd.isna(replacement).
        if pd.isna(replacement):

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError(f'Nie można uzupełnić {column}: brak wartości do wyliczenia zastępstwa.')

        # Zapisuje wynik tylko do wskazanych miejsc lub kolumny tabeli roboczej.
        self.current.loc[mask, column] = replacement

        # Zapisuje operację w historii i zwraca liczbę dotkniętych rekordów.
        return self._record(

            'Uzupełnienie braków',

            before,

            mask.sum(),

            kolumna=column,

            strategia=strategy,

            wartosc=repr(replacement)

        )



    # Usuwa rekordy z brakami w podanych kolumnach; bez argumentu sprawdza wszystkie.
    def drop_missing(self, columns=None):

        # Wykonuje poniższy blok tylko wtedy, gdy columns is not None.
        if columns is not None:

            # Ustawia listę kolumn objętych operacją w selected.
            selected = columns

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Pobiera lub oblicza listę kolumn objętych operacją i zapisuje w selected.
            selected = list(self.current.columns)

        # Wykonuje poniższy blok tylko wtedy, gdy not selected.
        if not selected:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Należy podać przynajmniej jedną kolumnę.')

        # Pętla for: dla każdego elementu z selected podstawia col i wykonuje blok.
        for col in selected:

            # Sprawdza, czy kolumna istnieje w tabeli roboczej.
            self._column(col)

        # Pobiera lub oblicza liczbę rekordów przed operacją i zapisuje w before.
        before = len(self.current)

        # Ustawia maskę logiczną (True wskazuje rekord spełniający warunek) w mask.
        mask = self.current[selected].isna().any(axis=1)

        # Tworzymy drugą niezależną kopię: tylko current jest modyfikowane przez czyszczenie.
        self.current = self.current.loc[~mask].copy()

        # Zapisuje operację w historii i zwraca liczbę dotkniętych rekordów.
        return self._record('Usuwanie wierszy z brakami', before, mask.sum(), kolumny=selected)



    # Wyznacza dolną i górną granicę wartości odstających metodą IQR.
    def iqr_bounds(self, column, factor=1.5):

        # Wykonuje poniższy blok tylko wtedy, gdy not np.isfinite(factor) or factor <= 0.
        if not np.isfinite(factor) or factor <= 0:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Współczynnik IQR musi być większy od zera.')

        # Pobiera lub oblicza wartości wybranej kolumny i zapisuje w values.
        values = self.numeric(column).dropna()

        # Do tej reguły IQR potrzebujemy przynajmniej czterech obserwacji.
        if len(values) < 4:

            # Kończy funkcję i zwraca None.
            return None

        # Oblicza kwartyle; wynik trafia do (q1, q3).
        q1, q3 = values.quantile([0.25, 0.75])

        # Ustawia rozstęp międzykwartylowy Q3 − Q1 w iqr.
        iqr = q3 - q1

        # Nie wyznaczamy progów przy zerowym lub nieskończonym IQR.
        if not np.isfinite(iqr) or iqr == 0:

            # Kończy funkcję i zwraca None.
            return None

        # Dolna granica to Q1 - k * IQR.
        lower = float(q1 - factor * iqr)

        # Górna granica to Q3 + k * IQR.
        upper = float(q3 + factor * iqr)

        # Zwracamy obie granice jako krotkę (tuple).
        return lower, upper



    # Zwraca maskę logiczną obserwacji poza granicami IQR.
    def iqr_mask(self, column, factor=1.5):

        # Pobiera lub oblicza parę granic IQR lub None, gdy granic nie można wyznaczyć i zapisuje w bounds.
        bounds = self.iqr_bounds(column, factor)

        # Jeśli IQR nie pozwala wyznaczyć progów, nie oznaczamy wartości odstających.
        if bounds is None:

            # Zwraca wynik do miejsca, z którego wywołano funkcję: pd.Series(False, index=self.current.index,
            # dtype=bool).
            return pd.Series(False, index=self.current.index, dtype=bool)

        # Ustawia wartości wybranej kolumny w values.
        values = self.numeric(column)

        # Przypisuje do (lower, upper) wartość potrzebną w następnych instrukcjach.
        lower, upper = bounds

        # notna daje True dla wartości istniejącej; between sprawdza obie granice włącznie.
        present = values.notna()

        # ~ odwraca maskę: True oznacza wartość poza zakresem.
        outside = ~values.between(lower, upper)

        # & łączy maski wiersz po wierszu (odpowiednik logicznego AND dla tabeli).
        return present & outside



    # Zwraca domyślne uzasadnienie strategii obsługi outlierów.
    @staticmethod

    def outlier_reason(strategy):

        # Przypisuje do reasons wartość potrzebną w następnych instrukcjach.
        reasons = {

            'mark': 'Zachowanie wartości i oznaczenie obserwacji do dalszej weryfikacji.',

            'clip': 'Ograniczenie wpływu skrajnych wartości bez usuwania rekordów.',

            'drop': 'Usunięcie obserwacji uznanych przez użytkownika za nieodpowiednie do analizy.',

            'keep': 'Zachowanie wszystkich wartości; odchylenie statystyczne nie dowodzi błędu.'

        }

        # Wykonuje poniższy blok tylko wtedy, gdy strategy not in reasons.
        if strategy not in reasons:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Strategia odstających: mark, clip, drop lub keep.')

        # Zwraca wynik do miejsca, z którego wywołano funkcję: reasons[strategy].
        return reasons[strategy]



    # Wykonuje wybraną strategię IQR i zapisuje jej uzasadnienie.
    def handle_outliers(self, column, factor=1.5, strategy='mark', reason=''):

        # Ustawia domyślne uzasadnienie strategii w default_reason.
        default_reason = self.outlier_reason(strategy)

        # Ustawia uzasadnienie strategii w reason.
        reason = reason.strip() or default_reason

        # Pobiera lub oblicza parę granic IQR lub None, gdy granic nie można wyznaczyć i zapisuje w bounds.
        bounds = self.iqr_bounds(column, factor)

        # Pobiera lub oblicza maskę logiczną (True wskazuje rekord spełniający warunek) i zapisuje w mask.
        mask = self.iqr_mask(column, factor)

        # Pobiera lub oblicza liczbę rekordów przed operacją i zapisuje w before.
        before = len(self.current)

        # Strategia Oznacz dodaje kolumnę logiczną, nie zmieniając wartości źródłowych.
        if strategy == 'mark':

            # Zapisuje wynik tylko do wskazanych miejsc lub kolumny tabeli roboczej.
            self.current[f'{column}_outlier_IQR'] = mask

        # Sprawdza, czy wybrano strategię 'clip' and bounds is not None.
        elif strategy == 'clip' and bounds is not None:

            # Zapisuje wynik tylko do wskazanych miejsc lub kolumny tabeli roboczej.
            self.current[column] = self.numeric(column).clip(*bounds)

        # Strategia Usuń usuwa rekordy spełniające maskę.
        elif strategy == 'drop':

            # Tworzymy drugą niezależną kopię: tylko current jest modyfikowane przez czyszczenie.
            self.current = self.current.loc[~mask].copy()

        # Pobiera lub oblicza liczbę rekordów dotkniętych zmianą i zapisuje w affected.
        affected = mask.sum()

        # Strategia Pozostaw nie zmienia żadnego rekordu, ale zapisuje decyzję.
        if strategy == 'keep':

            # Ustawia liczbę rekordów dotkniętych zmianą w affected.
            affected = 0

        # Zapisuje operację w historii i zwraca liczbę dotkniętych rekordów.
        return self._record(

            'Outliery IQR',

            before,

            affected,

            kolumna=column,

            factor=factor,

            progi=bounds,

            strategia=strategy,

            wykryte=int(mask.sum()),

            uzasadnienie=reason

        )



    # Przywraca kopię surowych danych bez ponownego importu pliku.
    def reset(self):

        # Pobiera lub oblicza liczbę rekordów przed operacją i zapisuje w before.
        before = len(self.current)

        # Tworzymy drugą niezależną kopię: tylko current jest modyfikowane przez czyszczenie.
        self.current = self.raw.copy(deep=True)

        # Dodaje do historii czas, parametry i liczbę rekordów przed oraz po operacji.
        self._record('Reset do danych surowych', before, len(self.raw))



    # Zapisuje dane robocze z nagłówkiem do pliku CSV.
    def export_csv(self, path):

        # Tworzy katalog, jeśli go nie ma (Path(path).parent).
        Path(path).parent.mkdir(parents=True, exist_ok=True)

        # Zapisuje tabelę do csv (self.current).
        self.current.to_csv(path, index=False, encoding='utf-8-sig')



    # Eksportuje historię, profile przed/po i tekstowe podsumowanie.
    def export_report(self, directory):

        # Pobiera lub oblicza katalog docelowy i zapisuje w directory.
        directory = Path(directory)

        # Tworzy katalog, jeśli go nie ma (directory).
        directory.mkdir(parents=True, exist_ok=True)

        # Zapisuje tabelę do csv (pd.DataFrame(self.audit_log, columns=['czas', 'operacja', 'rekordy_przed',
        # 'rekordy_po', 'rekordy_dotkniete', 'parametry'])).
        pd.DataFrame(self.audit_log, columns=[

            'czas',

            'operacja',

            'rekordy_przed',

            'rekordy_po',

            'rekordy_dotkniete',

            'parametry'

        ]).to_csv(directory / 'raport_zmian.csv', index=False, encoding='utf-8-sig')

        # Pętla for: dla każdego elementu z [('raw', 'profil_przed'), ('current', 'profil_po')] podstawia
        # (source, name) i wykonuje blok.
        for source, name in [('raw', 'profil_przed'), ('current', 'profil_po')]:

            # Pobiera lub oblicza słownik wyników profilowania i zapisuje w p.
            p = self.profile(source)

            # Zapisuje tabelę do csv (p['kolumny']).
            p['kolumny'].to_csv(directory / f'{name}.csv', encoding='utf-8-sig')

            # Zapisuje tabelę do csv (p['statystyki']).
            p['statystyki'].to_csv(directory / f'{name}_statystyki.csv', encoding='utf-8-sig')

        # Otwiera plik; with automatycznie zamknie uchwyt po wyjściu z bloku.
        with (directory / 'podsumowanie.txt').open('w', encoding='utf-8') as f:

            # Pętla for: dla każdego elementu z ('raw', 'current') podstawia source i wykonuje blok.
            for source in ('raw', 'current'):

                # Pobiera lub oblicza słownik wyników profilowania i zapisuje w p.
                p = self.profile(source)

                # Zapisuje tekst do pliku (f).
                f.write(f"{source}: wiersze={p['wiersze']}, kolumny={p['kolumny']}, pelne_duplikaty={p['duplikaty_pelne']}\n")

            # Zapisuje tekst do pliku (f).
            f.write('\nOperacje: kolejno w pliku raport_zmian.csv\n')

