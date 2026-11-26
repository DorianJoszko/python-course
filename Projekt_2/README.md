# Studio jakości i wizualizacji danych

**Przedmiot:** Programowanie V  
**Zakres:** laboratoria 6–9  
**Autor:** Dorian Joszko  
**Grupa laboratoryjna:** L2

## Opis i cel projektu

Studio jakości i wizualizacji danych to aplikacja z interfejsem graficznym Tkinter/ttk i zachowanym trybem konsolowym, napisana w Pythonie, służąca do wczytywania danych z plików CSV, oceny ich jakości, stosowania wybranych operacji czyszczenia oraz tworzenia wykresów. Projekt obejmuje analizę i czyszczenie danych (laboratorium 6), wizualizacje i korelację (laboratorium 7), interfejs graficzny (laboratorium 8), osadzanie wykresów oraz eksport i testy (laboratorium 9).

Analiza wykonywana jest na dwóch niezależnych wersjach zbioru: oryginalnej (`raw`) i roboczej (`current`). Pozwala to porównywać stan danych przed czyszczeniem i po nim bez nadpisywania oryginału.

Graficzny punkt wejścia stanowi `app.py`, natomiast `main.py` zachowuje niezależny, wcześniejszy scenariusz uruchamiany w terminalu.

## Wymagania techniczne

- Python 3.10 lub nowszy;
- biblioteki: `pandas`, `numpy`, `matplotlib`, `seaborn`, `pytest`;
- system Windows, Linux lub macOS z obsługiwanym środowiskiem Pythona;
- plik wejściowy CSV z nagłówkami kolumn.

Wersje bibliotek określono w pliku `requirements.txt`. Wykorzystanie projektu nie wymaga dostępu do internetu po zainstalowaniu zależności.

## Instalacja

W terminalu otwartym w głównym katalogu projektu:

```powershell
python -m pip install -r requirements.txt
```

Opcjonalnie można utworzyć osobne środowisko wirtualne:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Uruchamianie

Interfejs graficzny (laboratoria 6–9):

```powershell
python app.py
```

Tryb konsolowy (laboratoria 6–7):

Podstawowe uruchomienie z dołączonym zbiorem California Housing:

```powershell
python main.py
```

Wskazanie własnej ścieżki wejściowej i katalogu wynikowego:

```powershell
python main.py --input data/california_housing_z_problemami.csv --output wyniki
```

Dostępne argumenty:

| Argument | Znaczenie | Wartość domyślna |
| --- | --- | --- |
| `--input` | Ścieżka do pliku CSV | `data/california_housing_z_problemami.csv` |
| `--output` | Katalog zapisu raportów i wykresów | `wyniki` |

Program wypisuje w terminalu profil danych przed przetwarzaniem i po nim, raport wykonanych operacji oraz komunikaty o zapisanych wykresach.

## Funkcjonalności — laboratorium 6

### Import i profilowanie

- wczytywanie danych CSV z obsługą separatorów `,` i `;`;
- podstawowa obsługa błędów odczytu;
- liczba wierszy i kolumn, typy danych, liczba wartości unikalnych;
- liczba i procent brakujących wartości;
- statystyki opisowe oraz identyfikacja pełnych duplikatów;
- porównanie danych przed czyszczeniem i po nim.

### Czyszczenie danych

W GUI przyciski **Usuń pełne duplikaty** oraz **Usuń wiersze z brakami w dowolnej kolumnie** działają na całym zbiorze roboczym, niezależnie od wybranej kolumny. Rekord jest usuwany, jeśli ma co najmniej jeden brak danych. Uzupełnianie braków, kontrola zakresu oraz IQR nadal dotyczą wyłącznie wskazanej kolumny. Dla `test_03_braki_duplikaty.csv` po usunięciu jednego duplikatu pozostają 4 rekordy, a po usunięciu dwóch rekordów z brakami pozostają 2. Dane surowe nie są modyfikowane.

Przykładowy przebieg dla dołączonego zbioru California Housing:

1. Usunięcie pełnych, powtarzających się rekordów.
2. Kontrola `HouseAge` w zakresie od 0 do 52; wartości spoza tego przedziału są zamieniane na braki.
3. Kontrola `MedInc` w zakresie od 0 do 20; potencjalne naruszenia są oznaczane dodatkową kolumną.
4. Uzupełnienie brakujących wartości `MedInc` i `HouseAge` medianą.
5. Uzupełnienie brakujących wartości `Region` dominantą (modą).
6. Wykrycie wartości odstających w `AveRooms` metodą IQR i oznaczenie ich w dodatkowej kolumnie logicznej.
7. Zapis przetworzonego zbioru oraz raportów profilowania i zmian.

