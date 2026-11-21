"""Testy nowych nazw i wielokrotnego eksportu oraz regresja GUI Lab 8–9."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import tkinter as tk
from matplotlib.figure import Figure
from studio.file_names import default_chart_name, sanitize_filename, chosen_base, next_available_path, save_figure_unique

ROOT = Path(__file__).resolve().parents[1]

class FilenameTests(unittest.TestCase):
    def test_defaults(self):
        self.assertEqual(default_chart_name('histogram','current','MedInc'), 'histogram-current-MedInc')
        self.assertEqual(default_chart_name('scatter','raw','MedInc','MedHouseVal'), 'scatter-raw-MedInc-MedHouseVal')
        self.assertEqual(default_chart_name('box','current','AveBedrms'),'box-current-AveBedrms')
        self.assertEqual(default_chart_name('bar','current','Region'),'bar-current-Region')
        self.assertEqual(default_chart_name('correlation','raw'),'korelacja-raw')

    def test_custom_and_windows_names(self):
        self.assertEqual(chosen_base('Moja analiza.png','box','raw','Region',None),'Moja analiza')
        self.assertEqual(chosen_base('  ','box','raw','Region',None),'box-raw-Region')
        self.assertEqual(sanitize_filename('wynik:a/b?c'), 'wynik_a_b_c')
        self.assertEqual(sanitize_filename('CON'),'_CON')
        with self.assertRaises(ValueError):sanitize_filename('....  ')

    def test_no_overwrite_png_and_pdf(self):
        fig=Figure(figsize=(4,3),dpi=100)
        ax=fig.add_subplot(111)
        ax.plot([1,2,3],[3,1,2])
        with tempfile.TemporaryDirectory() as tmp:
            for fmt in ('png','pdf'):
                paths=[save_figure_unique(fig,tmp,'scatter-raw-X-Y',fmt) for _ in range(4)]
                self.assertEqual([p.name for p in paths], [f'scatter-raw-X-Y{suffix}.{fmt}' for suffix in ('','(1)','(2)','(3)')])
                self.assertGreater(min(p.stat().st_size for p in paths),900)
                original=paths[0].read_bytes()
                save_figure_unique(fig,tmp,'scatter-raw-X-Y',fmt)
                self.assertEqual(paths[0].read_bytes(),original)

    def test_holes_are_filled_and_actual_format(self):
        fig=Figure(figsize=(3,2));fig.add_subplot(111).plot([0,1],[2,3])
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp,'moj(1).png').write_text('istniejący')
            p1=save_figure_unique(fig,tmp,'moj','png')
            p2=save_figure_unique(fig,tmp,'moj','png')
            self.assertEqual(p1.name,'moj.png')
            self.assertEqual(p2.name,'moj(2).png')
            self.assertEqual(Path(tmp,'moj(1).png').read_text(),'istniejący')
            self.assertTrue(p2.read_bytes().startswith(b'\x89PNG'))

class GUIRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            probe=tk.Tk();probe.withdraw();probe.destroy()
        except tk.TclError:
            raise unittest.SkipTest('Testy GUI wymagają Xvfb lub ekranu.')
    def setUp(self):
        from studio.gui import StudioApp
        self.app=StudioApp();self.app.withdraw()
        self.assertTrue(self.app.load_path(ROOT/'data'/'test_01_przecinek.csv'))
    def tearDown(self):
        self.app._on_close()

    def test_layout_and_same_canvas_after_7_charts(self):
        old=None
        for name in ['Macierz korelacji']*3+['Histogram','Punktowy (scatter)','Pudełkowy (box)','Macierz korelacji']:
            self.app.chart_name.set(name);self.app.refresh_chart_options()
            self.app.generate_chart();self.app.update()
            self.assertTrue(self.app._has_chart)
            state=(self.app.figure,self.app.canvas,self.app.toolbar)
            if old is None:old=state
            self.assertTrue(all(o is n for o,n in zip(old,state)))
            self.assertEqual(len(self.app.figure.axes),2 if name=='Macierz korelacji' else 1)
        self.app.geometry('1600x900');self.app.update();self.app._resize_layout();self.app.update()
        self.assertEqual(len(self.app.figure.axes),2)

    def test_export_name_uses_rendered_params_not_unrendered_selection(self):
        self.app.chart_name.set('Histogram');self.app.refresh_chart_options()
        x=self.app.x_column.get()
        self.app.generate_chart()
        self.app.chart_name.set('Macierz korelacji');self.app.refresh_chart_options()
        with tempfile.TemporaryDirectory() as tmp:
            selected=Path(tmp)/f'histogram-current-{x}.png'
            with patch('studio.gui.filedialog.askdirectory',return_value=str(Path(tmp))):
                self.app.save_chart('png');self.app.save_chart('png')
            self.assertTrue(selected.exists())
            self.assertTrue((Path(tmp)/f'histogram-current-{x}(1).png').exists())
            self.assertIn('histogram-current',self.app.status.get())

    def test_user_custom_filename_and_pdf(self):
        self.app.chart_name.set('Macierz korelacji');self.app.refresh_chart_options()
        self.app.generate_chart();self.app.file_name.set('Mój wykres')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'Mój wykres.pdf'
            with patch('studio.gui.filedialog.askdirectory',return_value=str(Path(tmp))):
                self.app.save_chart('pdf');self.app.save_chart('pdf')
            self.assertTrue(p.exists())
            self.assertTrue((Path(tmp)/'Mój wykres(1).pdf').exists())
            self.assertTrue(p.read_bytes().startswith(b'%PDF-'))

if __name__=='__main__': unittest.main()
