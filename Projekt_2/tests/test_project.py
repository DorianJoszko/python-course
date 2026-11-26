# Importuje tymczasowe katalogi usuwane po zakończeniu testu.
import tempfile

# Importuje framework do uruchamiania testów automatycznych.
import unittest

# Importuje Path do wygodnej pracy ze ścieżkami.
from pathlib import Path

# Importuje Pandas (pd) do tabel DataFrame, statystyk i CSV.
import pandas as pd

# Importuje DataSession z studio.session — korzystamy z nich w tym module.
from studio.session import DataSession

# Importuje make_figure, correlation_table z studio.plots — korzystamy z nich w tym module.
from studio.plots import make_figure, correlation_table

# Ustawia główny katalog projektu w ROOT.
ROOT = Path(__file__).resolve().parents[1]

# Ustawia katalog danych testowych w DATA.
DATA = ROOT / 'data'



# Grupuje testy TestLab6 w klasie unittest.TestCase.
class TestLab6(unittest.TestCase):



    # Przypadek testowy: import CSV z przecinkiem i średnikiem.
    def test_separators(self):

        # Pobiera lub oblicza pierwszy obiekt lub parametr pomocniczy i zapisuje w a.
        a = DataSession.from_csv(DATA / 'test_01_przecinek.csv')

        # Pobiera lub oblicza drugi obiekt lub parametr pomocniczy i zapisuje w b.
        b = DataSession.from_csv(DATA / 'test_02_srednik.csv')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.raw.shape, (3, 3).
        self.assertEqual(a.raw.shape, (3, 3))

        # Porównuje wszystkie wartości i strukturę dwóch tabel pandas: a.raw, b.raw.
        pd.testing.assert_frame_equal(a.raw, b.raw)



    # Przypadek testowy: odrzucenie CSV z nieprawidłowym rekordem.
    def test_bad_row(self):

        # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
        with self.assertRaisesRegex(ValueError, 'wiersz'):

            # Metoda klasy: sprawdza strukturę CSV, wczytuje dane i tworzy nową sesję.
            DataSession.from_csv(DATA / 'test_05_bledne_wiersze.csv')



    # Przypadek testowy: braki, pełne duplikaty i imputacja.
    def test_missing_duplicates(self):

        # Pobiera lub oblicza bieżącą sesję danych i zapisuje w s.
        s = DataSession.from_csv(DATA / 'test_03_braki_duplikaty.csv')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.profile()['duplikaty_pelne'], 1.
        self.assertEqual(s.profile()['duplikaty_pelne'], 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.drop_exact_duplicates(), 1.
        self.assertEqual(s.drop_exact_duplicates(), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.fill_missing('value', 'median'), 1.
        self.assertEqual(s.fill_missing('value', 'median'), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.fill_missing('group', 'mode'), 1.
        self.assertEqual(s.fill_missing('group', 'mode'), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(s.current), 4.
        self.assertEqual(len(s.current), 4)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.current.isna().sum().sum(), 0.
        self.assertEqual(s.current.isna().sum().sum(), 0)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.audit_log[0]['rekordy_dotkniete'], 1.
        self.assertEqual(s.audit_log[0]['rekordy_dotkniete'], 1)

        # Sprawdza, czy warunek jest prawdziwy: s.raw.isna().any().any().
        self.assertTrue(s.raw.isna().any().any())

        # Przywraca dane surowe (s).
        s.reset()

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(s.current), 5.
        self.assertEqual(len(s.current), 5)



    # Przypadek testowy: usuwanie braków w konkretnej kolumnie na poziomie modelu.
    def test_drop_missing(self):

        # Pobiera lub oblicza bieżącą sesję danych i zapisuje w s.
        s = DataSession.from_csv(DATA / 'test_03_braki_duplikaty.csv')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.drop_missing(['value']), 2.
        self.assertEqual(s.drop_missing(['value']), 2)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(s.current), 3.
        self.assertEqual(len(s.current), 3)



    # Przypadek testowy: kontrola zakresu oraz wykrywanie IQR bez zmiany niepowiązanej kolumny.
    def test_range_and_outliers(self):

        # Pobiera lub oblicza bieżącą sesję danych i zapisuje w s.
        s = DataSession.from_csv(DATA / 'test_04_zakres_outlier.csv')

        # Pobiera lub oblicza kopię kolumny AveRooms przed operacją i zapisuje w original_rooms.
        original_rooms = s.current['AveRooms'].copy()

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.range_mask('HouseAge', 0, 52).sum(), 1.
        self.assertEqual(s.range_mask('HouseAge', 0, 52).sum(), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.apply_range('HouseAge', 0, 52, 'nan'), 1.
        self.assertEqual(s.apply_range('HouseAge', 0, 52, 'nan'), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.current.HouseAge.isna().sum(), 1.
        self.assertEqual(s.current.HouseAge.isna().sum(), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.handle_outliers('AveRooms', 1.5, 'mark'), 1.
        self.assertEqual(s.handle_outliers('AveRooms', 1.5, 'mark'), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: s.current['AveRooms_outlier_IQR'].sum(), 1.
        self.assertEqual(s.current['AveRooms_outlier_IQR'].sum(), 1)

        # Porównuje wartości i strukturę dwóch kolumn pandas: s.current['AveRooms'], original_rooms.
        pd.testing.assert_series_equal(s.current['AveRooms'], original_rooms)

        # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
        with self.assertRaises(ValueError):

            # Stosuje zakres i wybraną strategię do kolumny (s).
            s.apply_range('HouseAge', 10, 0)



    # Przypadek testowy: ponowny import wyeksportowanego CSV.
    def test_export_reload(self):

        # Pobiera lub oblicza bieżącą sesję danych i zapisuje w s.
        s = DataSession.from_csv(DATA / 'test_03_braki_duplikaty.csv')

        # Usuwa pełne duplikaty w całym zbiorze (s).
        s.drop_exact_duplicates()

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku wyjściowego w output.
            output = Path(tmp) / 'cleaned.csv'

            # Zapisuje oczyszczone dane do csv (s).
            s.export_csv(output)

            # Pobiera lub oblicza sesję ponownie wczytaną z wyeksportowanego CSV i zapisuje w reloaded.
            reloaded = DataSession.from_csv(output)

            # Porównuje wszystkie wartości i strukturę dwóch tabel pandas: s.current.reset_index(drop=True),
            # reloaded.current.
            pd.testing.assert_frame_equal(s.current.reset_index(drop=True), reloaded.current)

            # Zapisuje raporty i historię operacji (s).
            s.export_report(tmp)

            # Sprawdza, czy warunek jest prawdziwy: (Path(tmp) / 'raport_zmian.csv').is_file().
            self.assertTrue((Path(tmp) / 'raport_zmian.csv').is_file())



    # Przypadek testowy: odrzucenie zbyt krótkich i zbyt długich rekordów.
    def test_csv_wrong_field_counts(self):

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku lub katalogu w path.
            path = Path(tmp) / 'wrong.csv'

            # Pętla for: dla każdego elementu z (',', ';') podstawia delimiter i wykonuje blok.
            for delimiter in (',', ';'):

                # Pętla for: dla każdego elementu z [(f'1{delimiter}2', 2),
                # (f'1{delimiter}2{delimiter}3{delimiter}4', 4)] podstawia (row, actual) i wykonuje blok.
                for row, actual in [(f'1{delimiter}2', 2), (f'1{delimiter}2{delimiter}3{delimiter}4', 4)]:

                    # Sprawdza kolejny wariant w ramach tego samego testu.
                    with self.subTest(delimiter=delimiter, actual=actual):

                        # Zapisuje tekst testowy do pliku (path).
                        path.write_text(delimiter.join(['a', 'b', 'c']) + '\n' + row + '\n', encoding='utf-8')

                        # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
                        with self.assertRaisesRegex(ValueError, f'linia 2.*{actual} pól zamiast 3'):

                            # Metoda klasy: sprawdza strukturę CSV, wczytuje dane i tworzy nową sesję.
                            DataSession.from_csv(path)



    # Przypadek testowy: odrzucenie pustego pliku lub samego nagłówka.
    def test_csv_empty_and_header_only(self):

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku lub katalogu w path.
            path = Path(tmp) / 'empty.csv'

            # Pętla for: dla każdego elementu z ('', '  \n', 'a,b\n') podstawia content i wykonuje blok.
            for content in ('', '  \n', 'a,b\n'):

                # Sprawdza kolejny wariant w ramach tego samego testu.
                with self.subTest(content=content):

                    # Zapisuje tekst testowy do pliku (path).
                    path.write_text(content, encoding='utf-8')

                    # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
                    with self.assertRaisesRegex(ValueError, 'Dodaj'):

                        # Metoda klasy: sprawdza strukturę CSV, wczytuje dane i tworzy nową sesję.
                        DataSession.from_csv(path)



    # Przypadek testowy: komunikat o nieprawidłowym kodowaniu UTF-8.
    def test_csv_invalid_encoding(self):

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku lub katalogu w path.
            path = Path(tmp) / 'encoding.csv'

            # Zapisuje bajty testowe do pliku (path).
            path.write_bytes(b'a,b\n1,\xff\n')

            # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
            with self.assertRaisesRegex(ValueError, 'UTF-8'):

                # Metoda klasy: sprawdza strukturę CSV, wczytuje dane i tworzy nową sesję.
                DataSession.from_csv(path)



    # Przypadek testowy: cytowane separatory, brak i wielowierszowy tekst (LF/CRLF).
    def test_csv_quoted_fields_and_explicit_missing(self):

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku lub katalogu w path.
            path = Path(tmp) / 'quoted.csv'

            # Zapisuje tekst testowy do pliku (path).
            path.write_text('a;b;c\n1;"A;B";\n2;"tekst\nwielowierszowy";3\n', encoding='utf-8')

            # Pobiera lub oblicza sesję danych i zapisuje w session.
            session = DataSession.from_csv(path)

            # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.raw.shape, (2, 3).
            self.assertEqual(session.raw.shape, (2, 3))

            # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.raw.iloc[0]['b'], 'A;B'.
            self.assertEqual(session.raw.iloc[0]['b'], 'A;B')

            # Sprawdza, czy warunek jest prawdziwy: pd.isna(session.raw.iloc[0]['c']).
            self.assertTrue(pd.isna(session.raw.iloc[0]['c']))

            # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.raw.iloc[1]['b'].replace('\r\n',
            # '\n'), 'tekst\nwielowierszowy'.
            self.assertEqual(session.raw.iloc[1]['b'].replace('\r\n', '\n'), 'tekst\nwielowierszowy')



    # Przypadek testowy: odrzucenie niedomkniętego cudzysłowu.
    def test_csv_unclosed_quote(self):

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku lub katalogu w path.
            path = Path(tmp) / 'quote.csv'

            # Zapisuje tekst testowy do pliku (path).
            path.write_text('a,b\n1,"tekst\n', encoding='utf-8')

            # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
            with self.assertRaisesRegex(ValueError, 'cudzysłow'):

                # Metoda klasy: sprawdza strukturę CSV, wczytuje dane i tworzy nową sesję.
                DataSession.from_csv(path)



    # Przypadek testowy: strategia Pozostaw nie zmienia danych, ale zapisuje uzasadnienie.
    def test_iqr_keep_and_reason_in_export(self):

        # Pobiera lub oblicza sesję danych i zapisuje w session.
        session = DataSession.from_csv(DATA / 'test_04_zakres_outlier.csv')

        # Pobiera lub oblicza kopię danych sprzed operacji do porównania i zapisuje w original.
        original = session.current.copy(deep=True)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.iqr_mask('AveRooms').sum(), 1.
        self.assertEqual(session.iqr_mask('AveRooms').sum(), 1)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.handle_outliers('AveRooms',
        # strategy='keep', reason='Wartość potwierdzona.'), 0.
        self.assertEqual(session.handle_outliers('AveRooms', strategy='keep', reason='Wartość potwierdzona.'), 0)

        # Porównuje wszystkie wartości i strukturę dwóch tabel pandas: session.current, original.
        pd.testing.assert_frame_equal(session.current, original)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.audit_log[-1]['rekordy_dotkniete'], 0.
        self.assertEqual(session.audit_log[-1]['rekordy_dotkniete'], 0)

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Zapisuje raporty i historię operacji (session).
            session.export_report(tmp)

            # Wczytuje tabelę csv; wynik trafia do report.
            report = pd.read_csv(Path(tmp) / 'raport_zmian.csv')

            # Sprawdza, czy element lub tekst występuje w wyniku: "'wykryte': 1", report.iloc[-1]['parametry'].
            self.assertIn("'wykryte': 1", report.iloc[-1]['parametry'])

            # Sprawdza, czy element lub tekst występuje w wyniku: 'Wartość potwierdzona.',
            # report.iloc[-1]['parametry'].
            self.assertIn('Wartość potwierdzona.', report.iloc[-1]['parametry'])



    # Przypadek testowy: oznaczenie, przycięcie, usunięcie i domyślne uzasadnienia.
    def test_iqr_strategies_and_default_reason(self):

        # Pętla for: dla każdego elementu z ('mark', 'clip', 'drop') podstawia strategy i wykonuje blok.
        for strategy in ('mark', 'clip', 'drop'):

            # Sprawdza kolejny wariant w ramach tego samego testu.
            with self.subTest(strategy=strategy):

                # Pobiera lub oblicza sesję danych i zapisuje w session.
                session = DataSession.from_csv(DATA / 'test_04_zakres_outlier.csv')

                # Pobiera lub oblicza kopię danych sprzed operacji do porównania i zapisuje w original.
                original = session.raw.copy(deep=True)

                # Sprawdza, czy wynik jest równy oczekiwanej wartości: session.handle_outliers('AveRooms',
                # strategy=strategy), 1.
                self.assertEqual(session.handle_outliers('AveRooms', strategy=strategy), 1)

                # Sprawdza, czy element lub tekst występuje w wyniku: session.outlier_reason(strategy),
                # session.audit_log[-1]['parametry'].
                self.assertIn(session.outlier_reason(strategy), session.audit_log[-1]['parametry'])

                # Porównuje wszystkie wartości i strukturę dwóch tabel pandas: session.raw, original.
                pd.testing.assert_frame_equal(session.raw, original)

                # Strategia Usuń usuwa rekordy spełniające maskę.
                if strategy == 'drop':

                    # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(session.current), len(original) -
                    # 1.
                    self.assertEqual(len(session.current), len(original) - 1)

                # W przeciwnym przypadku wykonuje alternatywną gałąź.
                else:

                    # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(session.current), len(original).
                    self.assertEqual(len(session.current), len(original))

                    # Porównuje wartości i strukturę dwóch kolumn pandas: session.current['HouseAge'],
                    # original['HouseAge'].
                    pd.testing.assert_series_equal(session.current['HouseAge'], original['HouseAge'])



# Grupuje testy TestLab7 w klasie unittest.TestCase.
class TestLab7(unittest.TestCase):



    # Przygotowuje niezależne dane lub okno przed każdym testem.
    def setUp(self):

        # Ustawia bieżącą sesję danych w self.s.
        self.s = DataSession(pd.DataFrame({

            'number': [1, 2, 3, 4, 5, 6],

            'y': [3, 1, 4, 2, 7, 6],

            'cat': ['A', 'B', 'A', 'C', 'B', 'A'],

            'constant': [5] * 6

        }))



    # Przypadek testowy: generowanie czterech typów wykresów i zapisywanie PNG.
    def test_four_plots_and_export(self):

        # Pętla for: dla każdego elementu z [('histogram', 'number', None), ('scatter', 'number', 'y'), ('box',
        # 'number', None), ('bar', 'cat', None)] podstawia (kind, x, y) i wykonuje blok.
        for kind, x, y in [

            ('histogram', 'number', None),

            ('scatter', 'number', 'y'),

            ('box', 'number', None),

            ('bar', 'cat', None)

        ]:

            # Ustawia obiekt Figure przechowujący wykres w fig.
            fig = make_figure(self.s, kind, x, y)

            # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
            with tempfile.TemporaryDirectory() as tmp:

                # Przypisuje do file wartość potrzebną w następnych instrukcjach.
                file = Path(tmp) / f'{kind}.png'

                # Zapisuje figurę do wybranego formatu (fig).
                fig.savefig(file)

                # Sprawdza, czy wynik jest większy od ustalonej granicy: file.stat().st_size, 500.
                self.assertGreater(file.stat().st_size, 500)



    # Przypadek testowy: odrzucenie kolumn tekstowych i stałych na wykresach liczbowych.
    def test_reject_text_and_constant(self):

        # Pętla for: dla każdego elementu z [('histogram', 'cat'), ('box', 'cat'), ('histogram', 'constant')]
        # podstawia (kind, x) i wykonuje blok.
        for kind, x in [('histogram', 'cat'), ('box', 'cat'), ('histogram', 'constant')]:

            # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
            with self.assertRaises(ValueError):

                # Tworzy niezależną figurę z jednym z czterech wykresów w trybie konsolowym.
                make_figure(self.s, kind, x)

        # Test oczekuje wyjątku — jego wystąpienie oznacza poprawne odrzucenie błędnego wejścia.
        with self.assertRaises(ValueError):

            # Tworzy niezależną figurę z jednym z czterech wykresów w trybie konsolowym.
            make_figure(self.s, 'scatter', 'number', 'cat')



    # Przypadek testowy: korelacja bez kolumn stałych i tekstowych.
    def test_correlation(self):

        # Ustawia macierz współczynników korelacji Pearsona w corr.
        corr = correlation_table(self.s)

        # Sprawdza, czy element lub tekst występuje w wyniku: 'number', corr.
        self.assertIn('number', corr)

        # Sprawdza, czy element nie występuje w wyniku: 'constant', corr.
        self.assertNotIn('constant', corr)

        # Sprawdza przybliżoną równość liczb zmiennoprzecinkowych: corr.loc['number', 'number'], 1.
        self.assertAlmostEqual(corr.loc['number', 'number'], 1)



# Grupuje testy TestQualityGUI w klasie unittest.TestCase.
class TestQualityGUI(unittest.TestCase):



    # Przygotowuje niezależne dane lub okno przed każdym testem.
    def setUp(self):

        # Importuje Tkinter do tworzenia okien, kontrolek i dialogów.
        import tkinter as tk

        # Importuje StudioApp z studio.gui — korzystamy z nich w tym module.
        from studio.gui import StudioApp

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Tworzy główne okno aplikacji; wynik trafia do self.app.
            self.app = StudioApp()

        # Obsługuje tk.TclError zamiast przerywać działanie bez komunikatu.
        except tk.TclError:

            # Pomija test, gdy brak środowiska graficznego.
            self.skipTest('Integracja GUI wymaga wyświetlacza/Xvfb.')

        # Ukrywa okno na czas testu (self.app).
        self.app.withdraw()

        # Rejestruje sprzątanie zasobów po teście.
        self.addCleanup(self.app._on_close)

        # Sprawdza, czy warunek jest prawdziwy: self.app.load_path(DATA / 'test_04_zakres_outlier.csv').
        self.assertTrue(self.app.load_path(DATA / 'test_04_zakres_outlier.csv'))



    # Przypadek testowy: globalne czyszczenie niezależnie od wybranej kolumny.
    def test_global_missing_and_duplicates_ignore_selected_column(self):

        # Przypisuje do app wartość potrzebną w następnych instrukcjach.
        app = self.app

        # Sprawdza, czy warunek jest prawdziwy: app.load_path(DATA / 'test_03_braki_duplikaty.csv').
        self.assertTrue(app.load_path(DATA / 'test_03_braki_duplikaty.csv'))

        # Pobiera lub oblicza kopię danych sprzed operacji do porównania i zapisuje w original.
        original = app.session.raw.copy(deep=True)

        # Ustawia app.clean_column na 'id'.
        app.clean_column.set('id')

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        app.apply_operation('duplicates')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(app.session.current), 4.
        self.assertEqual(len(app.session.current), 4)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.audit_log[-1]['rekordy_dotkniete'],
        # 1.
        self.assertEqual(app.session.audit_log[-1]['rekordy_dotkniete'], 1)

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        app.apply_operation('drop_missing')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(app.session.current), 2.
        self.assertEqual(len(app.session.current), 2)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.current['id'].tolist(), [1, 4].
        self.assertEqual(app.session.current['id'].tolist(), [1, 4])

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.audit_log[-1]['rekordy_dotkniete'],
        # 2.
        self.assertEqual(app.session.audit_log[-1]['rekordy_dotkniete'], 2)

        # Porównuje wszystkie wartości i strukturę dwóch tabel pandas: app.session.raw, original.
        pd.testing.assert_frame_equal(app.session.raw, original)

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        app.apply_operation('drop_missing')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.audit_log[-1]['rekordy_dotkniete'],
        # 0.
        self.assertEqual(app.session.audit_log[-1]['rekordy_dotkniete'], 0)



    # Przypadek testowy: imputacja nie modyfikuje innej kolumny.
    def test_fill_missing_remains_column_specific(self):

        # Przypisuje do app wartość potrzebną w następnych instrukcjach.
        app = self.app

        # Sprawdza, czy warunek jest prawdziwy: app.load_path(DATA / 'test_03_braki_duplikaty.csv').
        self.assertTrue(app.load_path(DATA / 'test_03_braki_duplikaty.csv'))

        # Ustawia app.clean_column na 'value'.
        app.clean_column.set('value')

        # Ustawia app.missing_strategy na 'Mediana'.
        app.missing_strategy.set('Mediana')

        # Pobiera lub oblicza kopię kolumny group przed imputacją i zapisuje w original_group.
        original_group = app.session.current['group'].copy()

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        app.apply_operation('fill_missing')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.current['value'].isna().sum(), 0.
        self.assertEqual(app.session.current['value'].isna().sum(), 0)

        # Porównuje wartości i strukturę dwóch kolumn pandas: app.session.current['group'], original_group.
        pd.testing.assert_series_equal(app.session.current['group'], original_group)

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(app.session.current), 5.
        self.assertEqual(len(app.session.current), 5)



    # Przypadek testowy: nieudany import nie zastępuje bieżącej sesji.
    def test_failed_import_preserves_session(self):

        # Importuje patch do zastępowania dialogów w testach.
        from unittest.mock import patch

        # Ustawia kopię danych sprzed operacji do porównania w original.
        original = self.app.session

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as tmp:

            # Ustawia ścieżkę pliku lub katalogu w path.
            path = Path(tmp) / 'wrong.csv'

            # Zapisuje tekst testowy do pliku (path).
            path.write_text('a,b,c\n1,2\n', encoding='utf-8')

            # Na czas testu zastępuje rzeczywisty dialog kontrolowanym wynikiem (patch).
            with patch('studio.gui.messagebox.showerror') as error:

                # Sprawdza, czy warunek jest fałszywy: self.app.load_path(path).
                self.assertFalse(self.app.load_path(path))

                # Sprawdza, czy element lub tekst występuje w wyniku: 'linia 2', error.call_args.args[1].
                self.assertIn('linia 2', error.call_args.args[1])

                # Sprawdza, czy to dokładnie ten sam obiekt w pamięci: self.app.session, original.
                self.assertIs(self.app.session, original)



    # Przypadek testowy: podgląd, potwierdzenie i zapis własnego uzasadnienia IQR.
    def test_iqr_preview_confirmation_and_custom_reason(self):

        # Importuje patch do zastępowania dialogów w testach.
        from unittest.mock import patch

        # Przypisuje do app wartość potrzebną w następnych instrukcjach.
        app = self.app

        # Ustawia app.clean_column na 'AveRooms'.
        app.clean_column.set('AveRooms')

        # Ustawia app.outlier_strategy na 'Pozostaw'.
        app.outlier_strategy.set('Pozostaw')

        # Ustawia app.outlier_reason na 'Wartość zweryfikowana.'.
        app.outlier_reason.set('Wartość zweryfikowana.')

        # Pobiera lub oblicza kopię danych sprzed operacji do porównania i zapisuje w original.
        original = app.session.current.copy(deep=True)

        # Pokazuje progi IQR i liczbę odstających bez modyfikacji.
        app.check_iqr()

        # Sprawdza, czy element lub tekst występuje w wyniku: 'progi', app.operation_result.cget('text').
        self.assertIn('progi', app.operation_result.cget('text'))

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.audit_log, [].
        self.assertEqual(app.session.audit_log, [])

        # Na czas testu zastępuje rzeczywisty dialog kontrolowanym wynikiem (patch).
        with patch('studio.gui.messagebox.askyesno', return_value=False):

            # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
            app.apply_operation('iqr')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.session.audit_log, [].
        self.assertEqual(app.session.audit_log, [])

        # Na czas testu zastępuje rzeczywisty dialog kontrolowanym wynikiem (patch).
        with patch('studio.gui.messagebox.askyesno', return_value=True) as dialog:

            # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
            app.apply_operation('iqr')

            # Sprawdza, czy element lub tekst występuje w wyniku: 'Wartość zweryfikowana.',
            # dialog.call_args.args[1].
            self.assertIn('Wartość zweryfikowana.', dialog.call_args.args[1])

        # Sprawdza, czy element lub tekst występuje w wyniku: 'Wartość zweryfikowana.',
        # app.session.audit_log[-1]['parametry'].
        self.assertIn('Wartość zweryfikowana.', app.session.audit_log[-1]['parametry'])

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: app.outlier_reason.get(), ''.
        self.assertEqual(app.outlier_reason.get(), '')

        # Porównuje wszystkie wartości i strukturę dwóch tabel pandas: app.session.current, original.
        pd.testing.assert_frame_equal(app.session.current, original)

# Ten blok uruchamia się tylko przy bezpośrednim uruchomieniu pliku, nie podczas importu.
if __name__ == '__main__':

    # Uruchamia wszystkie testy z tego modułu.
    unittest.main()