Klasa `DataSession` zawiera również operacje: `drop_missing()`, `fill_missing()`, `apply_range()`, `handle_outliers()` i `reset()`. Dostępne strategie obejmują m.in. usuwanie braków, uzupełnianie średnią, medianą lub dominantą oraz oznaczanie, ograniczanie lub usuwanie wybranych obserwacji.

Zmiany danych roboczych rejestrowane są w dzienniku operacji (`audit_log`) zawierającym czas, nazwę operacji, liczbę rekordów przed zmianą i po niej, liczbę rekordów objętych operacją oraz parametry.

### Walidacja plików CSV

Przed wczytaniem danych przez Pandas aplikacja sprawdza strukturę rekordów przy użyciu `csv.reader` w trybie ścisłym. Wykrywa zarówno zbyt małą, jak i zbyt dużą liczbę pól względem nagłówka, niezamknięte cudzysłowy, nieprawidłowe kodowanie UTF-8 oraz pliki puste lub zawierające wyłącznie nagłówek. Komunikaty wskazują sposób poprawy pliku, a w przypadku niezgodnej liczby pól podają numer linii i oczekiwaną liczbę pól. Puste pole z zachowanym separatorem jest prawidłowym brakiem danych, np. `1,,A`; rekord o niepełnej strukturze nie jest automatycznie uzupełniany. Cytowane separatory i wielowierszowe pola tekstowe są obsługiwane. Nieudany import w GUI nie zastępuje wcześniej wczytanej sesji.

### Wartości odstające — reguła, decyzja i uzasadnienie

Metoda IQR wyznacza kwartyle Q1 i Q3, rozstęp IQR = Q3 − Q1 oraz granice Q1 − k × IQR i Q3 + k × IQR (domyślnie k = 1,5). Przycisk **Sprawdź IQR** pokazuje granice i liczbę wykrytych obserwacji bez modyfikacji danych. Jeśli granic nie można wyznaczyć (np. zbyt mało danych lub zerowy IQR), aplikacja informuje o tym użytkownika.

| Strategia | Uzasadnienie domyślne |
| --- | --- |
| Oznacz | Zachowanie wartości i wskazanie obserwacji do dalszej weryfikacji. |
| Przytnij | Ograniczenie wpływu skrajnych wartości bez usuwania rekordów. |
| Usuń | Usunięcie obserwacji uznanych przez użytkownika za nieodpowiednie do analizy. |
| Pozostaw | Zachowanie wszystkich wartości, ponieważ odchylenie statystyczne nie dowodzi błędu. |

Użytkownik może podać własne uzasadnienie w opcjonalnym polu. Przed wykonaniem każdej strategii GUI pokazuje kolumnę, mnożnik, progi, liczbę wykrytych obserwacji i uzasadnienie oraz wymaga potwierdzenia. Anulowanie nie zmienia danych ani historii. W `audit_log` i eksportowanym `raport_zmian.csv` zapisywane są progi, mnożnik, strategia, liczba wykrytych obserwacji i uzasadnienie (własne lub domyślne). Strategia „Pozostaw” zapisuje decyzję, ale nie modyfikuje danych; liczba rekordów dotkniętych operacją wynosi zero. Tryb konsolowy zachowuje dotychczasowe wywołania i korzysta z uzasadnień domyślnych.

## Funkcjonalności — laboratorium 7

Moduł wizualizacji wykorzystuje Matplotlib i Seaborn. Dostępne są cztery typy wykresów:

| Wykres | Zastosowanie |
| --- | --- |
| Histogram (`histogram`) | Rozkład wartości w kolumnie liczbowej |
| Punktowy (`scatter`) | Zależność dwóch zmiennych liczbowych |
| Pudełkowy (`box`) | Rozkład, kwartyle i obserwacje odstające |
| Słupkowy (`bar`) | Liczebności kategorii, do 15 najczęstszych wartości |

Funkcja `make_figure()` sprawdza poprawność doboru kolumn, w tym ich istnienie i typ danych. Każdy z czterech wykresów generowany jest dla danych oryginalnych i roboczych, co daje osiem podstawowych wykresów w dwóch formatach: PNG oraz PDF.

Moduł wyznacza również macierze korelacji Pearsona dla odpowiednich kolumn liczbowych i zapisuje wizualizacje korelacji w formacie PNG. Korelacja opisuje zależność liniową i sama w sobie nie świadczy o związku przyczynowo-skutkowym.

## Interfejs graficzny i eksport — laboratoria 8–9

Interfejs w Tkinter/ttk składa się z czterech zakładek: **Dane i profil**, **Czyszczenie**, **Wykresy i korelacja**, **Raport i eksport**. Dostępne są import plików CSV, podgląd zawartości i statystyk, czyszczenie, historia zmian, dynamiczny wybór kolumn, wykresy i eksport.

### Generowanie i zapisywanie wykresów

Funkcjonalność trzech przycisków jest rozdzielona:

