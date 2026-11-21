"""Regresje: widoczna nazwa automatyczna, nazwy własne i seryjny eksport bez nadpisywania."""
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

class RealGuiExportFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            probe=tk.Tk();probe.withdraw();probe.destroy()
        except tk.TclError:
            raise unittest.SkipTest('GUI wymaga wyświetlacza.')

    def setUp(self):
        from studio.gui import StudioApp
        self.app=StudioApp()
        self.app.withdraw()
        self.assertTrue(self.app.load_path(ROOT/'data'/'california_housing_z_problemami.csv'))

    def tearDown(self):
        self.app._on_close()

    def test_autoname_changes_in_actual_entry_on_every_parameter_change(self):
        a=self.app
        self.assertEqual(a.file_name.get(),'histogram-current-MedInc')
        a.chart_name.set('Punktowy (scatter)')
        a.refresh_chart_options()
        a.x_column.set('MedInc')
        a.y_column.set('MedHouseVal')
        self.assertEqual(a.file_name.get(),'scatter-current-MedInc-MedHouseVal')
        a.chart_source.set('raw')
        a.refresh_chart_options()
        self.assertEqual(a.file_name.get(),'scatter-raw-MedInc-MedHouseVal')
        a.x_column.set('HouseAge')
        self.assertEqual(a.file_name.get(),'scatter-raw-HouseAge-MedHouseVal')
        a.chart_name.set('Macierz korelacji')
        a.refresh_chart_options()
        self.assertEqual(a.file_name.get(),'korelacja-raw')

    def test_custom_name_stays_when_chart_params_change(self):
        a=self.app
        a.file_name.set('Moja prezentacja')
        a.chart_name.set('Macierz korelacji')
        a.chart_source.set('raw')
        a.refresh_chart_options()
        self.assertEqual(a.file_name.get(),'Moja prezentacja')
        a.file_name.set('')
        self.assertEqual(a.file_name.get(),'korelacja-raw')

    def test_export_through_real_gui_buttons_creates_numbered_png_pdf(self):
        a=self.app
        a.generate_chart()
        with tempfile.TemporaryDirectory() as directory:
            with patch('studio.gui.filedialog.askdirectory',return_value=directory):
                for _ in range(4):
                    a.save_chart('png')
                for _ in range(3):
                    a.save_chart('pdf')
            for ext, n in [('png',4),('pdf',3)]:
                for i in range(n):
                    suffix=f'({i})' if i else ''
                    path=Path(directory)/f'histogram-current-MedInc{suffix}.{ext}'
                    self.assertTrue(path.is_file(),path)
                    self.assertGreater(path.stat().st_size,1000)
            self.assertTrue((Path(directory)/'histogram-current-MedInc.png').read_bytes().startswith(b'\x89PNG'))
            self.assertTrue((Path(directory)/'histogram-current-MedInc.pdf').read_bytes().startswith(b'%PDF'))

    def test_export_uses_rendered_not_unrendered_parameters(self):
        a=self.app
        a.generate_chart()
        a.chart_name.set('Macierz korelacji')
        a.refresh_chart_options()
        self.assertEqual(a.file_name.get(),'korelacja-current')
        with tempfile.TemporaryDirectory() as directory:
            with patch('studio.gui.filedialog.askdirectory',return_value=directory):
                a.save_chart('png')
            self.assertTrue((Path(directory)/'histogram-current-MedInc.png').exists())
            self.assertFalse((Path(directory)/'korelacja-current.png').exists())

    def test_custom_file_name_and_numbering_after_chart_change(self):
        a=self.app
        a.file_name.set('Podsumowanie')
        a.chart_name.set('Pudełkowy (box)')
        a.refresh_chart_options()
        a.generate_chart()
        with tempfile.TemporaryDirectory() as directory:
            with patch('studio.gui.filedialog.askdirectory',return_value=directory):
                a.save_chart('pdf')
                a.save_chart('pdf')
            self.assertTrue((Path(directory)/'Podsumowanie.pdf').exists())
            self.assertTrue((Path(directory)/'Podsumowanie(1).pdf').exists())

if __name__=='__main__':unittest.main()
