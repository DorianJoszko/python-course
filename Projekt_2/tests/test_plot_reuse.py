"""Regresja: heatmapy nie nakładają się na siebie, w tym po maksymalizacji."""
from __future__ import annotations

import io
import tkinter as tk
import unittest

import numpy as np
from PIL import Image
from matplotlib.figure import Figure

from studio.gui import StudioApp
from studio.session import DataSession
from studio.plot_renderer import draw_on_figure
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PlotRendererNoTk(unittest.TestCase):
    def setUp(self):
        self.session = DataSession.from_csv(ROOT / 'data' / 'test_01_przecinek.csv')
        self.fig = Figure(figsize=(7, 5), dpi=100)

    def test_heatmap_colorbar_is_not_accumulated(self):
        for _ in range(6):
            draw_on_figure(self.fig, self.session, 'correlation')
            self.assertEqual(len(self.fig.axes), 2)
        draw_on_figure(self.fig, self.session, 'histogram',
                       x=self.session.raw.select_dtypes('number').columns[0])
        self.assertEqual(len(self.fig.axes), 1)
        draw_on_figure(self.fig, self.session, 'correlation')
        self.assertEqual(len(self.fig.axes), 2)

    def test_pixels_do_not_contain_old_heatmap(self):
        cols = list(self.session.raw.select_dtypes('number').columns)
        draw_on_figure(self.fig, self.session, 'correlation')
        buf1 = io.BytesIO()
        self.fig.savefig(buf1, format='png')
        draw_on_figure(self.fig, self.session, 'histogram', x=cols[0])
        buf2 = io.BytesIO()
        self.fig.savefig(buf2, format='png')
        a = np.asarray(Image.open(io.BytesIO(buf1.getvalue())).convert('RGB')).astype(np.int16)
        b = np.asarray(Image.open(io.BytesIO(buf2.getvalue())).convert('RGB')).astype(np.int16)
        self.assertGreater(float(np.abs(a-b).mean()), 3.0)


class PlotReuseGui(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            root = tk.Tk()
            root.withdraw()
            root.destroy()
        except tk.TclError:
            raise unittest.SkipTest('Testy GUI wymagają wyświetlacza lub Xvfb.')

    def setUp(self):
        self.app = StudioApp()
        self.app.geometry('1560x920')
        self.assertTrue(self.app.load_path(ROOT / 'data' / 'california_housing_z_problemami.csv'))
        self.app.tabs.select(self.app.chart_tab)
        self.app.update()

    def tearDown(self):
        self.app._on_close()

    def test_repeated_heatmaps_and_different_charts_on_same_figure(self):
        figure_id = canvas_id = toolbar_id = None
        sequence = ['Macierz korelacji'] * 4 + [
            'Histogram', 'Macierz korelacji', 'Punktowy (scatter)',
            'Macierz korelacji', 'Pudełkowy (box)', 'Macierz korelacji',
            'Słupkowy (bar)', 'Histogram', 'Macierz korelacji']
        for i, name in enumerate(sequence):
            self.app.chart_name.set(name)
            self.app.refresh_chart_options()
            self.app.generate_chart()
            self.app.update()
            self.assertTrue(self.app._has_chart)
            if i == 0:
                figure_id, canvas_id, toolbar_id = self.app.figure, self.app.canvas, self.app.toolbar
            self.assertIs(self.app.figure, figure_id)
            self.assertIs(self.app.canvas, canvas_id)
            self.assertIs(self.app.toolbar, toolbar_id)
            self.assertEqual(len(self.app.figure.axes), 2 if name == 'Macierz korelacji' else 1)
            png = io.BytesIO()
            self.app.figure.savefig(png, format='png')
            self.assertGreater(len(png.getvalue()), 2000)
        # Symulacja zmiany rozdzielczości/maksymalizacji w obrębie Tk.
        self.app.geometry('1920x1080')
        self.app.update()
        self.app._refresh_plot_layout()
        self.app.update()
        self.assertIs(self.app.figure, figure_id)
        self.assertEqual(len(self.app.figure.axes), 2)
        self.app.chart_name.set('Histogram')
        self.app.refresh_chart_options()
        self.app.generate_chart()
        self.assertEqual(len(self.app.figure.axes), 1)

    def test_after_cleaning_and_loading_keep_same_canvas(self):
        self.app.chart_name.set('Macierz korelacji')
        self.app.generate_chart()
        self.app.update()
        fig, canv, toolbar = self.app.figure, self.app.canvas, self.app.toolbar
        self.app.apply_operation('duplicates')
        self.assertEqual(len(self.app.figure.axes), 0)
        self.app.generate_chart()
        self.assertEqual(len(self.app.figure.axes), 2)
        self.app.load_path(ROOT / 'data' / 'test_01_przecinek.csv')
        self.app.generate_chart()
        self.assertIs(self.app.figure, fig)
        self.assertIs(self.app.canvas, canv)
        self.assertIs(self.app.toolbar, toolbar)
        self.assertEqual(len(self.app.figure.axes), 2)

if __name__ == '__main__':
    unittest.main()