- **Generuj wykres** — generuje wyłącznie podgląd. Nie zapisuje plików.
- **Zapisz PNG** — tworzy NOWY wykres z parametrów aktualnie wybranych w formularzu i zapisuje go w formacie PNG, niezależnie od podglądu.
- **Zapisz PDF** — analogicznie zapisuje nowo wygenerowany wykres w PDF.

Przyciski eksportu działają także wtedy, gdy wcześniej nie użyto przycisku podglądu. Eksport nie podmienia aktualnie wyświetlanego podglądu. Podgląd wykorzystuje jedną instancję `Figure`, `FigureCanvasTkAgg` i `NavigationToolbar2Tk`; stare osie, włącznie z paskiem kolorów macierzy korelacji, są czyszczone przed kolejnym renderowaniem.

Pole **Niestandardowa nazwa pliku (opcjonalnie)** jest **domyślnie puste** i pozostaje puste podczas zmieniania typu wykresu, źródła lub kolumn. Gdy jest puste, nazwa generowana jest automatycznie:

| Typ | Nazwa automatyczna |
| --- | --- |
| Histogram | `histogram-current-MedInc.png` |
| Scatter | `scatter-current-MedInc-MedHouseVal.png` |
| Boxplot | `box-current-AveRooms.png` |
| Barplot | `bar-current-Region.png` |
| Macierz korelacji | `korelacja-current.png` |

Wpis w polu niestandardowym zastępuje nazwę automatyczną. Usunięcie wpisu natychmiast przywraca automatyczny schemat. Tytuł widoczny na wykresie jest niezależny od nazwy pliku.

### Systemowe okno „Zapisz jako”

Eksport wykorzystuje standardowe okno zapisu Tk/Windows z edytowalnym polem nazwy pliku oraz wyborem typu. Domyślną lokalizacją jest folder **Pobrane (Downloads)** pobierany, na Windows, ze znanej lokalizacji systemowej; później używany jest ostatnio wybrany folder. Można wybrać dowolną inną lokalizację i zmienić sugerowaną nazwę w samym oknie.

Aby użytkownik mógł zobaczyć także pliki innych rozszerzeń, domyślny filtr pokazuje wszystkie pliki. Sposób wyświetlania oraz sortowanie plików według daty utworzenia są ustawieniami **systemowego Eksploratora Windows**, nie są wymuszane przez `tkinter.filedialog`. W razie potrzeby w oknie zapisu należy ustawić widok **Szczegóły**, następnie sortowanie **Data utworzenia → malejąco**.

Przed otwarciem okna aplikacja oblicza kolejną wolną nazwę. Dla powtórnych eksportów sugeruje `nazwa(1).png`, `nazwa(2).png` itd. Zapis odbywa się wyłącznie do nowo tworzonego pliku, dzięki czemu istniejące pliki nie zostają nadpisane — także wtedy, kiedy ręcznie wybrano już zajętą nazwę. Faktycznie użyta ścieżka jest wyświetlana w pasku statusu.

## Struktura projektu

```text
Projekt_2/
├── app.py                        # Interfejs GUI Lab 8–9
├── main.py                       # Oryginalny tryb konsolowy Lab 6–7
├── requirements.txt              # Zależności środowiska
├── README.md                     # Dokumentacja projektu
├── RAPORT_TESTOW.md              # Opis i wyniki testów
├── WNIOSKI_LAB7.md               # Analiza wyników wizualizacji
├── studio/
│   ├── __init__.py
│   ├── session.py                 # Profilowanie, czyszczenie, eksport i audit_log
│   ├── plots.py                   # Historyczne wykresy Lab 7
│   ├── plot_renderer.py           # Rysowanie w tej samej figurze
│   ├── gui_logic.py               # Dobór kolumn i walidacja parametrów
│   ├── file_names.py              # Automatyczne nazwy i zapis bez nadpisywania
│   └── gui.py                     # Okno i obsługa interakcji Tkinter
├── tests/
│   ├── test_project.py            # Testy Lab 6–7 i rozszerzone testy jakości
│   └── test_gui_export.py         # Testy eksportu i interfejsu Lab 8–9
├── data/                          # Zbiór referencyjny i 6 małych plików testowych
└── wyniki/                        # Rezultaty generowane podczas uruchomienia
```

## Pliki wynikowe

Po uruchomieniu analizy w katalogu `wyniki/` zapisywane są:

