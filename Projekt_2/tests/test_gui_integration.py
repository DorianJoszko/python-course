"""Integracja GUI: test w środowisku z wyświetlaczem (Windows / Xvfb)."""
from __future__ import annotations

import os
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from studio.gui import StudioApp

ROOT = Path(__file__).resolve().parents[1]


class TestGuiIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            probe = tk.Tk()
            probe.withdraw()
            probe.destroy()
        except tk.TclError:
            raise unittest.SkipTest('Brak serwera graficznego; test GUI wymaga ekranu lub Xvfb.')

    def setUp(self):
        self.app = StudioApp()
        self.app.withdraw()

    def tearDown(self):
        self.app.destroy()

    def test_load_bad_file_keeps_previous_session(self):
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'test_01_przecinek.csv'))
        previous = self.app.session
        with patch('studio.gui.messagebox.showerror'):
            self.assertFalse(self.app.load_path(ROOT / 'data' / 'test_05_bledne_wiersze.csv'))
        self.assertIs(previous, self.app.session)
        self.assertEqual(self.app.session.raw.shape, (3, 3))

    def test_dynamic_lists_and_audit_after_operation(self):
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'test_03_braki_duplikaty.csv'))
        self.app.apply_operation('duplicates')
        self.assertEqual(len(self.app.session.current), 4)
        self.assertEqual(len(self.app.report_tree.get_children()), 1)
        self.app.clean_column.set('value')
        self.app.clean_strategy.set('Mediana')
        self.app.apply_operation('fill_missing')
        self.assertEqual(self.app.session.current['value'].isna().sum(), 0)
        self.assertEqual(len(self.app.report_tree.get_children()), 2)

    def test_embedded_figure_and_file_export(self):
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'test_01_przecinek.csv'))
        numeric_cols = list(self.app.session.current.select_dtypes('number').columns)
        self.app.chart_name.set('Histogram')
        self.app.refresh_chart_options()
        self.app.x_column.set(numeric_cols[0])
        self.app.generate_chart()
        self.assertIsNotNone(self.app.canvas)
        with tempfile.TemporaryDirectory() as temp:
            png = Path(temp) / 'plot.png'
            pdf = Path(temp) / 'plot.pdf'
            csv = Path(temp) / 'cleaned.csv'
            with patch('studio.gui.filedialog.asksaveasfilename', side_effect=[str(png), str(pdf), str(csv)]):
                self.app.save_chart('png')
                self.app.save_chart('pdf')
                self.app.save_csv()
            self.assertTrue(png.exists())
            self.assertTrue(pdf.exists())
            self.assertTrue(csv.exists())
            self.assertGreater(pdf.stat().st_size, 400)

    def test_constant_column_is_not_selected(self):
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'test_06_stala_tekst.csv'))
        self.app.chart_name.set('Histogram')
        self.app.refresh_chart_options()
        self.assertNotIn('constant', self.app.x_box['values'])


if __name__ == '__main__':
    unittest.main()
