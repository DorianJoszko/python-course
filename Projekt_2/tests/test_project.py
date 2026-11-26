import tempfile
import unittest
from pathlib import Path

import pandas as pd
from studio.session import DataSession
from studio.plots import make_figure, correlation_table

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'


class TestLab6(unittest.TestCase):
    def test_separators(self):
        a = DataSession.from_csv(DATA / 'test_01_przecinek.csv')
        b = DataSession.from_csv(DATA / 'test_02_srednik.csv')
        self.assertEqual(a.raw.shape, (3, 3))
        pd.testing.assert_frame_equal(a.raw, b.raw)

    def test_bad_row(self):
        with self.assertRaisesRegex(ValueError, 'wiersz'):
            DataSession.from_csv(DATA / 'test_05_bledne_wiersze.csv')

    def test_missing_duplicates(self):
        s = DataSession.from_csv(DATA / 'test_03_braki_duplikaty.csv')
        self.assertEqual(s.profile()['duplikaty_pelne'], 1)
        self.assertEqual(s.drop_exact_duplicates(), 1)
        self.assertEqual(s.fill_missing('value', 'median'), 1)
        self.assertEqual(s.fill_missing('group', 'mode'), 1)
        self.assertEqual(len(s.current), 4)
        self.assertEqual(s.current.isna().sum().sum(), 0)
        self.assertEqual(s.audit_log[0]['rekordy_dotkniete'], 1)
        self.assertTrue(s.raw.isna().any().any())
        s.reset()
        self.assertEqual(len(s.current), 5)

    def test_drop_missing(self):
        s = DataSession.from_csv(DATA / 'test_03_braki_duplikaty.csv')
        self.assertEqual(s.drop_missing(['value']), 2)
        self.assertEqual(len(s.current), 3)

    def test_range_and_outliers(self):
        s = DataSession.from_csv(DATA / 'test_04_zakres_outlier.csv')
        original_rooms = s.current['AveRooms'].copy()
        self.assertEqual(s.range_mask('HouseAge', 0, 52).sum(), 1)
        self.assertEqual(s.apply_range('HouseAge', 0, 52, 'nan'), 1)
        self.assertEqual(s.current.HouseAge.isna().sum(), 1)
        self.assertEqual(s.handle_outliers('AveRooms', 1.5, 'mark'), 1)
        self.assertEqual(s.current['AveRooms_outlier_IQR'].sum(), 1)
        pd.testing.assert_series_equal(s.current['AveRooms'], original_rooms)
        with self.assertRaises(ValueError):
            s.apply_range('HouseAge', 10, 0)

    def test_export_reload(self):
        s = DataSession.from_csv(DATA / 'test_03_braki_duplikaty.csv')
        s.drop_exact_duplicates()
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'cleaned.csv'
            s.export_csv(output)
            reloaded = DataSession.from_csv(output)
            pd.testing.assert_frame_equal(s.current.reset_index(drop=True), reloaded.current)
            s.export_report(tmp)
            self.assertTrue((Path(tmp) / 'raport_zmian.csv').is_file())


    def test_csv_wrong_field_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wrong.csv'
            for delimiter in (',', ';'):
                for row, actual in [(f'1{delimiter}2', 2), (f'1{delimiter}2{delimiter}3{delimiter}4', 4)]:
                    with self.subTest(delimiter=delimiter, actual=actual):
                        path.write_text(delimiter.join(['a', 'b', 'c']) + '\n' + row + '\n', encoding='utf-8')
                        with self.assertRaisesRegex(ValueError, rf'linia 2.*{actual} pól zamiast 3'):
                            DataSession.from_csv(path)

    def test_csv_empty_and_header_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'empty.csv'
            for content in ('', '  \n', 'a,b\n'):
                with self.subTest(content=content):
                    path.write_text(content, encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, 'Dodaj'):
                        DataSession.from_csv(path)

    def test_csv_invalid_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'encoding.csv'
            path.write_bytes(b'a,b\n1,\xff\n')
            with self.assertRaisesRegex(ValueError, 'UTF-8'):
                DataSession.from_csv(path)

    def test_csv_quoted_fields_and_explicit_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'quoted.csv'
            path.write_text('a;b;c\n1;"A;B";\n2;"tekst\nwielowierszowy";3\n', encoding='utf-8')
            session = DataSession.from_csv(path)
            self.assertEqual(session.raw.shape, (2, 3))
            self.assertEqual(session.raw.iloc[0]['b'], 'A;B')
            self.assertTrue(pd.isna(session.raw.iloc[0]['c']))
            self.assertEqual(session.raw.iloc[1]['b'].replace('\r\n', '\n'), 'tekst\nwielowierszowy')

    def test_csv_unclosed_quote(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'quote.csv'
            path.write_text('a,b\n1,"tekst\n', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'cudzysłow'):
                DataSession.from_csv(path)

    def test_iqr_keep_and_reason_in_export(self):
        session = DataSession.from_csv(DATA / 'test_04_zakres_outlier.csv')
        original = session.current.copy(deep=True)
        self.assertEqual(session.iqr_mask('AveRooms').sum(), 1)
        self.assertEqual(session.handle_outliers('AveRooms', strategy='keep', reason='Wartość potwierdzona.'), 0)
        pd.testing.assert_frame_equal(session.current, original)
        self.assertEqual(session.audit_log[-1]['rekordy_dotkniete'], 0)
        with tempfile.TemporaryDirectory() as tmp:
            session.export_report(tmp)
            report = pd.read_csv(Path(tmp) / 'raport_zmian.csv')
            self.assertIn("'wykryte': 1", report.iloc[-1]['parametry'])
            self.assertIn('Wartość potwierdzona.', report.iloc[-1]['parametry'])

    def test_iqr_strategies_and_default_reason(self):
        for strategy in ('mark', 'clip', 'drop'):
            with self.subTest(strategy=strategy):
                session = DataSession.from_csv(DATA / 'test_04_zakres_outlier.csv')
                original = session.raw.copy(deep=True)
                self.assertEqual(session.handle_outliers('AveRooms', strategy=strategy), 1)
                self.assertIn(session.outlier_reason(strategy), session.audit_log[-1]['parametry'])
                pd.testing.assert_frame_equal(session.raw, original)
                if strategy == 'drop':
                    self.assertEqual(len(session.current), len(original) - 1)
                else:
                    self.assertEqual(len(session.current), len(original))
                    pd.testing.assert_series_equal(session.current['HouseAge'], original['HouseAge'])


class TestLab7(unittest.TestCase):
    def setUp(self):
        self.s = DataSession(pd.DataFrame({'number': [1, 2, 3, 4, 5, 6], 'y': [3, 1, 4, 2, 7, 6], 'cat': ['A', 'B', 'A', 'C', 'B', 'A'], 'constant': [5]*6}))

    def test_four_plots_and_export(self):
        for kind, x, y in [('histogram', 'number', None), ('scatter', 'number', 'y'), ('box', 'number', None), ('bar', 'cat', None)]:
            fig = make_figure(self.s, kind, x, y)
            with tempfile.TemporaryDirectory() as tmp:
                file = Path(tmp) / f'{kind}.png'
                fig.savefig(file)
                self.assertGreater(file.stat().st_size, 500)

    def test_reject_text_and_constant(self):
        for kind, x in [('histogram', 'cat'), ('box', 'cat'), ('histogram', 'constant')]:
            with self.assertRaises(ValueError):
                make_figure(self.s, kind, x)
        with self.assertRaises(ValueError):
            make_figure(self.s, 'scatter', 'number', 'cat')

    def test_correlation(self):
        corr = correlation_table(self.s)
        self.assertIn('number', corr)
        self.assertNotIn('constant', corr)
        self.assertAlmostEqual(corr.loc['number','number'], 1)


class TestQualityGUI(unittest.TestCase):
    def setUp(self):
        import tkinter as tk
        from studio.gui import StudioApp
        try:
            self.app = StudioApp()
        except tk.TclError:
            self.skipTest('Integracja GUI wymaga wyświetlacza/Xvfb.')
        self.app.withdraw()
        self.addCleanup(self.app._on_close)
        self.assertTrue(self.app.load_path(DATA / 'test_04_zakres_outlier.csv'))

    def test_global_missing_and_duplicates_ignore_selected_column(self):
        app = self.app
        self.assertTrue(app.load_path(DATA / 'test_03_braki_duplikaty.csv'))
        original = app.session.raw.copy(deep=True)
        app.clean_column.set('id')
        app.apply_operation('duplicates')
        self.assertEqual(len(app.session.current), 4)
        self.assertEqual(app.session.audit_log[-1]['rekordy_dotkniete'], 1)
        app.apply_operation('drop_missing')
        self.assertEqual(len(app.session.current), 2)
        self.assertEqual(app.session.current['id'].tolist(), [1, 4])
        self.assertEqual(app.session.audit_log[-1]['rekordy_dotkniete'], 2)
        pd.testing.assert_frame_equal(app.session.raw, original)
        app.apply_operation('drop_missing')
        self.assertEqual(app.session.audit_log[-1]['rekordy_dotkniete'], 0)

    def test_fill_missing_remains_column_specific(self):
        app = self.app
        self.assertTrue(app.load_path(DATA / 'test_03_braki_duplikaty.csv'))
        app.clean_column.set('value')
        app.missing_strategy.set('Mediana')
        original_group = app.session.current['group'].copy()
        app.apply_operation('fill_missing')
        self.assertEqual(app.session.current['value'].isna().sum(), 0)
        pd.testing.assert_series_equal(app.session.current['group'], original_group)
        self.assertEqual(len(app.session.current), 5)

    def test_failed_import_preserves_session(self):
        from unittest.mock import patch
        original = self.app.session
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'wrong.csv'
            path.write_text('a,b,c\n1,2\n', encoding='utf-8')
            with patch('studio.gui.messagebox.showerror') as error:
                self.assertFalse(self.app.load_path(path))
                self.assertIn('linia 2', error.call_args.args[1])
                self.assertIs(self.app.session, original)

    def test_iqr_preview_confirmation_and_custom_reason(self):
        from unittest.mock import patch
        app = self.app
        app.clean_column.set('AveRooms')
        app.outlier_strategy.set('Pozostaw')
        app.outlier_reason.set('Wartość zweryfikowana.')
        original = app.session.current.copy(deep=True)
        app.check_iqr()
        self.assertIn('progi', app.operation_result.cget('text'))
        self.assertEqual(app.session.audit_log, [])
        with patch('studio.gui.messagebox.askyesno', return_value=False):
            app.apply_operation('iqr')
        self.assertEqual(app.session.audit_log, [])
        with patch('studio.gui.messagebox.askyesno', return_value=True) as dialog:
            app.apply_operation('iqr')
            self.assertIn('Wartość zweryfikowana.', dialog.call_args.args[1])
        self.assertIn('Wartość zweryfikowana.', app.session.audit_log[-1]['parametry'])
        self.assertEqual(app.outlier_reason.get(), '')
        pd.testing.assert_frame_equal(app.session.current, original)


if __name__ == '__main__':
    unittest.main()
