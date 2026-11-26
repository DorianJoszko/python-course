"""Regresje: automatyczna nazwa, eksport bez podglądu, dialog Zapisz jako, numeracja."""

# Importuje tymczasowe katalogi usuwane po zakończeniu testu.
import tempfile

# Importuje Tkinter do tworzenia okien, kontrolek i dialogów.
import tkinter as tk

# Importuje framework do uruchamiania testów automatycznych.
import unittest

# Importuje Path do wygodnej pracy ze ścieżkami.
from pathlib import Path

# Importuje patch do zastępowania dialogów w testach.
from unittest.mock import patch

# Importuje automatic_name, export_base, next_free_path, save_unique z studio.file_names — korzystamy z nich w
# tym module.
from studio.file_names import automatic_name, export_base, next_free_path, save_unique

# Importuje StudioApp z studio.gui — korzystamy z nich w tym module.
from studio.gui import StudioApp

# Importuje Figure — obiekt przechowujący wykres i jego osie.
from matplotlib.figure import Figure

# Ustawia główny katalog projektu w ROOT.
ROOT = Path(__file__).resolve().parents[1]



# Grupuje testy NamesTests w klasie unittest.TestCase.
class NamesTests(unittest.TestCase):



    # Przypadek testowy: automatyczne i niestandardowe nazwy plików.
    def test_names(self):

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: automatic_name('scatter', 'current', 'MedInc',
        # 'MedHouseVal'), 'scatter-current-MedInc-MedHouseVal'.
        self.assertEqual(automatic_name('scatter', 'current', 'MedInc', 'MedHouseVal'), 'scatter-current-MedInc-MedHouseVal')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: automatic_name('correlation', 'raw'),
        # 'korelacja-raw'.
        self.assertEqual(automatic_name('correlation', 'raw'), 'korelacja-raw')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: export_base('', 'histogram', 'raw',
        # 'Population'), 'histogram-raw-Population'.
        self.assertEqual(export_base('', 'histogram', 'raw', 'Population'), 'histogram-raw-Population')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: export_base('  Moja analiza  ', 'histogram',
        # 'raw', 'MedInc'), 'Moja analiza'.
        self.assertEqual(export_base('  Moja analiza  ', 'histogram', 'raw', 'MedInc'), 'Moja analiza')



    # Przypadek testowy: numerowanie i ochrona istniejących PNG/PDF.
    def test_no_overwrite_and_formats(self):

        # Pobiera lub oblicza obiekt Figure przechowujący wykres i zapisuje w fig.
        fig = Figure()

        # Wywołuje fig.add_subplot(111).plot z podanymi argumentami.
        fig.add_subplot(111).plot([1, 2, 3], [2, 3, 1])

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as d:

            # Pętla for: dla każdego elementu z ('png', 'pdf') podstawia fmt i wykonuje blok.
            for fmt in ('png', 'pdf'):

                # Pobiera lub oblicza pierwszą wolną proponowaną nazwę i zapisuje w initial.
                initial = next_free_path(d, 'test', fmt)

                # Sprawdza, czy wynik jest równy oczekiwanej wartości: initial.name, f'test.{fmt}'.
                self.assertEqual(initial.name, f'test.{fmt}')

                # Pętla for: dla każdego elementu z range(4) podstawia idx i wykonuje blok.
                for idx in range(4):

                    # Zapisujemy wykres pod żądaną nazwą; funkcja zwraca rzeczywistą ścieżkę.
                    p = save_unique(fig, Path(d) / f'test.{fmt}', fmt)

                    # Przy pierwszym zapisie nazwa nie ma numeru.
                    if idx == 0:

                        # Oczekujemy np. test.png.
                        expected_name = 'test.' + fmt

                    # Następne zapisy mają kolejne numery w nawiasie.
                    else:

                        # Oczekujemy np. test(1).png.
                        expected_name = 'test(' + str(idx) + ').' + fmt

                    # Porównujemy faktyczną nazwę z oczekiwaną.
                    self.assertEqual(p.name, expected_name)

                    # Sprawdza, czy wynik jest większy od ustalonej granicy: p.stat().st_size, 900.
                    self.assertGreater(p.stat().st_size, 900)

                # Sprawdza, czy wynik jest równy oczekiwanej wartości: next_free_path(d, 'test', fmt).name,
                # f'test(4).{fmt}'.
                self.assertEqual(next_free_path(d, 'test', fmt).name, f'test(4).{fmt}')



# Grupuje testy GUIExportTests w klasie unittest.TestCase.
class GUIExportTests(unittest.TestCase):



    # Sprawdza dostępność środowiska graficznego przed całą grupą testów.
    @classmethod

    def setUpClass(cls):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Tworzy główne okno Tkinter; wynik trafia do w.
            w = tk.Tk()

            # Ukrywa okno na czas testu (w).
            w.withdraw()

            # Niszczy okno lub widget (w).
            w.destroy()

        # Obsługuje tk.TclError zamiast przerywać działanie bez komunikatu.
        except tk.TclError:

            # Zgłasza wyjątek unittest.SkipTest; wywołujący może go przechwycić przez except.
            raise unittest.SkipTest('Integracja GUI wymaga wyświetlacza/Xvfb.')



    # Przygotowuje niezależne dane lub okno przed każdym testem.
    def setUp(self):

        # Tworzy główne okno aplikacji; wynik trafia do self.app.
        self.app = StudioApp()

        # Ukrywa okno na czas testu (self.app).
        self.app.withdraw()

        # Sprawdza, czy warunek jest prawdziwy: self.app.load_path(ROOT / 'data' /
        # 'california_housing_z_problemami.csv').
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'california_housing_z_problemami.csv'))

        # Przełącza aktywną zakładkę (self.app.tabs).
        self.app.tabs.select(self.app.chart_tab)

        # Przetwarza oczekujące zdarzenia gui (self.app).
        self.app.update()



    # Sprząta zasoby po zakończeniu testu.
    def tearDown(self):

        # Anuluje oczekujące zdarzenia i bezpiecznie zamyka okno.
        self.app._on_close()



    # Przypadek testowy: pole nazwy własnej pozostaje puste do chwili wpisania przez użytkownika.
    def test_custom_starts_empty_and_never_autofilled(self):

        # Ustawia pierwszy obiekt lub parametr pomocniczy w a.
        a = self.app

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.file_name.get(), ''.
        self.assertEqual(a.file_name.get(), '')

        # Sprawdza, czy element lub tekst występuje w wyniku: 'histogram-current-MedInc',
        # a.default_file_label.get().
        self.assertIn('histogram-current-MedInc', a.default_file_label.get())

        # Ustawia a.chart_name na 'Punktowy (scatter)'.
        a.chart_name.set('Punktowy (scatter)')

        # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
        a.refresh_chart_options()

        # Ustawia a.y_column na 'MedHouseVal'.
        a.y_column.set('MedHouseVal')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.file_name.get(), ''.
        self.assertEqual(a.file_name.get(), '')

        # Sprawdza, czy element lub tekst występuje w wyniku: 'scatter-current-MedInc-MedHouseVal',
        # a.default_file_label.get().
        self.assertIn('scatter-current-MedInc-MedHouseVal', a.default_file_label.get())

        # Ustawia a.chart_source na 'raw'.
        a.chart_source.set('raw')

        # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
        a.refresh_chart_options()

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.file_name.get(), ''.
        self.assertEqual(a.file_name.get(), '')

        # Sprawdza, czy element lub tekst występuje w wyniku: 'scatter-raw-MedInc-MedHouseVal',
        # a.default_file_label.get().
        self.assertIn('scatter-raw-MedInc-MedHouseVal', a.default_file_label.get())

        # Ustawia a.file_name na 'Moja nazwa'.
        a.file_name.set('Moja nazwa')

        # Ustawia a.chart_name na 'Macierz korelacji'.
        a.chart_name.set('Macierz korelacji')

        # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
        a.refresh_chart_options()

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.file_name.get(), 'Moja nazwa'.
        self.assertEqual(a.file_name.get(), 'Moja nazwa')

        # Ustawia a.file_name na ''.
        a.file_name.set('')

        # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.file_name.get(), ''.
        self.assertEqual(a.file_name.get(), '')

        # Sprawdza, czy element lub tekst występuje w wyniku: 'korelacja-raw', a.default_file_label.get().
        self.assertIn('korelacja-raw', a.default_file_label.get())



    # Przypadek testowy: eksport bez podglądu i kolejne wolne numery.
    def test_direct_export_without_preview_and_pdf_and_numbering(self):

        # Ustawia pierwszy obiekt lub parametr pomocniczy w a.
        a = self.app

        # Sprawdza, czy wynik to none: a.figure.
        self.assertIsNone(a.figure)

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as d:

            # Tworzy obiekt Path reprezentujący ścieżkę; wynik trafia do a.export_directory.
            a.export_directory = Path(d)

            # Tworzy pustą kolekcję: listę ścieżek zapisanych w teście.
            paths = []



            # Zastępuje systemowy dialog w teście i zwraca kontrolowaną ścieżkę.
            def select_path(**kwargs):

                # Sprawdza, czy wynik jest równy oczekiwanej wartości: kwargs['initialdir'], d.
                self.assertEqual(kwargs['initialdir'], d)

                # Sprawdza, czy warunek jest prawdziwy:
                # kwargs['initialfile'].startswith('histogram-current-MedInc').
                self.assertTrue(kwargs['initialfile'].startswith('histogram-current-MedInc'))

                # Sprawdza, czy wynik jest równy oczekiwanej wartości: kwargs['filetypes'][0][1], '*.*'.
                self.assertEqual(kwargs['filetypes'][0][1], '*.*')

                # Ustawia ścieżkę pliku lub katalogu w path.
                path = Path(d) / kwargs['initialfile']

                # Dodaje element na końcu listy (paths).
                paths.append(path)

                # Zwraca wynik do miejsca, z którego wywołano funkcję: str(path).
                return str(path)

            # Na czas testu zastępuje rzeczywisty dialog kontrolowanym wynikiem (patch).
            with patch('studio.gui.filedialog.asksaveasfilename', side_effect=select_path):

                # Pętla for: dla każdego elementu z range(3) podstawia _ i wykonuje blok.
                for _ in range(3):

                    # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
                    a.save_chart('png')

                # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
                a.save_chart('pdf')

            # Sprawdza, czy wynik jest równy oczekiwanej wartości: [p.name for p in paths],
            # ['histogram-current-MedInc.png', 'histogram-current-MedInc(1).png', 'histogra….
            self.assertEqual([p.name for p in paths], [

                'histogram-current-MedInc.png',

                'histogram-current-MedInc(1).png',

                'histogram-current-MedInc(2).png',

                'histogram-current-MedInc.pdf'

            ])

            # Pętla for: dla każdego elementu z paths podstawia p i wykonuje blok.
            for p in paths:

                # Sprawdza, czy wynik jest większy od ustalonej granicy: p.stat().st_size, 1000.
                self.assertGreater(p.stat().st_size, 1000)

            # Sprawdza, czy wynik to none: a.figure.
            self.assertIsNone(a.figure)

            # Sprawdza, czy wynik jest równy oczekiwanej wartości: a.file_name.get(), ''.
            self.assertEqual(a.file_name.get(), '')



    # Przypadek testowy: eksport korzysta z nowych ustawień, nie ze starego podglądu.
    def test_export_uses_current_settings_not_existing_preview(self):

        # Ustawia pierwszy obiekt lub parametr pomocniczy w a.
        a = self.app

        # Rysuje podgląd w oknie bez zapisywania pliku.
        a.generate_chart()

        # Ustawia figurę podglądu przed eksportem w before_fig.
        before_fig = a.figure

        # Pobiera lub oblicza liczbę osi podglądu przed eksportem i zapisuje w before_axes.
        before_axes = len(a.figure.axes)

        # Ustawia a.chart_name na 'Macierz korelacji'.
        a.chart_name.set('Macierz korelacji')

        # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
        a.refresh_chart_options()

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as d:

            # Tworzy obiekt Path reprezentujący ścieżkę; wynik trafia do a.export_directory.
            a.export_directory = Path(d)

            # Na czas testu zastępuje rzeczywisty dialog kontrolowanym wynikiem (patch).
            with patch('studio.gui.filedialog.asksaveasfilename', return_value=str(Path(d) / 'korelacja-current.png')):

                # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
                a.save_chart('png')

            # Sprawdza, czy warunek jest prawdziwy: (Path(d) / 'korelacja-current.png').is_file().
            self.assertTrue((Path(d) / 'korelacja-current.png').is_file())

            # Sprawdza, czy to dokładnie ten sam obiekt w pamięci: a.figure, before_fig.
            self.assertIs(a.figure, before_fig)

            # Sprawdza, czy wynik jest równy oczekiwanej wartości: len(a.figure.axes), before_axes.
            self.assertEqual(len(a.figure.axes), before_axes)



    # Przypadek testowy: zmiana wykresów nie tworzy dodatkowych osi ani canvasu.
    def test_repeated_preview_correlation_and_histogram(self):

        # Ustawia pierwszy obiekt lub parametr pomocniczy w a.
        a = self.app

        # Ustawia fig na None (brak obiektu lub wartości na tym etapie).
        fig = None

        # Ustawia canvas na None (brak obiektu lub wartości na tym etapie).
        canvas = None

        # Ustawia toolbar na None (brak obiektu lub wartości na tym etapie).
        toolbar = None

        # Pętla for: dla każdego elementu z ['Macierz korelacji', 'Macierz korelacji', 'Histogram', 'Macierz
        # korelacji', 'Pudełkowy (box)'] podstawia kind i wykonuje blok.
        for kind in [

            'Macierz korelacji',

            'Macierz korelacji',

            'Histogram',

            'Macierz korelacji',

            'Pudełkowy (box)'

        ]:

            # Ustawia a.chart_name na kind.
            a.chart_name.set(kind)

            # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
            a.refresh_chart_options()

            # Rysuje podgląd w oknie bez zapisywania pliku.
            a.generate_chart()

            # Przetwarza oczekujące zdarzenia gui (a).
            a.update()

            # Sprawdza, czy warunek jest prawdziwy: a._has_chart.
            self.assertTrue(a._has_chart)

            # Wykonuje poniższy blok tylko wtedy, gdy fig is None.
            if fig is None:

                # Przypisuje do (fig, canvas, toolbar) wartość potrzebną w następnych instrukcjach.
                fig, canvas, toolbar = (a.figure, a.canvas, a.toolbar)

            # Sprawdza, czy to dokładnie ten sam obiekt w pamięci: a.figure, fig.
            self.assertIs(a.figure, fig)

            # Sprawdza, czy to dokładnie ten sam obiekt w pamięci: a.canvas, canvas.
            self.assertIs(a.canvas, canvas)

            # Sprawdza, czy to dokładnie ten sam obiekt w pamięci: a.toolbar, toolbar.
            self.assertIs(a.toolbar, toolbar)

            # Macierz korelacji ma dwie osie: macierz i pasek kolorów.
            if kind == 'Macierz korelacji':

                # Oczekujemy dokładnie dwóch osi.
                expected_axes = 2

            # Zwykłe wykresy mają tylko jeden obszar osi.
            else:

                # Oczekujemy dokładnie jednej osi.
                expected_axes = 1

            # Sprawdzamy, czy nie pozostały osie poprzedniego wykresu.
            self.assertEqual(len(a.figure.axes), expected_axes)



    # Przypadek testowy: ręczna nazwa w dialogu i brak nadpisywania.
    def test_native_dialog_manual_name_and_no_overwrite(self):

        # Ustawia pierwszy obiekt lub parametr pomocniczy w a.
        a = self.app

        # Tworzy tymczasowy katalog; with automatycznie usuwa go po zakończeniu bloku.
        with tempfile.TemporaryDirectory() as d:

            # Tworzy obiekt Path reprezentujący ścieżkę; wynik trafia do a.export_directory.
            a.export_directory = Path(d)

            # Ustawia ścieżkę wskazaną przez użytkownika w chosen.
            chosen = Path(d) / 'ręcznie wybrana.png'

            # Na czas testu zastępuje rzeczywisty dialog kontrolowanym wynikiem (patch).
            with patch('studio.gui.filedialog.asksaveasfilename', return_value=str(chosen)):

                # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
                a.save_chart('png')

                # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
                a.save_chart('png')

            # Sprawdza, czy warunek jest prawdziwy: chosen.is_file().
            self.assertTrue(chosen.is_file())

            # Sprawdza, czy warunek jest prawdziwy: (Path(d) / 'ręcznie wybrana(1).png').is_file().
            self.assertTrue((Path(d) / 'ręcznie wybrana(1).png').is_file())

# Ten blok uruchamia się tylko przy bezpośrednim uruchomieniu pliku, nie podczas importu.
if __name__ == '__main__':

    # Uruchamia wszystkie testy z tego modułu.
    unittest.main()

