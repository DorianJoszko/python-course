"""Uruchom: python main.py --input data/california_housing_z_problemami.csv"""

# Importuje obsługę argumentów uruchomienia z terminala.
import argparse

# Importuje Path do wygodnej pracy ze ścieżkami.
from pathlib import Path

# Importuje Pandas (pd) do tabel DataFrame, statystyk i CSV.
import pandas as pd

# Importuje DataSession z studio.session — korzystamy z nich w tym module.
from studio.session import DataSession

# Importuje make_figure, correlation_table, correlation_figure z studio.plots — korzystamy z nich w tym module.
from studio.plots import make_figure, correlation_table, correlation_figure



# Uruchamia kompletny scenariusz konsolowy laboratoriów 6–7.
def run(input_path, out_dir):

    # Tworzy katalog, jeśli go nie ma (out_dir).
    out_dir.mkdir(parents=True, exist_ok=True)

    # Pobiera lub oblicza sesję danych i zapisuje w session.
    session = DataSession.from_csv(input_path)

    # Wyświetla informację w terminalu.
    print(f'Wczytano {len(session.raw)} rekordów i {len(session.raw.columns)} kolumn.')

    # Wyświetla informację w terminalu.
    print('Profil PRZED:')

    # Wyświetla informację w terminalu.
    print(session.profile('raw')['kolumny'].to_string())

    # Usuwa pełne duplikaty w całym zbiorze (session).
    session.drop_exact_duplicates()

    # Wykonuje poniższy blok tylko wtedy, gdy 'HouseAge' in session.current.
    if 'HouseAge' in session.current:

        # Stosuje zakres i wybraną strategię do kolumny (session).
        session.apply_range('HouseAge', 0, 52, 'nan')

    # Wykonuje poniższy blok tylko wtedy, gdy 'MedInc' in session.current.
    if 'MedInc' in session.current:

        # Stosuje zakres i wybraną strategię do kolumny (session).
        session.apply_range('MedInc', 0, 20, 'mark')

    # Pętla for: dla każdego elementu z ['MedInc', 'HouseAge'] podstawia col i wykonuje blok.
    for col in ['MedInc', 'HouseAge']:

        # Wykonuje poniższy blok tylko wtedy, gdy col in session.current and session.current[col].isna().any().
        if col in session.current and session.current[col].isna().any():

            # Uzupełnia braki we wskazanej kolumnie (session).
            session.fill_missing(col, 'median')

    # Wykonuje poniższy blok tylko wtedy, gdy 'Region' in session.current and
    # session.current['Region'].isna().any().
    if 'Region' in session.current and session.current['Region'].isna().any():

        # Uzupełnia braki we wskazanej kolumnie (session).
        session.fill_missing('Region', 'mode')

    # Wykonuje poniższy blok tylko wtedy, gdy 'AveRooms' in session.current.
    if 'AveRooms' in session.current:

        # Stosuje wybraną strategię iqr w modelu sesji (session).
        session.handle_outliers('AveRooms', 1.5, 'mark')

    # Zapisuje oczyszczone dane do csv (session).
    session.export_csv(out_dir / 'cleaned.csv')

    # Zapisuje raporty i historię operacji (session).
    session.export_report(out_dir)

    # Wyświetla informację w terminalu.
    print('\nProfil PO:')

    # Wyświetla informację w terminalu.
    print(session.profile()['kolumny'].to_string())

    # Wyświetla informację w terminalu.
    print('\nRaport operacji:')

    # Wyświetla informację w terminalu.
    print(pd.DataFrame(session.audit_log).to_string(index=False))

    # Ustawia listę rodzajów wykresów i ich kolumn w plans.
    plans = [

        ('histogram', 'MedInc', None),

        ('scatter', 'MedInc', 'MedHouseVal'),

        ('box', 'AveRooms', None),

        ('bar', 'Region', None)

    ]

    # Pętla for: dla każdego elementu z plans podstawia (kind, x, y) i wykonuje blok.
    for kind, x, y in plans:

        # Wykonuje poniższy blok tylko wtedy, gdy x not in session.raw or (y and y not in session.raw).
        if x not in session.raw or (y and y not in session.raw):

            # Pomija pozostałą część bieżącego obiegu pętli.
            continue

        # Pętla for: dla każdego elementu z ('raw', 'current') podstawia source i wykonuje blok.
        for source in ('raw', 'current'):

            # Ustawia obiekt Figure przechowujący wykres w fig.
            fig = make_figure(session, kind, x, y, source=source)

            # Ustawia nazwę pliku lub tekstową nazwę wykresu w name.
            name = f'{kind}_{source}'

            # Zapisuje figurę do wybranego formatu (fig).
            fig.savefig(out_dir / f'{name}.png', dpi=160, bbox_inches='tight')

            # Zapisuje figurę do wybranego formatu (fig).
            fig.savefig(out_dir / f'{name}.pdf', bbox_inches='tight')

            # Wyświetla informację w terminalu.
            print(f'Zapisano: {name}.png + .pdf')

    # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
    try:

        # Pętla for: dla każdego elementu z ('raw', 'current') podstawia source i wykonuje blok.
        for source in ('raw', 'current'):

            # Zapisuje tabelę do csv (correlation_table(session, source)).
            correlation_table(session, source).to_csv(out_dir / f'korelacja_{source}.csv', encoding='utf-8-sig')

            # Zapisuje figurę do wybranego formatu (correlation_figure(session, source)).
            correlation_figure(session, source).savefig(

                out_dir / f'korelacja_{source}.png',

                dpi=150,

                bbox_inches='tight'

            )

    # Obsługuje ValueError zamiast przerywać działanie bez komunikatu.
    except ValueError as exc:

        # Wyświetla informację w terminalu.
        print('Pominięto korelację:', exc)

    # Zwraca wynik do miejsca, z którego wywołano funkcję: session.
    return session

# Ten blok uruchamia się tylko przy bezpośrednim uruchomieniu pliku, nie podczas importu.
if __name__ == '__main__':

    # Ustawia parser argumentów wiersza poleceń w parser.
    parser = argparse.ArgumentParser(description='Laboratoria 6–7: profil, czyszczenie i wykresy danych CSV')

    # Definiuje argument uruchomienia programu (parser).
    parser.add_argument('--input', type=Path, default=Path('data/california_housing_z_problemami.csv'))

    # Definiuje argument uruchomienia programu (parser).
    parser.add_argument('--output', type=Path, default=Path('wyniki'))

    # Ustawia argumenty przekazane z terminala w args.
    args = parser.parse_args()

    # Próbuje wykonać blok; wyjątki są obsługiwane w odpowiednich except.
    try:

        # Uruchamia analizę z podaną ścieżką wejścia i wyjścia.
        run(args.input, args.output)

    # Obsługuje (OSError, ValueError) zamiast przerywać działanie bez komunikatu.
    except (OSError, ValueError) as exc:

        # Kończy program z komunikatem i kodem błędu.
        parser.exit(1, f'Błąd: {exc}\n')

