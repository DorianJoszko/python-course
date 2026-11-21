"""Regresje: automatyczna nazwa, eksport bez podglądu, dialog Zapisz jako, numeracja."""
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch
from studio.file_names import automatic_name, export_base, next_free_path, save_unique
from studio.gui import StudioApp
from matplotlib.figure import Figure

ROOT=Path(__file__).resolve().parents[1]


class NamesTests(unittest.TestCase):
    def test_names(self):
        self.assertEqual(automatic_name('scatter','current','MedInc','MedHouseVal'),'scatter-current-MedInc-MedHouseVal')
        self.assertEqual(automatic_name('correlation','raw'),'korelacja-raw')
        self.assertEqual(export_base('', 'histogram','raw','Population'),'histogram-raw-Population')
        self.assertEqual(export_base('  Moja analiza  ','histogram','raw','MedInc'),'Moja analiza')

    def test_no_overwrite_and_formats(self):
        fig=Figure();fig.add_subplot(111).plot([1,2,3],[2,3,1])
        with tempfile.TemporaryDirectory() as d:
            for fmt in ('png','pdf'):
                initial=next_free_path(d,'test',fmt)
                self.assertEqual(initial.name,f'test.{fmt}')
                for idx in range(4):
                    p=save_unique(fig,Path(d)/f'test.{fmt}',fmt)
                    self.assertEqual(p.name,f'test{f"({idx})" if idx else ""}.{fmt}')
                    self.assertGreater(p.stat().st_size,900)
                self.assertEqual(next_free_path(d,'test',fmt).name,f'test(4).{fmt}')


class GUIExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            w=tk.Tk();w.withdraw();w.destroy()
        except tk.TclError:
            raise unittest.SkipTest('Integracja GUI wymaga wyświetlacza/Xvfb.')

    def setUp(self):
        self.app=StudioApp();self.app.withdraw()
        self.assertTrue(self.app.load_path(ROOT/'data'/'california_housing_z_problemami.csv'))
        self.app.tabs.select(self.app.chart_tab)
        self.app.update()

    def tearDown(self):self.app._on_close()

    def test_custom_starts_empty_and_never_autofilled(self):
        a=self.app
        self.assertEqual(a.file_name.get(),'')
        self.assertIn('histogram-current-MedInc',a.default_file_label.get())
        a.chart_name.set('Punktowy (scatter)');a.refresh_chart_options()
        a.y_column.set('MedHouseVal')
        self.assertEqual(a.file_name.get(),'')
        self.assertIn('scatter-current-MedInc-MedHouseVal',a.default_file_label.get())
        a.chart_source.set('raw');a.refresh_chart_options()
        self.assertEqual(a.file_name.get(),'')
        self.assertIn('scatter-raw-MedInc-MedHouseVal',a.default_file_label.get())
        a.file_name.set('Moja nazwa')
        a.chart_name.set('Macierz korelacji');a.refresh_chart_options()
        self.assertEqual(a.file_name.get(),'Moja nazwa')
        a.file_name.set('')
        self.assertEqual(a.file_name.get(),'')
        self.assertIn('korelacja-raw',a.default_file_label.get())

    def test_direct_export_without_preview_and_pdf_and_numbering(self):
        a=self.app
        self.assertIsNone(a.figure)
        with tempfile.TemporaryDirectory() as d:
            a.export_directory=Path(d)
            paths=[]
            def select_path(**kwargs):
                self.assertEqual(kwargs['initialdir'],d)
                self.assertTrue(kwargs['initialfile'].startswith('histogram-current-MedInc'))
                self.assertEqual(kwargs['filetypes'][0][1],'*.*')
                path=Path(d)/kwargs['initialfile']
                paths.append(path)
                return str(path)
            with patch('studio.gui.filedialog.asksaveasfilename',side_effect=select_path):
                for _ in range(3):a.save_chart('png')
                a.save_chart('pdf')
            self.assertEqual([p.name for p in paths],['histogram-current-MedInc.png','histogram-current-MedInc(1).png','histogram-current-MedInc(2).png','histogram-current-MedInc.pdf'])
            for p in paths:self.assertGreater(p.stat().st_size,1000)
            self.assertIsNone(a.figure) # eksport nie tworzy podglądu
            self.assertEqual(a.file_name.get(),'')

    def test_export_uses_current_settings_not_existing_preview(self):
        a=self.app
        a.generate_chart()
        before_fig=a.figure
        before_axes=len(a.figure.axes)
        a.chart_name.set('Macierz korelacji');a.refresh_chart_options()
        with tempfile.TemporaryDirectory() as d:
            a.export_directory=Path(d)
            with patch('studio.gui.filedialog.asksaveasfilename',return_value=str(Path(d)/'korelacja-current.png')):
                a.save_chart('png')
            self.assertTrue((Path(d)/'korelacja-current.png').is_file())
            self.assertIs(a.figure,before_fig)
            self.assertEqual(len(a.figure.axes),before_axes)

    def test_repeated_preview_correlation_and_histogram(self):
        a=self.app
        fig=canvas=toolbar=None
        for kind in ['Macierz korelacji','Macierz korelacji','Histogram','Macierz korelacji','Pudełkowy (box)']:
            a.chart_name.set(kind);a.refresh_chart_options();a.generate_chart();a.update()
            self.assertTrue(a._has_chart)
            if fig is None:fig,canvas,toolbar=a.figure,a.canvas,a.toolbar
            self.assertIs(a.figure,fig)
            self.assertIs(a.canvas,canvas)
            self.assertIs(a.toolbar,toolbar)
            self.assertEqual(len(a.figure.axes),2 if kind=='Macierz korelacji' else 1)

    def test_native_dialog_manual_name_and_no_overwrite(self):
        a=self.app
        with tempfile.TemporaryDirectory() as d:
            a.export_directory=Path(d)
            chosen=Path(d)/'ręcznie wybrana.png'
            with patch('studio.gui.filedialog.asksaveasfilename',return_value=str(chosen)):
                a.save_chart('png');a.save_chart('png')
            self.assertTrue(chosen.is_file())
            self.assertTrue((Path(d)/'ręcznie wybrana(1).png').is_file())

if __name__=='__main__':unittest.main()