- `cleaned.csv` — oczyszczone dane;
- `profil_przed.csv`, `profil_po.csv` — zestawienia jakości danych;
- `profil_przed_statystyki.csv`, `profil_po_statystyki.csv` — statystyki opisowe;
- `raport_zmian.csv` — historia operacji;
- `podsumowanie.txt` — podsumowanie analizy;
- `histogram_raw.*`, `histogram_current.*` — histogramy PNG/PDF;
- `scatter_raw.*`, `scatter_current.*` — wykresy punktowe PNG/PDF;
- `box_raw.*`, `box_current.*` — wykresy pudełkowe PNG/PDF;
- `bar_raw.*`, `bar_current.*` — wykresy słupkowe PNG/PDF;
- `korelacja_raw.csv`, `korelacja_current.csv` — macierze korelacji;
- `korelacja_raw.png`, `korelacja_current.png` — mapy korelacji.

## Testowanie

Automatyczne testy jednostkowe:

```powershell
python -m unittest discover -s tests -v
```

Alternatywnie:

```powershell
python -m pytest -q
```

Zestaw obejmuje **27 testów automatycznych**: dziewięć pierwotnych testów laboratoriów 6–7, siedem testów GUI i eksportu oraz jedenaście dodatkowych testów walidacji CSV, strategii IQR, raportowania i integracji GUI. Testy GUI wymagają środowiska graficznego; bez niego mogą zostać pominięte. Dodatkowe dane kontrolne znajdują się w folderze `data/` (`test_01`–`test_06`), a opis testów i oczekiwanych zachowań w pliku `RAPORT_TESTOW.md`.

## Znane ograniczenia

- Automatyczna sekwencja w `main.py` została przygotowana dla schematu California Housing. W przypadku innego zestawu kolumn reguły czyszczenia i konfiguracja wykresów mogą wymagać dostosowania.
- Odczyt CSV korzysta z kodowania UTF-8 i obsługuje separatory przecinek oraz średnik.
- Reguła zakresu `HouseAge` od 0 do 52 dotyczy danych referencyjnych, a nie wszystkich możliwych zbiorów.
- Metoda IQR wskazuje obserwacje statystycznie odstające, które nie muszą być błędne. W domyślnej analizie są oznaczane, nie usuwane.
- Wykres słupkowy ogranicza liczbę kategorii do 15 najczęstszych.
- GUI wymaga działającego Tkinter. Na środowiskach bez pulpitu testy GUI są pomijane.
- Natywne okno zapisu zapewnia widok wszystkich plików, jednak sortowanie według daty utworzenia jest konfigurowane przez system Windows.
- `main.py` zachowuje starsze, predefiniowane nazwy plików z demonstracji konsolowej; numerowanie i dialog „Zapisz jako” dotyczą przycisków w `app.py`.

## Autorzy i wykorzystane narzędzia

**Autor projektu:** Dorian Joszko  
**Grupa laboratoryjna:** L2  
**Technologie i biblioteki:** Python, Tkinter/ttk, Pandas, NumPy, Matplotlib, Seaborn, Pytest.

Projekt został opracowany indywidualnie w ramach przedmiotu **Programowanie V**, z wykorzystaniem nowoczesnych metod programowania wspomaganych sztuczną inteligencją.

**Wkład własny** obejmował analizę wymagań projektowych, opracowanie założeń funkcjonalnych, rozwój i integrację poszczególnych elementów aplikacji, konfigurację środowiska programistycznego, uruchamianie i testowanie programu, weryfikację poprawności działania funkcji, analizę i interpretację wyników, formułowanie wniosków na podstawie przeprowadzonych analiz oraz redakcję dokumentacji projektowej.

W pracach wykorzystano **ChatGPT (OpenAI)** jako narzędzie wspomagające projektowanie struktury aplikacji, tworzenie i rozwijanie kodu, przygotowanie interfejsu graficznego, opracowanie testów, analizę błędów oraz przygotowanie dokumentacji. Narzędzie nie stanowi odrębnego autora projektu; zakres jego wykorzystania został wskazany zgodnie z zasadami przedmiotu.

Za ostateczny kształt rozwiązania, jego działanie, weryfikację wyników oraz sformułowane wnioski odpowiada autor projektu.

## Wykorzystane źródła i biblioteki

- Instrukcja projektowa „Programowanie V — Projekt 2: Studio jakości i wizualizacji danych”, materiały do laboratoriów 6–9.
- Dokument „Programowanie V — warunki prowadzenia przedmiotu i zasady zaliczenia”, 7 października 2026 r.
- [Pandas — dokumentacja](https://pandas.pydata.org/docs/)
- [NumPy — dokumentacja](https://numpy.org/doc/)
- [Matplotlib — dokumentacja](https://matplotlib.org/stable/)
- [Seaborn — dokumentacja](https://seaborn.pydata.org/)
- [Pytest — dokumentacja](https://docs.pytest.org/)
- [California Housing — scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.fetch_california_housing.html)

Zbiór California Housing oraz sześć mniejszych zestawów testowych pochodzą z pakietu materiałów do Projektu 2. Dane referencyjne zawierają celowo wprowadzone błędy na potrzeby ćwiczeń.
