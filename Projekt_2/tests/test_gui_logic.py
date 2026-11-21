"""Testy nowych elementów Lab. 8–9, bez konieczności uruchamiania okna."""
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from studio.session import DataSession
from studio.gui_logic import CHART_TYPES, chart_columns, column_choices, preview_frame, validate_range, parse_finite_number
from studio.plots import make_figure


class TestGuiLogic(unittest.TestCase):
    def setUp(self):
        self.s = DataSession(pd.DataFrame({
            'liczba': [1.0, 2.0, 3.0, 4.0, 5.0],
            'druga': [5, 1, 3, 2, 4],
            'stala': [2, 2, 2, 2, 2],
            'tekst': ['A', 'B', 'A', 'B', None],
        }))

    def test_correct_columns_for_each_chart(self):
        for kind in ('histogram', 'box', 'scatter'):
            xs, _ = chart_columns(self.s, kind)
            self.assertEqual(xs, ['liczba', 'druga'])
        xs, ys = chart_columns(self.s, 'scatter')
        self.assertEqual(xs, ys)
        xs, ys = chart_columns(self.s, 'bar')
        self.assertIn('tekst', xs)
        self.assertEqual(ys, [])
        self.assertEqual(chart_columns(self.s, 'correlation'), ([], []))

    def test_dynamic_refresh_after_operation(self):
        self.s.apply_range('liczba', 0, 1, 'clip')
        self.assertNotIn('liczba', column_choices(self.s).numeric_columns)
        self.assertIn('liczba', column_choices(self.s, 'raw').numeric_columns)
        self.s.reset()
        self.assertIn('liczba', column_choices(self.s).numeric_columns)

    def test_range_validation(self):
        self.assertEqual(validate_range('1,5', '10.0'), (1.5, 10.0))
        for a, b in [('5', '1'), ('nan', '1'), ('bad', '2'), ('0', 'inf')]:
            with self.assertRaises(ValueError):
                validate_range(a, b)
        with self.assertRaises(ValueError):
            parse_finite_number('foo', 'IQR')

    def test_no_mutation_on_preview(self):
        frame = preview_frame(self.s, limit=2)
        self.assertEqual(frame.shape, (2, 4))
        frame.iloc[0, 0] = 999
        self.assertEqual(self.s.current.iloc[0, 0], 1)

    def test_all_chart_types_and_export_with_test_data(self):
        for kind, x, y in [('histogram', 'liczba', None), ('scatter', 'liczba', 'druga'),
                           ('box', 'druga', None), ('bar', 'tekst', None)]:
            fig = make_figure(self.s, kind, x, y)
            with tempfile.TemporaryDirectory() as folder:
                p1 = Path(folder) / 'test.png'
                p2 = Path(folder) / 'test.pdf'
                fig.savefig(p1)
                fig.savefig(p2)
                self.assertGreater(p1.stat().st_size, 500)
                self.assertGreater(p2.stat().st_size, 500)

    def test_chart_dictionary(self):
        self.assertEqual(len(CHART_TYPES), 5)
        self.assertEqual(CHART_TYPES['Macierz korelacji'], 'correlation')


if __name__ == '__main__':
    unittest.main()
