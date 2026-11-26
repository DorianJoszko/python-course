"""Tkinter GUI (lab 8–9): niezależny podgląd i eksport bieżących parametrów."""

# Importuje funkcje systemowe, m.in. rozpoznanie Windows i zapis na dysk.
import os

# Importuje Path do wygodnej pracy ze ścieżkami.
from pathlib import Path

# Importuje Tkinter do tworzenia okien, kontrolek i dialogów.
import tkinter as tk

# Importuje Tkinter do tworzenia okien, kontrolek i dialogów.
from tkinter import ttk, filedialog, messagebox

# Importuje Pandas (pd) do tabel DataFrame, statystyk i CSV.
import pandas as pd

# Importuje Figure — obiekt przechowujący wykres i jego osie.
from matplotlib.figure import Figure

# Importuje most między Matplotlib a Tkinter oraz pasek narzędzi.
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

# Importuje DataSession z session — korzystamy z nich w tym module.
from .session import DataSession

# Importuje CHART_TYPES, chart_columns, parse_number z gui_logic — korzystamy z nich w tym module.
from .gui_logic import CHART_TYPES, chart_columns, parse_number

# Importuje draw_on_figure z plot_renderer — korzystamy z nich w tym module.
from .plot_renderer import draw_on_figure

# Importuje automatic_name, export_base, next_free_path, save_unique z file_names — korzystamy z nich w tym
# module.
from .file_names import automatic_name, export_base, next_free_path, save_unique



# Znajduje systemowy folder Pobrane, także gdy Windows przeniósł go w inne miejsce.
def downloads_folder():

    """Pobrane według Windows Known Folders; fallback dla innych systemów."""

    # Windows wymaga odczytania rzeczywistego położenia folderu Pobrane.
    if os.name == 'nt':

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Importuje ctypes do wywołania funkcji systemowych Windows (jak wywołania C).
            import ctypes

            # Importuje uuid do reprezentacji identyfikatora GUID.
            import uuid

            # Importuje ctypes do wywołania funkcji systemowych Windows (jak wywołania C).
            from ctypes import wintypes



            # Struktura C opisująca 16-bajtowy identyfikator GUID wymagany przez Windows.
            class GUID(ctypes.Structure):

                # Definiuje układ pól GUID zgodny z typami liczbowymi Windows API.
                _fields_ = [

                    ('Data1', wintypes.DWORD),

                    ('Data2', wintypes.WORD),

                    ('Data3', wintypes.WORD),

                    ('Data4', ctypes.c_ubyte * 8)

                ]

            # Ustawia identyfikator systemowego folderu Pobrane w g.
            g = uuid.UUID('374de290-123f-4565-9164-39c4925e467b')

            # Pobiera bajty identyfikatora GUID w kolejności wymaganej przez Windows.
            raw = g.bytes_le

            # Ustawia strukturę GUID w formacie wymaganym przez Windows w guid.
            guid = GUID.from_buffer_copy(raw)

            # Ustawia wskaźnik na napis zwracany przez Windows w ptr.
            ptr = ctypes.c_wchar_p()

            # Ustawia uchwyt do biblioteki systemowej shell32 w sh.
            sh = ctypes.windll.shell32

            # Wywołujemy Windows API przez ctypes; byref przekazuje adresy, jak & w C.
            # Kod 0 oznacza sukces; system zapisuje adres tekstu w ptr.
            if sh.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(ptr)) == 0:

                # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
                try:

                    # Pobiera lub oblicza ścieżkę pliku lub katalogu i zapisuje w path.
                    path = Path(ptr.value)

                    # Wykonuje poniższy blok tylko wtedy, gdy path.is_dir().
                    if path.is_dir():

                        # Zwraca wynik do miejsca, z którego wywołano funkcję: path.
                        return path

                # Ten blok wykona się zawsze — również po błędzie lub return.
                finally:

                    # Zwalnia pamięć przydzieloną przez Windows API dla zwróconej ścieżki.
                    ctypes.windll.ole32.CoTaskMemFree(ptr)

        # Obsługuje (AttributeError, OSError, ValueError) zamiast przerywać działanie bez komunikatu.
        except (AttributeError, OSError, ValueError):

            # Celowo nic nie robi — po nieudanej próbie zadziała rozwiązanie zapasowe.
            pass

    # Pętla for: dla każdego elementu z ('Downloads', 'Pobrane') podstawia name i wykonuje blok.
    for name in ('Downloads', 'Pobrane'):

        # Ustawia ścieżkę pliku lub katalogu w path.
        path = Path.home() / name

        # Wykonuje poniższy blok tylko wtedy, gdy path.is_dir().
        if path.is_dir():

            # Zwraca wynik do miejsca, z którego wywołano funkcję: path.
            return path

    # Zwraca wynik do miejsca, z którego wywołano funkcję: Path.home().
    return Path.home()



