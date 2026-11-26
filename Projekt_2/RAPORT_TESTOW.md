# Raport testów — laboratoria 6–7

## Uruchomienie

`python -m unittest discover -s tests -v`

**Wynik lokalny:** 9 testów, wszystkie zakończone poprawnie (`OK`).

| Test | Oczekiwany rezultat | Status |
|---|---|---|
| `test_01_przecinek.csv` i `test_02_srednik.csv` | 3 wiersze × 3 kolumny, identyczne dane | OK |
| `test_03_braki_duplikaty.csv` | 1 pełny duplikat; po usunięciu 4 wiersze | OK |
| Braki liczbowe i tekstowe | Uzupełnienie 1 wartości liczbowej medianą i 1 tekstowej modą | OK |
| Reset | Powrót do niezmienionej kopii 5 wierszy | OK |
| Usuwanie braków w kolumnie `value` | Usunięte 2 wiersze | OK |
| `test_04_zakres_outlier.csv` | Wykrycie 1 wieku poza zakresem 0–52 i 1 outliera `AveRooms` | OK |
| `test_05_bledne_wiersze.csv` | Kontrolowany `ValueError`, bez cichego pominięcia rekordu | OK |
| `test_06_stala_tekst.csv` / ramka testowa | Stała kolumna i nienumeryczna kolumna odrzucone przy wykresach liczbowych | OK (ramka testowa) |
| Cztery wykresy | Każdy prawidłowo zapisuje PNG | OK |
| Korelacja | Macierz jest symetryczna, diagonalne wartości 1; kolumna stała wykluczona | OK |
| Eksport/ponowny import CSV | Ponownie wczytana ramka danych jest identyczna | OK |

## Wynik na dostarczonym California Housing

- Wiersze surowe: **20670**; po usunięciu duplikatów: **20640**.
- Pełne duplikaty: **30**.
- Braki `MedInc`: **80**, uzupełnione medianą.
- Braki `Region`: **40**, uzupełnione modą.
- Wartości `HouseAge` spoza demonstracyjnego zakresu 0–52: **40**, zastąpione brakami, potem medianą.
- IQR `AveRooms`: **553** oznaczonych obserwacji, **bez ich usuwania**.
- `MedInc` poza zakresem 0–20: **0**, reguła została jednak wykonana i zapisana w audycie.
- 8 wykresów porównawczych zapisano do PNG oraz PDF; 2 heatmapy korelacji do PNG.

**Uwaga:** „rekordy dotknięte” to liczba trafień danej operacji, a nie liczba unikalnych rekordów dotkniętych przez wszystkie operacje łącznie. Nie należy sumować tych wartości jako liczby różnych wierszy.

## Obserwacja metodologiczna

Część wykrytych przez IQR wartości odstających może pochodzić z rzeczywistych obserwacji i nie powinna być automatycznie usuwana. Dlatego projekt oznacza je kolumną `AveRooms_outlier_IQR`. Sprawdzane są osobno reguły biznesowe (zakres wieku) i statystyczne (IQR).

## Zakres testów

Testy wykonują się bez otwierania GUI, ponieważ interfejs jest przewidziany dopiero w laboratoriach 8–9. Pliki wynikowe zostały wygenerowane w środowisku Python i są dołączone do paczki.


## Laboratoria 8–9: nazwy, dialog zapisu i rozdzielenie podglądu od eksportu

Zestaw `tests/test_gui_export.py` zawiera 7 nowych testów. Sprawdzono:

- puste domyślnie pole nazwy własnej, automatyczne nazwy zależne od typu, źródła, X/Y;
- nazwa własna nie jest nadpisywana przez zmianę parametrów;
- eksport PNG/PDF bez wcześniejszego podglądu;
- podgląd pozostaje bez zmian podczas zapisywania innego wykresu;
- zachowanie klasycznego okna „Zapisz jako” z polem nazwy i formatu, sugerowanie kolejnych `(1)`, `(2)`;
- brak nadpisywania przy ręcznie wskazanej już istniejącej nazwie;
- naprzemienne generowanie korelacji i histogramów bez pozostawiania poprzednich osi.

**Wynik:** 16 testów, wszystkie OK, Python 3.13 z Tkinter/Xvfb. Nie sprawdzono zachowania natywnego dialogu bezpośrednio na Windows 11; sortowanie plików w systemowym oknie zależy od preferencji Windows.

## Rozszerzona walidacja CSV, IQR i czyszczenie całego zbioru

Zestaw rozszerzono o walidację kodowania i struktury CSV, zachowanie sesji po błędzie importu, obsługę cytowanych pól wielowierszowych, uzasadnienia i potwierdzenie strategii IQR oraz dwa testy zakresu operacji czyszczenia w GUI. Test wielowierszowych pól uwzględnia zakończenia linii CRLF i LF.

- `test_03_braki_duplikaty.csv`: przy wybranej kolumnie `id` usunięcie pełnych duplikatów pozostawia 4 rekordy; usunięcie braków w dowolnej kolumnie pozostawia 2 rekordy (id 1 i 4). Ponowne usunięcie braków nie usuwa żadnego rekordu. Dane surowe pozostają niezmienione.
- Imputacja medianą w kolumnie `value` nie zmienia kolumny `group` ani liczby rekordów.

Weryfikacja końcowa: `python -m unittest discover -s tests -v` — **27/27 OK**, 3,532 s, Python 3.13.5, Linux/Tkinter/Xvfb. Testy GUI wykonane w środowisku graficznym Xvfb; ponowne uruchomienie na Windowsie po tej aktualizacji pozostaje do potwierdzenia.
