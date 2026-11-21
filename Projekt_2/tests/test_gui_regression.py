"""Regresja: wiele wykresów pod rząd, eksport każdego, brak TclError."""
from pathlib import Path
import tempfile
import tkinter as tk
from tkinter import ttk
import unittest
from unittest.mock import patch
import pandas as pd
from studio.gui import StudioApp
from studio.gui_logic import chart_columns, validate_range

ROOT = Path(__file__).resolve().parents[1]

class RepeatedPlots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            window = tk.Tk()
            window.withdraw()
            window.destroy()
        except tk.TclError:
            raise unittest.SkipTest('Testy GUI wymagają ekranu lub Xvfb.')

    def setUp(self):
        self.app = StudioApp()
        self.app.withdraw()
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'test_01_przecinek.csv'))
        self.app.tabs.select(self.app.chart_tab)
        self.app.update()

    def tearDown(self):
        self.app.destroy()

    def test_repeated_charts_retain_canvas_and_toolbar(self):
        with tempfile.TemporaryDirectory() as dirname:
            canvas_id, toolbar_id = None, None
            for i, kind in enumerate(['Histogram', 'Punktowy (scatter)', 'Pudełkowy (box)', 'Słupkowy (bar)',
                                       'Histogram', 'Macierz korelacji', 'Histogram']):
                self.app.chart_name.set(kind)
                self.app.refresh_chart_options()
                self.app.generate_chart()
                self.app.update()
                self.assertTrue(self.app._has_chart)
                self.assertTrue(self.app.canvas.get_tk_widget().winfo_exists())
                self.assertTrue(self.app.toolbar.winfo_exists())
                if canvas_id is None:
                    canvas_id = self.app.canvas.get_tk_widget()
                    toolbar_id = self.app.toolbar
                self.assertIs(self.app.canvas.get_tk_widget(), canvas_id)
                self.assertIs(self.app.toolbar, toolbar_id)
                png = Path(dirname) / f'{i}.png'
                pdf = Path(dirname) / f'{i}.pdf'
                with patch('studio.gui.filedialog.asksaveasfilename', side_effect=[str(png), str(pdf)]):
                    self.app.save_chart('png')
                    self.app.save_chart('pdf')
                self.assertGreater(png.stat().st_size, 1000)
                self.assertGreater(pdf.stat().st_size, 1000)
                self.assertGreater(len(self.app.figure.axes), 0)

    def test_repeated_same_chart_and_data_reset(self):
        self.app.chart_name.set('Histogram')
        self.app.refresh_chart_options()
        for _ in range(4):
            self.app.generate_chart()
            self.app.update()
            self.assertTrue(self.app._has_chart)
        self.app.apply_operation('duplicates')
        self.assertFalse(self.app._has_chart)
        self.app.generate_chart()
        self.app.update()
        self.assertTrue(self.app._has_chart)
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'test_02_srednik.csv'))
        self.app.generate_chart()
        self.app.update()
        self.assertTrue(self.app._has_chart)

    def test_bad_csv_preserves_current_data(self):
        current = self.app.session
        with patch('studio.gui.messagebox.showerror'):
            result = self.app.load_path(ROOT / 'data' / 'test_05_bledne_wiersze.csv')
        self.assertFalse(result)
        self.assertIs(self.app.session, current)

    def test_export_after_switch_contains_real_plot(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.app.generate_chart()
            self.app.chart_name.set('Pudełkowy (box)')
            self.app.refresh_chart_options()
            self.app.generate_chart()
            self.app.update()
            path = Path(tmp) / 'second.png'
            self.app.figure.savefig(path)
            self.assertGreater(path.stat().st_size, 1500)

class LogicTests(unittest.TestCase):
    def test_dynamic_column_selection(self):
        from studio.session import DataSession
        session = DataSession(pd.DataFrame({'value': [1,2,3,4], 'constant': [1]*4, 'name':['a','a','b','c']}))
        for kind in ('histogram','scatter','box'):
            xs, _ = chart_columns(session, kind)
            self.assertEqual(xs,['value'])
        self.assertIn('name', chart_columns(session,'bar')[0])
        with self.assertRaises(ValueError):
            validate_range('5','4')

if __name__ == '__main__':
    unittest.main()

class MoreGuiLogicTests(unittest.TestCase):
    def setUp(self):
        from studio.session import DataSession
        self.session = DataSession(pd.DataFrame({
            'value': [1, 2, 3, 4, 5], 'other': [5, 2, 1, 4, 3],
            'group': ['a', 'a', 'b', 'c', None], 'constant': [8]*5}))

    def test_preview_is_copy(self):
        from studio.gui_logic import preview_frame
        frame = preview_frame(self.session, limit=2)
        frame.loc[0, 'value'] = 1000
        self.assertEqual(self.session.current.loc[0, 'value'], 1)

    def test_numeric_decimal_comma(self):
        from studio.gui_logic import parse_finite_number
        self.assertEqual(parse_finite_number('1,5', 'IQR'), 1.5)
        for bad in ('', 'inf', 'nan', 'nie liczba'):
            with self.assertRaises(ValueError):
                parse_finite_number(bad, 'IQR')

    def test_column_source_isolation(self):
        self.session.apply_range('value', 0, 1, 'clip')
        self.assertNotIn('value', chart_columns(self.session, 'histogram')[0])
        self.assertIn('value', chart_columns(self.session, 'histogram', 'raw')[0])

    def test_correlation_needs_numeric_pair(self):
        from studio.plots import correlation_table
        result = correlation_table(self.session)
        self.assertIn('value', result.index)
        self.assertNotIn('constant', result.index)

    def test_gui_chart_dict(self):
        from studio.gui_logic import CHART_TYPES
        self.assertEqual(len(CHART_TYPES), 5)
        self.assertEqual(CHART_TYPES['Macierz korelacji'], 'correlation')