# Klasa aplikacji dziedziczy po tk.Tk, więc jest głównym oknem programu.
class StudioApp(tk.Tk):



    # Konstruktor: przygotowuje stan nowego obiektu (self to bieżący obiekt).
    def __init__(self):

        # Konstruktor: przygotowuje stan nowego obiektu (self to bieżący obiekt).
        super().__init__()

        # Ustawia tytuł okna lub wykresu.
        self.title('Studio jakości i wizualizacji danych — Projekt 2')

        # Ustawia początkowy rozmiar okna.
        self.geometry('1280x850')

        # Ustawia minimalne wymiary okna.
        self.minsize(960, 640)

        # Ustawia self.session na None (brak obiektu lub wartości na tym etapie).
        self.session = None

        # Ustawia self.current_path na None (brak obiektu lub wartości na tym etapie).
        self.current_path = None

        # Ustawia self.figure na None (brak obiektu lub wartości na tym etapie).
        self.figure = None

        # Ustawia self.canvas na None (brak obiektu lub wartości na tym etapie).
        self.canvas = None

        # Ustawia self.toolbar na None (brak obiektu lub wartości na tym etapie).
        self.toolbar = None

        # Ustawia informację, czy podgląd zawiera wykres w self._has_chart.
        self._has_chart = False

        # Ustawia self._plot_resize_job na None (brak obiektu lub wartości na tym etapie).
        self._plot_resize_job = None

        # Ustawia katalog eksportu w self.export_directory.
        self.export_directory = downloads_folder()

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.chart_name.
        self.chart_name = tk.StringVar(value='Histogram')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.chart_source.
        self.chart_source = tk.StringVar(value='current')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.source.
        self.source = tk.StringVar(value='current')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.x_column.
        self.x_column = tk.StringVar()

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.y_column.
        self.y_column = tk.StringVar()

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.chart_title.
        self.chart_title = tk.StringVar()

        # Tworzy puste pole nazwy własnej; automatyczna nazwa nigdy go nie uzupełnia.
        self.file_name = tk.StringVar(value='')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.default_file_label.
        self.default_file_label = tk.StringVar(value='Nazwa automatyczna: —')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.clean_column.
        self.clean_column = tk.StringVar()

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.missing_strategy.
        self.missing_strategy = tk.StringVar(value='Mediana')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.range_strategy.
        self.range_strategy = tk.StringVar(value='Oznacz')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.outlier_strategy.
        self.outlier_strategy = tk.StringVar(value='Oznacz')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.outlier_reason.
        self.outlier_reason = tk.StringVar(value='')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.minimum.
        self.minimum = tk.StringVar(value='0')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.maximum.
        self.maximum = tk.StringVar(value='52')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.factor.
        self.factor = tk.StringVar(value='1.5')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.status.
        self.status = tk.StringVar(value='Wczytaj CSV, aby rozpocząć.')

        # Tworzy zmienną tekstową powiązaną z GUI; wynik trafia do self.summary.
        self.summary = tk.StringVar(value='Brak danych')

        # Buduje główne okno, nagłówek, przyciski i cztery zakładki.
        self._setup_ui()

        # Pętla for: dla każdego elementu z (self.chart_name, self.chart_source, self.x_column, self.y_column,
        # self.file_name) podstawia var i wykonuje blok.
        for var in (self.chart_name, self.chart_source, self.x_column, self.y_column, self.file_name):

            # Uruchamia funkcję po zmianie zmiennej tkinter (var).
            var.trace_add('write', self._update_default_file_label)

        # Odświeża wszystkie zakładki i wybory po zmianie zbioru.
        self._refresh_all()

        # Wiąże zamknięcie okna z własną funkcją (self).
        self.protocol('WM_DELETE_WINDOW', self._on_close)



    # Buduje główne okno, nagłówek, przyciski i cztery zakładki.
    def _setup_ui(self):

        # Tworzy ramkę grupującą widgety; wynik trafia do header.
        header = ttk.Frame(self, padding=(16, 12))

        # Rozmieszcza widget metodą pack (header).
        header.pack(fill='x')

        # Tworzy etykietę „Studio jakości i wizualizacji danych” i umieszcza w ramce metodą pack.
        ttk.Label(

            header,

            text='Studio jakości i wizualizacji danych',

            font=('Segoe UI', 18, 'bold')

        ).pack(anchor='w')

        # Tworzy etykietę „Programowanie V  •  Projekt 2  •  Laboratoria 6–9” i umieszcza w ramce metodą pack.
        ttk.Label(header, text='Programowanie V  •  Projekt 2  •  Laboratoria 6–9').pack(anchor='w')

        # Tworzy ramkę grupującą widgety; wynik trafia do row.
        row = ttk.Frame(self, padding=(16, 2, 16, 12))

        # Rozmieszcza widget metodą pack (row).
        row.pack(fill='x')

        # Tworzy przycisk „Otwórz CSV”; kliknięcie uruchamia self.open_csv i umieszcza w ramce metodą pack.
        ttk.Button(row, text='Otwórz CSV', command=self.open_csv).pack(side='left', padx=(0, 8))

        # Tworzy przycisk „Załaduj przykładowe dane”; kliknięcie uruchamia self.open_example i umieszcza w ramce
        # metodą pack.
        ttk.Button(row, text='Załaduj przykładowe dane', command=self.open_example).pack(side='left', padx=(0, 8))

        # Tworzy przycisk „Przywróć dane surowe”; kliknięcie uruchamia self.reset_data i umieszcza w ramce
        # metodą pack.
        ttk.Button(row, text='Przywróć dane surowe', command=self.reset_data).pack(side='left', padx=(0, 8))

        # Tworzy etykietę powiązaną z self.summary i umieszcza w ramce metodą pack.
        ttk.Label(row, textvariable=self.summary).pack(side='left', padx=10)

        # Tworzy panel zakładek; wynik trafia do self.tabs.
        self.tabs = ttk.Notebook(self)

        # Rozmieszcza widget metodą pack (self.tabs).
        self.tabs.pack(fill='both', expand=True, padx=10, pady=(0, 8))

        # Tworzy ramkę grupującą widgety; wynik trafia do self.data_tab.
        self.data_tab = ttk.Frame(self.tabs, padding=10)

        # Tworzy ramkę grupującą widgety; wynik trafia do self.clean_tab.
        self.clean_tab = ttk.Frame(self.tabs, padding=10)

        # Tworzy ramkę grupującą widgety; wynik trafia do self.chart_tab.
        self.chart_tab = ttk.Frame(self.tabs, padding=10)

        # Tworzy ramkę grupującą widgety; wynik trafia do self.report_tab.
        self.report_tab = ttk.Frame(self.tabs, padding=10)

        # Pętla for: dla każdego elementu z ((self.data_tab, 'Dane i profil'), (self.clean_tab, 'Czyszczenie'),
        # (self.chart_tab, 'Wykresy i korelacja'), (self. podstawia (tab, title) i wykonuje blok.
        for tab, title in (

            (self.data_tab, 'Dane i profil'),

            (self.clean_tab, 'Czyszczenie'),

            (self.chart_tab, 'Wykresy i korelacja'),

            (self.report_tab, 'Raport i eksport')

        ):

            # Dodaje element (self.tabs).
            self.tabs.add(tab, text=title)

        # Buduje zakładkę podglądu danych i statystyk.
        self._data_ui()

        # Buduje zakładkę czyszczenia z wyborem kolumny i strategiami.
        self._clean_ui()

        # Buduje zakładkę wyboru parametrów, podglądu i eksportu wykresu.
        self._chart_ui()

        # Buduje zakładkę raportu zmian oraz przyciski eksportu.
        self._report_ui()

        # Tworzy etykietę powiązaną z self.status i umieszcza w ramce metodą pack.
        ttk.Label(self, textvariable=self.status).pack(fill='x', padx=16, pady=(0, 9))



    # Tworzy tabelę Treeview z dwoma paskami przewijania i zwraca ją.
    @staticmethod

    def _tree(parent):

        # Tworzy ramkę grupującą widgety; wynik trafia do frame.
        frame = ttk.Frame(parent)

        # Rozmieszcza widget metodą pack (frame).
        frame.pack(fill='both', expand=True, padx=4, pady=4)

        # Tworzy tabelę Treeview; wynik trafia do tree.
        tree = ttk.Treeview(frame, show='headings')

        # Tworzy pasek przewijania; kliknięcie uruchamia tree.yview; wynik trafia do sy.
        sy = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)

        # Tworzy pasek przewijania; kliknięcie uruchamia tree.xview; wynik trafia do sx.
        sx = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)

        # Zmienia ustawienia widgetu (tree).
        tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        # Rozmieszcza widget w siatce wierszy i kolumn (tree).
        tree.grid(row=0, column=0, sticky='nsew')

        # Rozmieszcza widget w siatce wierszy i kolumn (sy).
        sy.grid(row=0, column=1, sticky='ns')

        # Rozmieszcza widget w siatce wierszy i kolumn (sx).
        sx.grid(row=1, column=0, sticky='ew')

        # Ustawia sposób rozciągania kolumny siatki (frame).
        frame.columnconfigure(0, weight=1)

        # Ustawia sposób rozciągania wiersza siatki (frame).
        frame.rowconfigure(0, weight=1)

        # Zwraca wynik do miejsca, z którego wywołano funkcję: tree.
        return tree



    # Zastępuje zawartość tabeli nowymi nagłówkami i rekordami.
    def _fill_tree(self, tree, headers, rows):

        # Usuwa dotychczasowe wiersze tabeli (tree).
        tree.delete(*tree.get_children())

        # Ustawia tree['columns'] zgodnie z aktualnym stanem danych.
        tree['columns'] = headers

        # Pętla for: dla każdego elementu z headers podstawia h i wykonuje blok.
        for h in headers:

            # Ustawia nagłówek kolumny tabeli (tree).
            tree.heading(h, text=h)

            # Ustawia szerokość i wyrównanie kolumny tabeli (tree).
            tree.column(h, width=140, stretch=True, anchor='w')

        # Pętla for: dla każdego elementu z rows podstawia record i wykonuje blok.
        for record in rows:

            # Tworzy pustą kolekcję: listę sformatowanych wartości jednego rekordu.
            display_values = []

            # Pętla for: dla każdego elementu z record podstawia value i wykonuje blok.
            for value in record:

                # Wykonuje poniższy blok tylko wtedy, gdy pd.isna(value).
                if pd.isna(value):

                    # Ustawia tekst wyświetlany w tabeli w text.
                    text = '—'

                # Wykonuje poniższy blok tylko wtedy, gdy isinstance(value, float).
                elif isinstance(value, float):

                    # Ustawia tekst wyświetlany w tabeli w text.
                    text = f'{value:.5g}'

                # W przeciwnym przypadku wykonuje alternatywną gałąź.
                else:

                    # Pobiera lub oblicza tekst wyświetlany w tabeli i zapisuje w text.
                    text = str(value)

                # Dodaje element na końcu listy (display_values).
                display_values.append(text)

            # Dodaje wiersz do tabeli (tree).
            tree.insert('', 'end', values=display_values)



    # Buduje zakładkę podglądu danych i statystyk.
    def _data_ui(self):

        # Tworzy ramkę grupującą widgety; wynik trafia do bar.
        bar = ttk.Frame(self.data_tab)

        # Rozmieszcza widget metodą pack (bar).
        bar.pack(fill='x', pady=(0, 8))

        # Tworzy etykietę „Źródło danych:” i umieszcza w ramce metodą pack.
        ttk.Label(bar, text='Źródło danych:').pack(side='left')

        # Tworzy listę rozwijaną powiązaną z self.source; wynik trafia do box.
        box = ttk.Combobox(bar, textvariable=self.source, values=['current', 'raw'], width=12, state='readonly')

        # Rozmieszcza widget metodą pack (box).
        box.pack(side='left', padx=8)

        # Wiąże zdarzenie z funkcją obsługującą (box).
        box.bind('<<ComboboxSelected>>', self.refresh_data_tab)

        # Tworzy etykietę „—”; wynik trafia do self.data_metrics.
        self.data_metrics = ttk.Label(bar, text='—')

        # Rozmieszcza widget metodą pack (self.data_metrics).
        self.data_metrics.pack(side='left', padx=15)

        # Tworzy panel z regulowanym podziałem; wynik trafia do panes.
        panes = ttk.Panedwindow(self.data_tab, orient='vertical')

        # Rozmieszcza widget metodą pack (panes).
        panes.pack(fill='both', expand=True)

        # Tworzy ramkę z nagłówkiem „Podgląd pierwszych 80 wierszy”; wynik trafia do a.
        a = ttk.LabelFrame(panes, text='Podgląd pierwszych 80 wierszy')

        # Tworzy ramkę z nagłówkiem „Profil kolumn i statystyki”; wynik trafia do b.
        b = ttk.LabelFrame(panes, text='Profil kolumn i statystyki')

        # Dodaje element (panes).
        panes.add(a, weight=3)

        # Dodaje element (panes).
        panes.add(b, weight=2)

        # Tworzy tabelę Treeview z dwoma paskami przewijania i zwraca ją; wynik trafia do self.data_tree.
        self.data_tree = self._tree(a)

        # Tworzy tabelę Treeview z dwoma paskami przewijania i zwraca ją; wynik trafia do self.profile_tree.
        self.profile_tree = self._tree(b)



    # Buduje zakładkę czyszczenia z wyborem kolumny i strategiami.
    def _clean_ui(self):

        # Tworzy płótno Tkinter; wynik trafia do canvas.
        canvas = tk.Canvas(self.clean_tab, highlightthickness=0)

        # Tworzy pionowy pasek przewijania; przesunięcie zmienia widoczną część canvasu.
        sb = ttk.Scrollbar(self.clean_tab, orient='vertical', command=canvas.yview)

        # Zmienia ustawienia widgetu (canvas).
        canvas.configure(yscrollcommand=sb.set)

        # Rozmieszcza widget metodą pack (sb).
        sb.pack(side='right', fill='y')

        # Rozmieszcza widget metodą pack (canvas).
        canvas.pack(side='left', fill='both', expand=True)

        # Tworzy ramkę grupującą widgety; wynik trafia do inside.
        inside = ttk.Frame(canvas)

        # Umieszczamy ramkę inside w przewijanym canvasie; zapamiętujemy jej identyfikator.
        window_id = canvas.create_window((0, 0), window=inside, anchor='nw')



        # Funkcja lokalna wywoływana po zmianie rozmiaru ramki inside.
        def update_scroll_region(event):

            # bbox('all') wyznacza prostokąt obejmujący całą zawartość płótna.
            canvas.configure(scrollregion=canvas.bbox('all'))



        # Funkcja lokalna wywoływana po zmianie szerokości płótna.
        def update_content_width(event):

            # event.width to nowa szerokość; dopasowujemy do niej ramkę inside.
            canvas.itemconfigure(window_id, width=event.width)



        # Gdy zmieni się zawartość, aktualizujemy obszar przewijania.
        inside.bind('<Configure>', update_scroll_region)

        # Gdy zmieni się rozmiar płótna, dopasowujemy szerokość zawartości.
        canvas.bind('<Configure>', update_content_width)

        # Tworzy ramkę z nagłówkiem „Operacje podstawowe — cały zbiór”; wynik trafia do f.
        f = ttk.LabelFrame(inside, text='Operacje podstawowe — cały zbiór', padding=12)

        # Rozmieszcza widget metodą pack (f).
        f.pack(fill='x', pady=8)

        # Tworzy przycisk „Usuń pełne duplikaty”; kliknięcie uruchamia self._click_duplicates i umieszcza w
        # ramce metodą pack.
        ttk.Button(f, text='Usuń pełne duplikaty', command=self._click_duplicates).pack(side='left', padx=5)

        # Tworzy przycisk „Usuń wiersze z brakami w dowolnej kolumnie”; kliknięcie uruchamia
        # self._click_drop_missing i umieszcza w ramce metodą pack.
        ttk.Button(

            f,

            text='Usuń wiersze z brakami w dowolnej kolumnie',

            command=self._click_drop_missing

        ).pack(side='left', padx=5)

        # Tworzy ramkę z nagłówkiem „Kolumna do operacji szczegółowych i uzupełnianie braków”; wynik trafia do
        # f.
        f = ttk.LabelFrame(inside, text='Kolumna do operacji szczegółowych i uzupełnianie braków', padding=12)

        # Rozmieszcza widget metodą pack (f).
        f.pack(fill='x', pady=8)

        # Tworzy etykietę „Kolumna” i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Label(f, text='Kolumna').grid(row=0, column=0, sticky='w')

        # Tworzy listę rozwijaną powiązaną z self.clean_column; wynik trafia do self.clean_box.
        self.clean_box = ttk.Combobox(f, textvariable=self.clean_column, state='readonly', width=25)

        # Rozmieszcza widget w siatce wierszy i kolumn (self.clean_box).
        self.clean_box.grid(row=1, column=0, padx=5, pady=5)

        # Tworzy etykietę „Strategia” i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Label(f, text='Strategia').grid(row=0, column=1, sticky='w')

        # Tworzy listę rozwijaną powiązaną z self.missing_strategy i umieszcza w siatce (row = wiersz, column =
        # kolumna).
        ttk.Combobox(

            f,

            textvariable=self.missing_strategy,

            values=['Mediana', 'Średnia', 'Dominanta'],

            state='readonly',

            width=17

        ).grid(row=1, column=1, padx=5)

        # Tworzy przycisk „Uzupełnij braki”; kliknięcie uruchamia self._click_fill_missing i umieszcza w siatce
        # (row = wiersz, column = kolumna).
        ttk.Button(f, text='Uzupełnij braki', command=self._click_fill_missing).grid(row=1, column=2, padx=5)

        # Tworzy ramkę z nagłówkiem „Kontrola zakresu”; wynik trafia do f.
        f = ttk.LabelFrame(inside, text='Kontrola zakresu', padding=12)

        # Rozmieszcza widget metodą pack (f).
        f.pack(fill='x', pady=8)

        # Pętla for: dla każdego elementu z ((0, 'Minimum', self.minimum), (1, 'Maksimum', self.maximum))
        # podstawia (index, label, var) i wykonuje blok.
        for index, label, var in ((0, 'Minimum', self.minimum), (1, 'Maksimum', self.maximum)):

            # Tworzy etykietę i umieszcza w siatce (row = wiersz, column = kolumna).
            ttk.Label(f, text=label).grid(row=0, column=index, sticky='w')

            # Tworzy pole tekstowe powiązaną z var i umieszcza w siatce (row = wiersz, column = kolumna).
            ttk.Entry(f, textvariable=var, width=15).grid(row=1, column=index, padx=5)

        # Tworzy etykietę „Strategia” i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Label(f, text='Strategia').grid(row=0, column=2, sticky='w')

        # Tworzy listę rozwijaną powiązaną z self.range_strategy i umieszcza w siatce (row = wiersz, column =
        # kolumna).
        ttk.Combobox(

            f,

            textvariable=self.range_strategy,

            values=['Oznacz', 'Zamień na brak', 'Przytnij'],

            state='readonly',

            width=17

        ).grid(row=1, column=2, padx=5)

        # Tworzy przycisk „Sprawdź naruszenia”; kliknięcie uruchamia self.check_range i umieszcza w siatce (row
        # = wiersz, column = kolumna).
        ttk.Button(f, text='Sprawdź naruszenia', command=self.check_range).grid(row=1, column=3, padx=5)

        # Tworzy przycisk „Zastosuj regułę”; kliknięcie uruchamia self._click_range i umieszcza w siatce (row =
        # wiersz, column = kolumna).
        ttk.Button(f, text='Zastosuj regułę', command=self._click_range).grid(row=1, column=4, padx=5)

        # Tworzy ramkę z nagłówkiem „Wartości odstające IQR”; wynik trafia do f.
        f = ttk.LabelFrame(inside, text='Wartości odstające IQR', padding=12)

        # Rozmieszcza widget metodą pack (f).
        f.pack(fill='x', pady=8)

        # Tworzy etykietę „Mnożnik IQR” i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Label(f, text='Mnożnik IQR').grid(row=0, column=0, sticky='w')

        # Tworzy pole tekstowe powiązaną z self.factor i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Entry(f, textvariable=self.factor, width=15).grid(row=1, column=0, padx=5)

        # Tworzy etykietę „Strategia” i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Label(f, text='Strategia').grid(row=0, column=1, sticky='w')

        # Tworzy listę rozwijaną powiązaną z self.outlier_strategy i umieszcza w siatce (row = wiersz, column =
        # kolumna).
        ttk.Combobox(

            f,

            textvariable=self.outlier_strategy,

            values=['Oznacz', 'Przytnij', 'Usuń', 'Pozostaw'],

            state='readonly',

            width=17

        ).grid(row=1, column=1, padx=5)

        # Tworzy przycisk „Sprawdź IQR”; kliknięcie uruchamia self.check_iqr i umieszcza w siatce (row = wiersz,
        # column = kolumna).
        ttk.Button(f, text='Sprawdź IQR', command=self.check_iqr).grid(row=1, column=2, padx=5)

        # Tworzy przycisk „Zastosuj strategię”; kliknięcie uruchamia self._click_iqr i umieszcza w siatce (row =
        # wiersz, column = kolumna).
        ttk.Button(f, text='Zastosuj strategię', command=self._click_iqr).grid(row=1, column=3, padx=5)

        # Tworzy etykietę „Uzasadnienie (opcjonalnie; puste = opis wybranej strategii)” i umieszcza w siatce
        # (row = wiersz, column = kolumna).
        ttk.Label(f, text='Uzasadnienie (opcjonalnie; puste = opis wybranej strategii)').grid(row=2, column=0, columnspan=4, sticky='w', pady=(10, 2))

        # Tworzy pole tekstowe powiązaną z self.outlier_reason i umieszcza w siatce (row = wiersz, column =
        # kolumna).
        ttk.Entry(f, textvariable=self.outlier_reason, width=70).grid(row=3, column=0, columnspan=4, sticky='we', padx=5)

        # Tworzy etykietę „Brak wykonanych operacji.”; wynik trafia do self.operation_result.
        self.operation_result = ttk.Label(inside, text='Brak wykonanych operacji.')

        # Rozmieszcza widget metodą pack (self.operation_result).
        self.operation_result.pack(anchor='w', pady=10)



    # Buduje zakładkę wyboru parametrów, podglądu i eksportu wykresu.
    def _chart_ui(self):

        # Tworzy ramkę z nagłówkiem „Parametry wizualizacji”; wynik trafia do f.
        f = ttk.LabelFrame(self.chart_tab, text='Parametry wizualizacji', padding=9)

        # Rozmieszcza widget metodą pack (f).
        f.pack(fill='x', pady=(0, 8))

        # Przechodzi po elementach wraz z ich numerami (enumerate zaczyna od 0).
        for i, label in enumerate(('Typ', 'Źródło', 'Kolumna X', 'Kolumna Y')):

            # Tworzy etykietę i umieszcza w siatce (row = wiersz, column = kolumna).
            ttk.Label(f, text=label).grid(row=0, column=i, sticky='w', padx=4)

        # Tworzy listę rozwijaną powiązaną z self.chart_name; wynik trafia do self.chart_type_box.
        self.chart_type_box = ttk.Combobox(

            f,

            textvariable=self.chart_name,

            values=list(CHART_TYPES),

            state='readonly',

            width=23

        )

        # Rozmieszcza widget w siatce wierszy i kolumn (self.chart_type_box).
        self.chart_type_box.grid(row=1, column=0, padx=4, pady=4)

        # Wiąże zdarzenie z funkcją obsługującą (self.chart_type_box).
        self.chart_type_box.bind('<<ComboboxSelected>>', self.refresh_chart_options)

        # Tworzy listę rozwijaną powiązaną z self.chart_source; wynik trafia do source.
        source = ttk.Combobox(

            f,

            textvariable=self.chart_source,

            values=['current', 'raw'],

            state='readonly',

            width=11

        )

        # Rozmieszcza widget w siatce wierszy i kolumn (source).
        source.grid(row=1, column=1, padx=4)

        # Wiąże zdarzenie z funkcją obsługującą (source).
        source.bind('<<ComboboxSelected>>', self.refresh_chart_options)

        # Tworzy listę rozwijaną powiązaną z self.x_column; wynik trafia do self.x_box.
        self.x_box = ttk.Combobox(f, textvariable=self.x_column, state='readonly', width=22)

        # Rozmieszcza widget w siatce wierszy i kolumn (self.x_box).
        self.x_box.grid(row=1, column=2, padx=4)

        # Tworzy listę rozwijaną powiązaną z self.y_column; wynik trafia do self.y_box.
        self.y_box = ttk.Combobox(f, textvariable=self.y_column, state='readonly', width=22)

        # Rozmieszcza widget w siatce wierszy i kolumn (self.y_box).
        self.y_box.grid(row=1, column=3, padx=4)

        # Tworzy etykietę „Tytuł (opcjonalnie)” i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Label(f, text='Tytuł (opcjonalnie)').grid(row=2, column=0, sticky='w', padx=4, pady=(8, 0))

        # Tworzy pole tekstowe powiązaną z self.chart_title i umieszcza w siatce (row = wiersz, column =
        # kolumna).
        ttk.Entry(f, textvariable=self.chart_title, width=43).grid(row=3, column=0, columnspan=2, sticky='we', padx=4, pady=3)

        # Tworzy etykietę „Niestandardowa nazwa pliku (opcjonalnie)” i umieszcza w siatce (row = wiersz, column
        # = kolumna).
        ttk.Label(f, text='Niestandardowa nazwa pliku (opcjonalnie)').grid(row=4, column=0, columnspan=2, sticky='w', padx=4, pady=(8, 0))

        # Tworzy pole tekstowe powiązaną z self.file_name i umieszcza w siatce (row = wiersz, column = kolumna).
        ttk.Entry(f, textvariable=self.file_name, width=43).grid(row=5, column=0, columnspan=2, sticky='we', padx=4, pady=3)

        # Tworzy etykietę powiązaną z self.default_file_label i umieszcza w siatce (row = wiersz, column =
        # kolumna).
        ttk.Label(f, textvariable=self.default_file_label, foreground='#4b6580').grid(row=6, column=0, columnspan=4, sticky='w', padx=4, pady=4)

        # Tworzy przycisk „Generuj wykres”; kliknięcie uruchamia self.generate_chart i umieszcza w siatce (row =
        # wiersz, column = kolumna).
        ttk.Button(f, text='Generuj wykres', command=self.generate_chart).grid(row=3, column=2, sticky='ew', padx=4)

        # Tworzy przycisk „Zapisz PNG”; kliknięcie uruchamia self._save_png i umieszcza w siatce (row = wiersz,
        # column = kolumna).
        ttk.Button(f, text='Zapisz PNG', command=self._save_png).grid(row=3, column=3, sticky='ew', padx=4)

        # Tworzy przycisk „Zapisz PDF”; kliknięcie uruchamia self._save_pdf i umieszcza w siatce (row = wiersz,
        # column = kolumna).
        ttk.Button(f, text='Zapisz PDF', command=self._save_pdf).grid(row=4, column=3, sticky='ew', padx=4)

        # Tworzy ramkę z nagłówkiem „Podgląd wykresu w oknie”; wynik trafia do self.chart_area.
        self.chart_area = ttk.LabelFrame(self.chart_tab, text='Podgląd wykresu w oknie', padding=6)

        # Rozmieszcza widget metodą pack (self.chart_area).
        self.chart_area.pack(fill='both', expand=True)

        # Tworzy etykietę „Wczytaj CSV, wybierz parametry i kliknij „Generuj wykres”.”; wynik trafia do
        # self.chart_placeholder.
        self.chart_placeholder = ttk.Label(self.chart_area, text='Wczytaj CSV, wybierz parametry i kliknij „Generuj wykres”.')

        # Rozmieszcza widget metodą pack (self.chart_placeholder).
        self.chart_placeholder.pack(expand=True)



    # Buduje zakładkę raportu zmian oraz przyciski eksportu.
    def _report_ui(self):

        # Tworzy ramkę grupującą widgety; wynik trafia do bar.
        bar = ttk.Frame(self.report_tab)

        # Rozmieszcza widget metodą pack (bar).
        bar.pack(fill='x', pady=6)

        # Tworzy przycisk „Zapisz oczyszczone CSV”; kliknięcie uruchamia self.save_csv i umieszcza w ramce
        # metodą pack.
        ttk.Button(bar, text='Zapisz oczyszczone CSV', command=self.save_csv).pack(side='left', padx=4)

        # Tworzy przycisk „Zapisz pełny raport”; kliknięcie uruchamia self.save_report i umieszcza w ramce
        # metodą pack.
        ttk.Button(bar, text='Zapisz pełny raport', command=self.save_report).pack(side='left', padx=4)

        # Tworzy przycisk „Odśwież raport”; kliknięcie uruchamia self.refresh_report i umieszcza w ramce metodą
        # pack.
        ttk.Button(bar, text='Odśwież raport', command=self.refresh_report).pack(side='left', padx=4)

        # Tworzy tabelę Treeview z dwoma paskami przewijania i zwraca ją; wynik trafia do self.report_tree.
        self.report_tree = self._tree(self.report_tab)



    # Wyświetla błąd w pasku statusu i oknie komunikatu.
    def _err(self, title, exc):

        # Ustawia self.status na f'{title}: {exc}'.
        self.status.set(f'{title}: {exc}')

        # Wyświetla okno błędu (messagebox).
        messagebox.showerror(title, str(exc), parent=self)



    # Zwraca sesję danych albo zgłasza błąd, gdy nie wczytano CSV.
    def _require_session(self):

        # Gdy nie wczytano pliku, nie można wykonywać operacji na danych.
        if self.session is None:

            # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
            raise ValueError('Najpierw wczytaj CSV.')

        # Zwraca wynik do miejsca, z którego wywołano funkcję: self.session.
        return self.session



    # Otwiera okno wyboru pliku CSV w ustalonej lokalizacji.
    def open_csv(self):

        # Ustawia ścieżkę wskazaną przez użytkownika w chosen.
        chosen = filedialog.askopenfilename(

            parent=self,

            title='Otwórz CSV',

            initialdir=r'C:\Users\joszk\Desktop\Semestr 7\programowanie v\python-course\Projekt_2\data',

            filetypes=[('Pliki CSV', '*.csv'), ('Wszystkie pliki', '*.*')]

        )

        # Tylko po wskazaniu ścieżki rozpoczynamy import.
        if chosen:

            # Próbuje wczytać plik; tylko sukces zastępuje bieżącą sesję.
            self.load_path(Path(chosen))



    # Wczytuje główny przykładowy plik z katalogu data projektu.
    def open_example(self):

        # Próbuje wczytać plik; tylko sukces zastępuje bieżącą sesję.
        self.load_path(Path(__file__).resolve().parent.parent / 'data' / 'california_housing_z_problemami.csv')



    # Próbuje wczytać plik; tylko sukces zastępuje bieżącą sesję.
    def load_path(self, path):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Pobiera lub oblicza nowo wczytaną sesję (jeszcze bez zastępowania poprzedniej) i zapisuje w
            # loaded.
            loaded = DataSession.from_csv(path)

        # Obsługuje (OSError, ValueError, UnicodeError) zamiast przerywać działanie bez komunikatu.
        except (OSError, ValueError, UnicodeError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd importu CSV', exc)

            # Kończy funkcję i zwraca False.
            return False

        # Ustawia sesję danych w self.session.
        self.session = loaded

        # Pobiera lub oblicza ścieżkę aktualnego CSV i zapisuje w self.current_path.
        self.current_path = Path(path)

        # Ustawia self.outlier_reason na ''.
        self.outlier_reason.set('')

        # Czyści wszystkie osie i odwołuje oczekujące odświeżenie, ale zachowuje widgety.
        self._clear_chart()

        # Odświeża wszystkie zakładki i wybory po zmianie zbioru.
        self._refresh_all()

        # Ustawia self.status na f'Wczytano: {Path(path).name}'.
        self.status.set(f'Wczytano: {Path(path).name}')

        # Przełącza aktywną zakładkę (self.tabs).
        self.tabs.select(self.data_tab)

        # Kończy funkcję i zwraca True.
        return True



    # Pyta o zgodę, a następnie przywraca dane surowe.
    def reset_data(self):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Ustawia bieżącą sesję danych w s.
            s = self._require_session()

            # Wykonuje poniższy blok tylko wtedy, gdy messagebox.askyesno('Reset danych', 'Przywrócić dane
            # surowe?', parent=self).
            if messagebox.askyesno('Reset danych', 'Przywrócić dane surowe?', parent=self):

                # Przywraca dane surowe (s).
                s.reset()

                # Po czyszczeniu odświeża GUI, usuwa stary podgląd i pokazuje wynik.
                self._after_operation('Przywrócono dane surowe.')

        # Obsługuje ValueError zamiast przerywać działanie bez komunikatu.
        except ValueError as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Reset danych', exc)



    # Aktualizuje podgląd, liczniki i profil wybranego źródła.
    def refresh_data_tab(self, event=None):

        # Gdy nie wczytano pliku, nie można wykonywać operacji na danych.
        if self.session is None:

            # Zmienia ustawienia widgetu (self.data_metrics).
            self.data_metrics.config(text='Brak danych')

            # Zastępuje zawartość tabeli nowymi nagłówkami i rekordami.
            self._fill_tree(self.data_tree, [], [])

            # Zastępuje zawartość tabeli nowymi nagłówkami i rekordami.
            self._fill_tree(self.profile_tree, [], [])

            # Kończy funkcję bez zwracania wartości.
            return

        # Pobiera lub oblicza słownik wyników profilowania i zapisuje w p.
        p = self.session.profile(self.source.get())

        # Zmienia ustawienia widgetu (self.data_metrics).
        self.data_metrics.config(text=f"Wiersze: {p['wiersze']:,} | Kolumny: {p['kolumny']} | Duplikaty: {p['duplikaty_pelne']}")

        # Pobiera lub oblicza tabelę lub kontener, zależnie od funkcji i zapisuje w frame.
        frame = self.session._source(self.source.get()).head(80)

        # Zastępuje zawartość tabeli nowymi nagłówkami i rekordami.
        self._fill_tree(self.data_tree, list(map(str, frame.columns)), frame.itertuples(index=False, name=None))

        # Tworzy pustą kolekcję: wiersze tabeli profilowania.
        items = []

        # Pętla for: dla każdego elementu z p['kolumny'].iterrows() podstawia (col, row) i wykonuje blok.
        for col, row in p['kolumny'].iterrows():

            # Ustawia statystyki konkretnej kolumny w st.
            st = p['statystyki'].loc[col]

            # Dodaje element na końcu listy (items).
            items.append((

                col,

                row['typ'],

                row['braki'],

                row['braki_proc'],

                row['unikalne'],

                st.get('mean'),

                st.get('min'),

                st.get('max')

            ))

        # Zastępuje zawartość tabeli nowymi nagłówkami i rekordami.
        self._fill_tree(

            self.profile_tree,

            ['Kolumna', 'Typ', 'Braki', 'Braki %', 'Unikalne', 'Średnia', 'Min', 'Maks'],

            items

        )



    # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
    def refresh_chart_options(self, event=None):

        # Pobiera lub oblicza wewnętrzny identyfikator rodzaju wykresu lub operacji i zapisuje w kind.
        kind = CHART_TYPES.get(self.chart_name.get(), 'histogram')

        # Jeśli istnieje wczytana sesja, korzystamy z jej danych.
        if self.session:

            # Zwraca dwie listy dopuszczalnych kolumn X i Y; wynik trafia do (xs, ys).
            xs, ys = chart_columns(self.session, kind, self.chart_source.get())

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Przypisuje do (xs, ys) wartość potrzebną w następnych instrukcjach.
            xs, ys = ([], [])

        # Ustawia self.x_box['values'] zgodnie z aktualnym stanem danych.
        self.x_box['values'] = xs

        # Ustawia self.y_box['values'] zgodnie z aktualnym stanem danych.
        self.y_box['values'] = ys

        # Wykonuje poniższy blok tylko wtedy, gdy self.x_column.get() not in xs.
        if self.x_column.get() not in xs:

            # Jeśli lista ma elementy, wybieramy pierwszą dostępną kolumnę.
            if xs:

                # Indeks 0 oznacza pierwszy element listy.
                self.x_column.set(xs[0])

            # W przeciwnym wypadku nie wybieramy żadnej kolumny.
            else:

                # Pusty tekst oznacza brak wyboru.
                self.x_column.set('')

        # Wykonuje poniższy blok tylko wtedy, gdy self.y_column.get() not in ys.
        if self.y_column.get() not in ys:

            # Wykonuje poniższy blok tylko wtedy, gdy len(ys) > 1 and ys[0] == self.x_column.get().
            if len(ys) > 1 and ys[0] == self.x_column.get():

                # Ustawia self.y_column na ys[1].
                self.y_column.set(ys[1])

            # Wykonuje poniższy blok tylko wtedy, gdy ys.
            elif ys:

                # Ustawia self.y_column na ys[0].
                self.y_column.set(ys[0])

            # W przeciwnym przypadku wykonuje alternatywną gałąź.
            else:

                # Ustawia self.y_column na ''.
                self.y_column.set('')

        # Dla obu list wykonujemy tę samą zasadę: brak kolumn blokuje listę.
        for box, columns in [(self.x_box, xs), (self.y_box, ys)]:

            # Jeżeli dostępna jest co najmniej jedna kolumna, lista jest aktywna.
            if columns:

                # readonly pozwala wybrać pozycję, ale nie wpisywać dowolnego tekstu.
                box.configure(state='readonly')

            # Gdy dany wykres nie używa osi lub nie ma odpowiednich danych:
            else:

                # disabled blokuje możliwość zmiany wyboru.
                box.configure(state='disabled')

        # Wylicza i pokazuje nazwę pliku; nie wpisuje jej w pole nazwy własnej.
        self._update_default_file_label()



    # Wylicza i pokazuje nazwę pliku; nie wpisuje jej w pole nazwy własnej.
    def _update_default_file_label(self, *_args):

        # Pobiera lub oblicza wewnętrzny identyfikator rodzaju wykresu lub operacji i zapisuje w kind.
        kind = CHART_TYPES.get(self.chart_name.get(), 'histogram')

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Pobiera lub oblicza nazwę pliku lub tekstową nazwę wykresu i zapisuje w name.
            name = automatic_name(kind, self.chart_source.get(), self.x_column.get(), self.y_column.get())

            # Pobiera lub oblicza nazwę wyświetlaną przed eksportem i zapisuje w shown.
            shown = export_base(

                self.file_name.get(),

                kind,

                self.chart_source.get(),

                self.x_column.get(),

                self.y_column.get()

            )

        # Obsługuje ValueError zamiast przerywać działanie bez komunikatu.
        except ValueError:

            # Ustawia nazwę pliku lub tekstową nazwę wykresu w name.
            name = '—'

            # Ustawia nazwę wyświetlaną przed eksportem w shown.
            shown = '—'

        # Ustawia self.default_file_label na f'Nazwa automatyczna: {name}  |  Do zapisu: {shown}.png / .pdf'.
        self.default_file_label.set(f'Nazwa automatyczna: {name}  |  Do zapisu: {shown}.png / .pdf')



    # Odświeża wszystkie zakładki i wybory po zmianie zbioru.
    def _refresh_all(self):

        # Jeśli istnieje wczytana sesja, korzystamy z jej danych.
        if self.session:

            # Pobiera lub oblicza listę kolumn i zapisuje w cols.
            cols = list(self.session.current.columns)

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Tworzy pustą kolekcję: listę kolumn.
            cols = []

        # Ustawia self.clean_box['values'] zgodnie z aktualnym stanem danych.
        self.clean_box['values'] = cols

        # Wykonuje poniższy blok tylko wtedy, gdy self.clean_column.get() not in cols.
        if self.clean_column.get() not in cols:

            # Jeśli poprzednia kolumna zniknęła, wybieramy pierwszą nową.
            if cols:

                # Ustawiamy pierwszą nazwę z listy.
                self.clean_column.set(cols[0])

            # Gdy nie ma kolumn, czyścimy wybór.
            else:

                # Ustawiamy pusty tekst.
                self.clean_column.set('')

        # Ogranicza dostępne kolumny X/Y zgodnie z rodzajem wykresu.
        self.refresh_chart_options()

        # Aktualizuje podgląd, liczniki i profil wybranego źródła.
        self.refresh_data_tab()

        # Przepisuje dziennik operacji do tabeli w GUI.
        self.refresh_report()

        # Ustawia self.summary na f'{self.current_path.name} • {len(self.session.current):,} wierszy •
        # Gdy istnieje sesja, pokazujemy nazwę pliku i rozmiar danych roboczych.
        if self.session:

            # len liczy wiersze, shape[1] kolumny; :, dodaje separator tysięcy.
            self.summary.set(f'{self.current_path.name} • {len(self.session.current):,} wierszy • {self.session.current.shape[1]} kolumn')

        # Bez wczytanego CSV nie ma czego podsumować.
        else:

            # Pokazujemy komunikat początkowy.
            self.summary.set('Brak danych')



    # Liczy naruszenia zakresu bez modyfikowania danych.
    def check_range(self):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Ustawia bieżącą sesję danych w s.
            s = self._require_session()

            # Pobiera lub oblicza dolną granicę zakresu i zapisuje w lo.
            lo = parse_number(self.minimum.get(), 'Minimum')

            # Pobiera lub oblicza górną granicę zakresu i zapisuje w hi.
            hi = parse_number(self.maximum.get(), 'Maksimum')

            # Zmienia ustawienia widgetu (self.operation_result).
            self.operation_result.config(text=f'Wykryto {s.range_mask(self.clean_column.get(), lo, hi).sum()} naruszeń zakresu; dane bez zmian.')

        # Obsługuje (ValueError, TypeError) zamiast przerywać działanie bez komunikatu.
        except (ValueError, TypeError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd zakresu', exc)



    # Pokazuje progi IQR i liczbę odstających bez modyfikacji.
    def check_iqr(self):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Ustawia bieżącą sesję danych w s.
            s = self._require_session()

            # Pobiera lub oblicza ramkę sekcji lub wartość współczynnika IQR i zapisuje w f.
            f = parse_number(self.factor.get(), 'Mnożnik IQR')

            # Pobiera lub oblicza nazwę analizowanej kolumny i zapisuje w col.
            col = self.clean_column.get()

            # Pobiera lub oblicza parę granic IQR lub None, gdy granic nie można wyznaczyć i zapisuje w bounds.
            bounds = s.iqr_bounds(col, f)

            # Jeśli IQR nie pozwala wyznaczyć progów, nie oznaczamy wartości odstających.
            if bounds is None:

                # Ustawia komunikat z wynikiem operacji w info.
                info = 'IQR: brak wyznaczalnych progów (za mało danych lub zerowy IQR); dane bez zmian.'

            # W przeciwnym przypadku wykonuje alternatywną gałąź.
            else:

                # Ustawia komunikat z wynikiem operacji w info.
                info = f'IQR (k={f:g}), progi [{bounds[0]:.6g}; {bounds[1]:.6g}]: wykryto {s.iqr_mask(col, f).sum()} odstających; dane bez zmian.'

            # Zmienia ustawienia widgetu (self.operation_result).
            self.operation_result.config(text=info)

        # Obsługuje (ValueError, TypeError) zamiast przerywać działanie bez komunikatu.
        except (ValueError, TypeError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd IQR', exc)



    # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
    def apply_operation(self, kind):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Ustawia bieżącą sesję danych w s.
            s = self._require_session()

            # Pobiera lub oblicza nazwę analizowanej kolumny i zapisuje w col.
            col = self.clean_column.get()

            # Sprawdza, czy użytkownik wybrał operację 'duplicates'.
            if kind == 'duplicates':

                # Ustawia liczbę rekordów objętych operacją w count.
                count = s.drop_exact_duplicates()

            # Sprawdza, czy użytkownik wybrał operację 'drop_missing'.
            elif kind == 'drop_missing':

                # Ustawia liczbę rekordów objętych operacją w count.
                count = s.drop_missing()

            # Sprawdza, czy użytkownik wybrał operację 'fill_missing'.
            elif kind == 'fill_missing':

                # Ustawia liczbę rekordów objętych operacją w count.
                count = s.fill_missing(col, {'Mediana': 'median', 'Średnia': 'mean', 'Dominanta': 'mode'}[self.missing_strategy.get()])

            # Sprawdza, czy użytkownik wybrał operację 'range'.
            elif kind == 'range':

                # Pobiera lub oblicza pierwszy obiekt lub parametr pomocniczy i zapisuje w a.
                a = parse_number(self.minimum.get(), 'Minimum')

                # Pobiera lub oblicza drugi obiekt lub parametr pomocniczy i zapisuje w b.
                b = parse_number(self.maximum.get(), 'Maksimum')

                # Ustawia wewnętrzny identyfikator wybranej strategii w strat.
                strat = {'Oznacz': 'mark', 'Zamień na brak': 'nan', 'Przytnij': 'clip'}[self.range_strategy.get()]

                # Wykonuje poniższy blok tylko wtedy, gdy strat != 'mark' and (not
                # messagebox.askyesno('Potwierdzenie', 'Zmienić wskazane wartości?', parent=self)).
                if strat != 'mark' and (not messagebox.askyesno('Potwierdzenie', 'Zmienić wskazane wartości?', parent=self)):

                    # Kończy funkcję bez zwracania wartości.
                    return

                # Ustawia liczbę rekordów objętych operacją w count.
                count = s.apply_range(col, a, b, strat)

            # Sprawdza, czy użytkownik wybrał operację 'iqr'.
            elif kind == 'iqr':

                # Pobiera lub oblicza ramkę sekcji lub wartość współczynnika IQR i zapisuje w f.
                f = parse_number(self.factor.get(), 'Mnożnik IQR')

                # Ustawia wewnętrzny identyfikator wybranej strategii w strat.
                strat = {

                    'Oznacz': 'mark',

                    'Przytnij': 'clip',

                    'Usuń': 'drop',

                    'Pozostaw': 'keep'

                }[self.outlier_strategy.get()]

                # Pobiera lub oblicza parę granic IQR lub None, gdy granic nie można wyznaczyć i zapisuje w
                # bounds.
                bounds = s.iqr_bounds(col, f)

                # Pobiera lub oblicza liczbę wykrytych obserwacji odstających i zapisuje w detected.
                detected = int(s.iqr_mask(col, f).sum())

                # Ustawia uzasadnienie strategii w reason.
                reason = self.outlier_reason.get().strip() or s.outlier_reason(strat)

                # Wykonuje poniższy blok tylko wtedy, gdy bounds is not None.
                if bounds is not None:

                    # Ustawia tekstową reprezentację progów IQR w thresholds.
                    thresholds = f'[{bounds[0]:.6g}; {bounds[1]:.6g}]'

                # W przeciwnym przypadku wykonuje alternatywną gałąź.
                else:

                    # Ustawia tekstową reprezentację progów IQR w thresholds.
                    thresholds = 'niewyznaczalne'

                # Jeśli użytkownik nie potwierdzi operacji, przerywamy bez zmiany danych.
                if not messagebox.askyesno(

                    'Potwierdzenie IQR',

                    f'Kolumna: {col}\nMnożnik IQR: {f:g}\nProgi: {thresholds}\nWykryte: {detected}\nStrategia: {self.outlier_strategy.get()}\nUzasadnienie: {reason}\n\nZastosować strategię?',

                    parent=self

                ):

                    # Kończy funkcję bez zwracania wartości.
                    return

                # Ustawia liczbę rekordów objętych operacją w count.
                count = s.handle_outliers(col, f, strat, reason=reason)

                # Ustawia self.outlier_reason na ''.
                self.outlier_reason.set('')

                # Po czyszczeniu odświeża GUI, usuwa stary podgląd i pokazuje wynik.
                self._after_operation(f'IQR: wykryto {detected}, rekordy objęte modyfikacją: {count}; progi: {thresholds}.')

                # Kończy funkcję bez zwracania wartości.
                return

            # W przeciwnym przypadku wykonuje alternatywną gałąź.
            else:

                # Zgłasza wyjątek ValueError; wywołujący może go przechwycić przez except.
                raise ValueError('Nieznana operacja.')

            # Po czyszczeniu odświeża GUI, usuwa stary podgląd i pokazuje wynik.
            self._after_operation(f'{kind}: liczba rekordów objętych operacją: {count}.')

        # Obsługuje (ValueError, KeyError, TypeError) zamiast przerywać działanie bez komunikatu.
        except (ValueError, KeyError, TypeError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd czyszczenia', exc)



    # Po czyszczeniu odświeża GUI, usuwa stary podgląd i pokazuje wynik.
    def _after_operation(self, info):

        # Czyści wszystkie osie i odwołuje oczekujące odświeżenie, ale zachowuje widgety.
        self._clear_chart()

        # Odświeża wszystkie zakładki i wybory po zmianie zbioru.
        self._refresh_all()

        # Zmienia ustawienia widgetu (self.operation_result).
        self.operation_result.config(text=info)

        # Ustawia self.status na info.
        self.status.set(info)



    # Tworzy figurę, płótno Tkinter i toolbar tylko przy pierwszym użyciu.
    def _ensure_canvas(self):

        # Gdy płótno wykresu już istnieje, korzystamy z niego zamiast tworzyć nowe.
        if self.canvas is not None:

            # Kończy funkcję bez zwracania wartości.
            return

        # Pobiera lub oblicza figurę Matplotlib (zawartość wykresu) i zapisuje w self.figure.
        self.figure = Figure(figsize=(8, 5), dpi=100, facecolor='white')

        # Ukrywa widget bez jego niszczenia (self.chart_placeholder).
        self.chart_placeholder.pack_forget()

        # Ustawia płótno osadzające figurę w Tkinter w self.canvas.
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.chart_area)

        # Rozmieszcza widget metodą pack (self.canvas.get_tk_widget()).
        self.canvas.get_tk_widget().pack(side='top', fill='both', expand=True)

        # Ustawia pasek narzędzi Matplotlib w self.toolbar.
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.chart_area, pack_toolbar=False)

        # Przetwarza oczekujące zdarzenia gui (self.toolbar).
        self.toolbar.update()

        # Rozmieszcza widget metodą pack (self.toolbar).
        self.toolbar.pack(side='bottom', fill='x')

        # Wiąże zdarzenie z funkcją obsługującą (self.canvas.get_tk_widget()).
        self.canvas.get_tk_widget().bind('<Configure>', self._schedule_resize, add='+')



    # Odkłada odświeżenie o 90 ms, aby nie rysować przy każdym ruchu okna.
    def _schedule_resize(self, _event=None):

        # Bez wykresu nie ma potrzeby przeliczania układu.
        if not self._has_chart:

            # Kończy funkcję bez zwracania wartości.
            return

        # Jeśli istnieje zaplanowane odświeżenie, anulujemy je przed kolejnym.
        if self._plot_resize_job is not None:

            # Anuluje zaplanowaną funkcję tkinter (self).
            self.after_cancel(self._plot_resize_job)

        # Ustawia identyfikator oczekującego odświeżenia w self._plot_resize_job.
        self._plot_resize_job = self.after(90, self._resize_layout)



    # Przelicza marginesy figury po zmianie rozmiaru okna.
    def _resize_layout(self):

        # Ustawia self._plot_resize_job na None (brak obiektu lub wartości na tym etapie).
        self._plot_resize_job = None

        # Wykonuje poniższy blok tylko wtedy, gdy self.canvas is not None and self.figure is not None and
        # self._has_chart.
        if self.canvas is not None and self.figure is not None and self._has_chart:

            # Dopasowuje marginesy, aby opisy nie zostały ucięte.
            self.figure.tight_layout()

            # Planuje przerysowanie, gdy pętla zdarzeń będzie wolna (self.canvas).
            self.canvas.draw_idle()



    # Czyści wszystkie osie i odwołuje oczekujące odświeżenie, ale zachowuje widgety.
    def _clear_chart(self):

        # Ustawia informację, czy podgląd zawiera wykres w self._has_chart.
        self._has_chart = False

        # Jeśli istnieje zaplanowane odświeżenie, anulujemy je przed kolejnym.
        if self._plot_resize_job is not None:

            # Anuluje zaplanowaną funkcję tkinter (self).
            self.after_cancel(self._plot_resize_job)

            # Ustawia self._plot_resize_job na None (brak obiektu lub wartości na tym etapie).
            self._plot_resize_job = None

        # Jeśli figura została już utworzona, można ją wyczyścić.
        if self.figure is not None:

            # Usuwa wszystkie osie i elementy figury, również pasek kolorów (self.figure).
            self.figure.clear()

        # Gdy płótno wykresu już istnieje, korzystamy z niego zamiast tworzyć nowe.
        if self.canvas is not None:

            # Planuje przerysowanie, gdy pętla zdarzeń będzie wolna (self.canvas).
            self.canvas.draw_idle()

            # Wykonuje poniższy blok tylko wtedy, gdy self.toolbar is not None.
            if self.toolbar is not None:

                # Przetwarza oczekujące zdarzenia gui (self.toolbar).
                self.toolbar.update()

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Rozmieszcza widget metodą pack (self.chart_placeholder).
            self.chart_placeholder.pack(expand=True)



    # Odczytuje aktualne ustawienia wykresu z kontrolek GUI.
    def _parameters(self):

        # Ustawia sesję danych w session.
        session = self._require_session()

        # Ustawia wewnętrzny identyfikator rodzaju wykresu lub operacji w kind.
        kind = CHART_TYPES[self.chart_name.get()]

        # Pobiera lub oblicza źródło danych (raw/current) i zapisuje w source.
        source = self.chart_source.get()

        # Wykonuje poniższy blok tylko wtedy, gdy kind != 'correlation'.
        if kind != 'correlation':

            # Pobiera wartość; wynik trafia do x.
            x = self.x_column.get()

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Przypisuje do x wartość potrzebną w następnych instrukcjach.
            x = ''

        # Wykres punktowy wymaga dwóch kolumn liczbowych.
        if kind == 'scatter':

            # Pobiera wartość; wynik trafia do y.
            y = self.y_column.get()

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Przypisuje do y wartość potrzebną w następnych instrukcjach.
            y = ''

        # Pobiera lub oblicza tytuł wykresu podany przez użytkownika i zapisuje w title.
        title = self.chart_title.get().strip()

        # Zwraca wynik do miejsca, z którego wywołano funkcję: (session, kind, source, x, y, title).
        return (session, kind, source, x, y, title)



    # Rysuje podgląd w oknie bez zapisywania pliku.
    def generate_chart(self):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Odczytuje aktualne ustawienia wykresu z kontrolek GUI; wynik trafia do (session, kind, source, x,
            # y, title).
            session, kind, source, x, y, title = self._parameters()

            # Tworzy figurę, płótno Tkinter i toolbar tylko przy pierwszym użyciu.
            self._ensure_canvas()

            # Rysuje nowy wykres w przekazanej figurze, usuwając jej poprzednie osie.
            draw_on_figure(self.figure, session, kind, x, y, source, title)

            # Przetwarza oczekujące zdarzenia gui (self.toolbar).
            self.toolbar.update()

            # Natychmiast przerysowuje wykres (self.canvas).
            self.canvas.draw()

            # Ustawia informację, czy podgląd zawiera wykres w self._has_chart.
            self._has_chart = True

            # Ustawia self.status na f'Podgląd: {self.chart_name.get()} ({source}) — nie zapisano pliku.'.
            self.status.set(f'Podgląd: {self.chart_name.get()} ({source}) — nie zapisano pliku.')

        # Obsługuje (ValueError, TypeError, KeyError, tk.TclError) zamiast przerywać działanie bez komunikatu.
        except (ValueError, TypeError, KeyError, tk.TclError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Nie można wygenerować podglądu', exc)



    # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
    def save_chart(self, fmt):

        """Zapisuje NOWĄ, osobną figurę z aktualnych kontrolek, bez zmiany podglądu."""

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Odczytuje aktualne ustawienia wykresu z kontrolek GUI; wynik trafia do (session, kind, source, x,
            # y, title).
            session, kind, source, x, y, title = self._parameters()

            # Pobiera lub oblicza nazwę pliku lub tekstową nazwę wykresu i zapisuje w name.
            name = export_base(self.file_name.get(), kind, source, x, y)

            # Pobiera lub oblicza pierwszą wolną proponowaną nazwę i zapisuje w initial.
            initial = next_free_path(self.export_directory, name, fmt)

        # Obsługuje (ValueError, OSError) zamiast przerywać działanie bez komunikatu.
        except (ValueError, OSError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Niepoprawne parametry eksportu', exc)

            # Kończy funkcję bez zwracania wartości.
            return

        # Ustawia ścieżkę pliku lub katalogu w path.
        path = filedialog.asksaveasfilename(

            parent=self,

            title='Zapisz wykres',

            initialdir=str(self.export_directory),

            initialfile=initial.name,

            defaultextension='.' + fmt,

            filetypes=[(f'{fmt.upper()} — wszystkie pliki', '*.*'), (fmt.upper(), f'*.{fmt}')]

        )

        # Anulowanie okna oznacza brak ścieżki — kończymy bez zapisu.
        if not path:

            # Kończy funkcję bez zwracania wartości.
            return

        # Pobiera lub oblicza ścieżkę wybraną w oknie zapisu i zapisuje w requested.
        requested = Path(path)

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Pobiera lub oblicza obiekt Figure przechowujący wykres i zapisuje w fig.
            fig = Figure(figsize=(9, 6), dpi=110, facecolor='white')

            # Rysuje nowy wykres w przekazanej figurze, usuwając jej poprzednie osie.
            draw_on_figure(fig, session, kind, x, y, source, title)

            # Pobiera lub oblicza ścieżkę faktycznie zapisanego wykresu i zapisuje w saved.
            saved = save_unique(fig, requested, fmt)

        # Obsługuje (ValueError, OSError, TypeError) zamiast przerywać działanie bez komunikatu.
        except (ValueError, OSError, TypeError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd eksportu wykresu', exc)

            # Kończy funkcję bez zwracania wartości.
            return

        # Ustawia katalog eksportu w self.export_directory.
        self.export_directory = saved.parent

        # Ustawia self.status na f'Zapisano {fmt.upper()}: {saved}'.
        self.status.set(f'Zapisano {fmt.upper()}: {saved}')



    # Pyta o miejsce zapisu i eksportuje robocze dane do CSV.
    def save_csv(self):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Ustawia bieżącą sesję danych w s.
            s = self._require_session()

        # Obsługuje ValueError zamiast przerywać działanie bez komunikatu.
        except ValueError as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Brak danych', exc)

            # Kończy funkcję bez zwracania wartości.
            return

        # Ustawia ścieżkę wskazaną przez użytkownika w chosen.
        chosen = filedialog.asksaveasfilename(

            parent=self,

            initialfile='cleaned.csv',

            defaultextension='.csv',

            filetypes=[('CSV', '*.csv')]

        )

        # Jeśli użytkownik anulował dialog, nie wykonujemy operacji.
        if not chosen:

            # Kończy funkcję bez zwracania wartości.
            return

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Zapisuje oczyszczone dane do csv (s).
            s.export_csv(chosen)

        # Obsługuje (OSError, ValueError) zamiast przerywać działanie bez komunikatu.
        except (OSError, ValueError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd zapisu CSV', exc)

            # Kończy funkcję bez zwracania wartości.
            return

        # Ustawia self.status na f'Zapisano CSV: {chosen}'.
        self.status.set(f'Zapisano CSV: {chosen}')



    # Pyta o katalog i eksportuje profil oraz historię zmian.
    def save_report(self):

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Ustawia bieżącą sesję danych w s.
            s = self._require_session()

        # Obsługuje ValueError zamiast przerywać działanie bez komunikatu.
        except ValueError as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Brak danych', exc)

            # Kończy funkcję bez zwracania wartości.
            return

        # Ustawia ścieżkę wskazaną przez użytkownika w chosen.
        chosen = filedialog.askdirectory(parent=self, title='Wybierz katalog raportu')

        # Jeśli użytkownik anulował dialog, nie wykonujemy operacji.
        if not chosen:

            # Kończy funkcję bez zwracania wartości.
            return

        # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
        try:

            # Zapisuje raporty i historię operacji (s).
            s.export_report(chosen)

        # Obsługuje (OSError, ValueError) zamiast przerywać działanie bez komunikatu.
        except (OSError, ValueError) as exc:

            # Wyświetla błąd w pasku statusu i oknie komunikatu.
            self._err('Błąd raportu', exc)

            # Kończy funkcję bez zwracania wartości.
            return

        # Ustawia self.status na f'Zapisano raport: {chosen}'.
        self.status.set(f'Zapisano raport: {chosen}')



    # Przepisuje dziennik operacji do tabeli w GUI.
    def refresh_report(self):

        # Jeśli istnieje wczytana sesja, korzystamy z jej danych.
        if self.session:

            # Ustawia historię operacji do wyświetlenia w logs.
            logs = self.session.audit_log

        # W przeciwnym przypadku wykonuje alternatywną gałąź.
        else:

            # Tworzy pustą kolekcję: historię operacji do wyświetlenia.
            logs = []

        # Tworzy pustą kolekcję: listę rekordów do wyświetlenia.
        records = []

        # Przechodzi po elementach wraz z ich numerami (enumerate zaczyna od 0).
        for i, entry in enumerate(logs):

            # Ustawia jeden rekord w tabeli w record.
            record = (

                i + 1,

                entry.get('czas'),

                entry.get('operacja'),

                entry.get('rekordy_przed'),

                entry.get('rekordy_po'),

                entry.get('rekordy_dotkniete'),

                entry.get('parametry')

            )

            # Dodaje element na końcu listy (records).
            records.append(record)

        # Zastępuje zawartość tabeli nowymi nagłówkami i rekordami.
        self._fill_tree(

            self.report_tree,

            ['Lp', 'Czas', 'Operacja', 'Przed', 'Po', 'Dotknięte', 'Parametry'],

            records

        )



    # Anuluje oczekujące zdarzenia i bezpiecznie zamyka okno.
    def _on_close(self):

        # Jeśli istnieje zaplanowane odświeżenie, anulujemy je przed kolejnym.
        if self._plot_resize_job is not None:

            # Anuluje zaplanowaną funkcję tkinter (self).
            self.after_cancel(self._plot_resize_job)

        # Gdy płótno wykresu już istnieje, korzystamy z niego zamiast tworzyć nowe.
        if self.canvas is not None:

            # Ustawia identyfikator oczekującego rysowania Matplotlib w idle.
            idle = getattr(self.canvas, '_idle_draw_id', None)

            # Wykonuje poniższy blok tylko wtedy, gdy idle is not None.
            if idle is not None:

                # Anuluje zaplanowaną funkcję tkinter (self.canvas.get_tk_widget()).
                self.canvas.get_tk_widget().after_cancel(idle)

                # Ustawia self.canvas._idle_draw_id na None (brak obiektu lub wartości na tym etapie).
                self.canvas._idle_draw_id = None

        # Niszczy okno lub widget (self).
        self.destroy()



    # Funkcja wywoływana po kliknięciu przycisku; przekazuje identyfikator operacji.
    def _click_duplicates(self):

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        self.apply_operation('duplicates')



    # Funkcja wywoływana po kliknięciu przycisku; przekazuje identyfikator operacji.
    def _click_drop_missing(self):

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        self.apply_operation('drop_missing')



    # Funkcja wywoływana po kliknięciu przycisku; przekazuje identyfikator operacji.
    def _click_fill_missing(self):

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        self.apply_operation('fill_missing')



    # Funkcja wywoływana po kliknięciu przycisku; przekazuje identyfikator operacji.
    def _click_range(self):

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        self.apply_operation('range')



    # Funkcja wywoływana po kliknięciu przycisku; przekazuje identyfikator operacji.
    def _click_iqr(self):

        # Wybiera operację czyszczenia i wywołuje właściwą metodę modelu.
        self.apply_operation('iqr')



    # Funkcja przycisku eksportu; przekazuje wybrany format do save_chart.
    def _save_png(self):

        # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
        self.save_chart('png')



    # Funkcja przycisku eksportu; przekazuje wybrany format do save_chart.
    def _save_pdf(self):

        # Tworzy osobny wykres z bieżących parametrów i zapisuje go do wybranego pliku.
        self.save_chart('pdf')

