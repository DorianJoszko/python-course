# Testy GUI i demonstracja kompletnego scenariusza

## Scenariusz działania aplikacji

1. `python app.py` — wczytanie danych z przycisku „Załaduj przykładowe dane”.
2. „Dane i profil” — wyświetlenie 20 670 wierszy w stanie surowym, podglądu i profilu.
3. „Czyszczenie” — usunięcie 30 duplikatów; wybór `MedInc` i uzupełnienie 80 braków medianą.
4. Wybór `HouseAge`, reguła 0–52 i strategia „Zamień na brak” — wykrycie i zamiana 40 wartości; następnie uzupełnienie braków medianą.
5. Wybór `Region` i dominanta — uzupełnienie 40 braków.
6. Wybór `AveRooms`, `IQR=1.5`, „Sprawdź IQR”, a następnie „Oznacz” — widoczna liczba obserwacji odstających i kolumna z flagami.
7. „Wykresy i korelacja” — histogram `MedInc`, scatter `MedInc`/`MedHouseVal`, box `AveRooms`, bar `Region`, macierz korelacji; porównanie `raw` i `current`.
8. Eksport PNG oraz PDF; „Raport i eksport” — zapis `cleaned.csv` i raportu.
9. Przycisk „Przywróć dane surowe” — przywrócenie niezmienionego zbioru bez restartu programu.

**Ważne:** wykonywanie pojedynczych kroków GUI nie uruchamia automatycznej sekwencji konsolowej z `main.py`. Obie ścieżki korzystają z tego samego modelu sesji; UI umożliwia decyzje użytkownika.

## Zasady interpretacji

- Outlier IQR nie musi być błędem. Oznaczenie go flagą ogranicza ryzyko bezpodstawnej utraty danych.
- Imputacja braków medianą lub dominantą nie odtwarza wartości rzeczywistej; wpływa na rozkład.
- Korelacja Pearsona nie stanowi dowodu zależności przyczynowej.

## Wyniki automatyczne

Uruchomiono 19 testów Python `unittest`: **OK** w środowisku z Xvfb. Integracja GUI została uruchomiona bez interakcji użytkownika, z symulacją dialogu wyboru ścieżek i kontrolą stanu widżetów oraz plików wynikowych.
