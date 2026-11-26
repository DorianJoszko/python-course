"""Tkinter GUI (lab 8–9): niezależny podgląd i eksport bieżących parametrów."""
from __future__ import annotations
import os
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from .session import DataSession
from .gui_logic import CHART_TYPES, chart_columns, parse_number
from .plot_renderer import draw_on_figure
from .file_names import automatic_name, export_base, next_free_path, save_unique


def downloads_folder() -> Path:
    """Pobrane według Windows Known Folders; fallback dla innych systemów."""
    if os.name=='nt':
        try:
            import ctypes
            import uuid
            from ctypes import wintypes
            class GUID(ctypes.Structure):
                _fields_=[('Data1',wintypes.DWORD),('Data2',wintypes.WORD),('Data3',wintypes.WORD),('Data4',ctypes.c_ubyte*8)]
            g=uuid.UUID('374de290-123f-4565-9164-39c4925e467b')
            raw=g.bytes_le
            guid=GUID.from_buffer_copy(raw)
            ptr=ctypes.c_wchar_p()
            sh=ctypes.windll.shell32
            if sh.SHGetKnownFolderPath(ctypes.byref(guid),0,None,ctypes.byref(ptr))==0:
                try:
                    path=Path(ptr.value)
                    if path.is_dir(): return path
                finally:
                    ctypes.windll.ole32.CoTaskMemFree(ptr)
        except (AttributeError,OSError,ValueError):
            pass
    for name in ('Downloads','Pobrane'):
        path=Path.home()/name
        if path.is_dir(): return path
    return Path.home()


class StudioApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Studio jakości i wizualizacji danych — Projekt 2')
        self.geometry('1280x850')
        self.minsize(960,640)
        self.session: DataSession | None=None
        self.current_path: Path | None=None
        self.figure: Figure | None=None
        self.canvas: FigureCanvasTkAgg | None=None
        self.toolbar: NavigationToolbar2Tk | None=None
        self._has_chart=False
        self._plot_resize_job=None
        self.export_directory=downloads_folder()
        self.chart_name=tk.StringVar(value='Histogram')
        self.chart_source=tk.StringVar(value='current')
        self.source=tk.StringVar(value='current')
        self.x_column=tk.StringVar()
        self.y_column=tk.StringVar()
        self.chart_title=tk.StringVar()
        self.file_name=tk.StringVar(value='')  # NIGDY automatycznie nie zapełniaj pola niestandardowego
        self.default_file_label=tk.StringVar(value='Nazwa automatyczna: —')
        self.clean_column=tk.StringVar()
        self.missing_strategy=tk.StringVar(value='Mediana')
        self.range_strategy=tk.StringVar(value='Oznacz')
        self.outlier_strategy=tk.StringVar(value='Oznacz')
        self.outlier_reason=tk.StringVar(value='')
        self.minimum=tk.StringVar(value='0')
        self.maximum=tk.StringVar(value='52')
        self.factor=tk.StringVar(value='1.5')
        self.status=tk.StringVar(value='Wczytaj CSV, aby rozpocząć.')
        self.summary=tk.StringVar(value='Brak danych')
        self._setup_ui()
        for var in (self.chart_name,self.chart_source,self.x_column,self.y_column,self.file_name):
            var.trace_add('write',self._update_default_file_label)
        self._refresh_all()
        self.protocol('WM_DELETE_WINDOW',self._on_close)

    def _setup_ui(self):
        header=ttk.Frame(self,padding=(16,12));header.pack(fill='x')
        ttk.Label(header,text='Studio jakości i wizualizacji danych',font=('Segoe UI',18,'bold')).pack(anchor='w')
        ttk.Label(header,text='Programowanie V  •  Projekt 2  •  Laboratoria 6–9').pack(anchor='w')
        row=ttk.Frame(self,padding=(16,2,16,12));row.pack(fill='x')
        ttk.Button(row,text='Otwórz CSV',command=self.open_csv).pack(side='left',padx=(0,8))
        ttk.Button(row,text='Załaduj przykładowe dane',command=self.open_example).pack(side='left',padx=(0,8))
        ttk.Button(row,text='Przywróć dane surowe',command=self.reset_data).pack(side='left',padx=(0,8))
        ttk.Label(row,textvariable=self.summary).pack(side='left',padx=10)
        self.tabs=ttk.Notebook(self);self.tabs.pack(fill='both',expand=True,padx=10,pady=(0,8))
        self.data_tab=ttk.Frame(self.tabs,padding=10)
        self.clean_tab=ttk.Frame(self.tabs,padding=10)
        self.chart_tab=ttk.Frame(self.tabs,padding=10)
        self.report_tab=ttk.Frame(self.tabs,padding=10)
        for tab,title in ((self.data_tab,'Dane i profil'),(self.clean_tab,'Czyszczenie'),(self.chart_tab,'Wykresy i korelacja'),(self.report_tab,'Raport i eksport')):
            self.tabs.add(tab,text=title)
        self._data_ui();self._clean_ui();self._chart_ui();self._report_ui()
        ttk.Label(self,textvariable=self.status).pack(fill='x',padx=16,pady=(0,9))

    @staticmethod
    def _tree(parent):
        frame=ttk.Frame(parent);frame.pack(fill='both',expand=True,padx=4,pady=4)
        tree=ttk.Treeview(frame,show='headings')
        sy=ttk.Scrollbar(frame,orient='vertical',command=tree.yview)
        sx=ttk.Scrollbar(frame,orient='horizontal',command=tree.xview)
        tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        tree.grid(row=0,column=0,sticky='nsew');sy.grid(row=0,column=1,sticky='ns');sx.grid(row=1,column=0,sticky='ew')
        frame.columnconfigure(0,weight=1);frame.rowconfigure(0,weight=1)
        return tree

    def _fill_tree(self,tree,headers,rows):
        tree.delete(*tree.get_children());tree['columns']=headers
        for h in headers:
            tree.heading(h,text=h);tree.column(h,width=140,stretch=True,anchor='w')
        for record in rows:
            tree.insert('','end',values=['—' if pd.isna(v) else (f'{v:.5g}' if isinstance(v,float) else str(v)) for v in record])

    def _data_ui(self):
        bar=ttk.Frame(self.data_tab);bar.pack(fill='x',pady=(0,8))
        ttk.Label(bar,text='Źródło danych:').pack(side='left')
        box=ttk.Combobox(bar,textvariable=self.source,values=['current','raw'],width=12,state='readonly');box.pack(side='left',padx=8)
        box.bind('<<ComboboxSelected>>',lambda _e:self.refresh_data_tab())
        self.data_metrics=ttk.Label(bar,text='—');self.data_metrics.pack(side='left',padx=15)
        panes=ttk.Panedwindow(self.data_tab,orient='vertical');panes.pack(fill='both',expand=True)
        a=ttk.LabelFrame(panes,text='Podgląd pierwszych 80 wierszy');b=ttk.LabelFrame(panes,text='Profil kolumn i statystyki')
        panes.add(a,weight=3);panes.add(b,weight=2)
        self.data_tree=self._tree(a);self.profile_tree=self._tree(b)

    def _clean_ui(self):
        canvas=tk.Canvas(self.clean_tab,highlightthickness=0)
        sb=ttk.Scrollbar(self.clean_tab,orient='vertical',command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set)
        sb.pack(side='right',fill='y');canvas.pack(side='left',fill='both',expand=True)
        inside=ttk.Frame(canvas);w=canvas.create_window((0,0),window=inside,anchor='nw')
        inside.bind('<Configure>',lambda _e:canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>',lambda e:canvas.itemconfigure(w,width=e.width))
        f=ttk.LabelFrame(inside,text='Operacje podstawowe — cały zbiór',padding=12);f.pack(fill='x',pady=8)
        ttk.Button(f,text='Usuń pełne duplikaty',command=lambda:self.apply_operation('duplicates')).pack(side='left',padx=5)
        ttk.Button(f,text='Usuń wiersze z brakami w dowolnej kolumnie',command=lambda:self.apply_operation('drop_missing')).pack(side='left',padx=5)
        f=ttk.LabelFrame(inside,text='Kolumna do operacji szczegółowych i uzupełnianie braków',padding=12);f.pack(fill='x',pady=8)
        ttk.Label(f,text='Kolumna').grid(row=0,column=0,sticky='w')
        self.clean_box=ttk.Combobox(f,textvariable=self.clean_column,state='readonly',width=25)
        self.clean_box.grid(row=1,column=0,padx=5,pady=5)
        ttk.Label(f,text='Strategia').grid(row=0,column=1,sticky='w')
        ttk.Combobox(f,textvariable=self.missing_strategy,values=['Mediana','Średnia','Dominanta'],state='readonly',width=17).grid(row=1,column=1,padx=5)
        ttk.Button(f,text='Uzupełnij braki',command=lambda:self.apply_operation('fill_missing')).grid(row=1,column=2,padx=5)
        f=ttk.LabelFrame(inside,text='Kontrola zakresu',padding=12);f.pack(fill='x',pady=8)
        for index,label,var in ((0,'Minimum',self.minimum),(1,'Maksimum',self.maximum)):
            ttk.Label(f,text=label).grid(row=0,column=index,sticky='w');ttk.Entry(f,textvariable=var,width=15).grid(row=1,column=index,padx=5)
        ttk.Label(f,text='Strategia').grid(row=0,column=2,sticky='w')
        ttk.Combobox(f,textvariable=self.range_strategy,values=['Oznacz','Zamień na brak','Przytnij'],state='readonly',width=17).grid(row=1,column=2,padx=5)
        ttk.Button(f,text='Sprawdź naruszenia',command=self.check_range).grid(row=1,column=3,padx=5)
        ttk.Button(f,text='Zastosuj regułę',command=lambda:self.apply_operation('range')).grid(row=1,column=4,padx=5)
        f=ttk.LabelFrame(inside,text='Wartości odstające IQR',padding=12);f.pack(fill='x',pady=8)
        ttk.Label(f,text='Mnożnik IQR').grid(row=0,column=0,sticky='w');ttk.Entry(f,textvariable=self.factor,width=15).grid(row=1,column=0,padx=5)
        ttk.Label(f,text='Strategia').grid(row=0,column=1,sticky='w')
        ttk.Combobox(f,textvariable=self.outlier_strategy,values=['Oznacz','Przytnij','Usuń','Pozostaw'],state='readonly',width=17).grid(row=1,column=1,padx=5)
        ttk.Button(f,text='Sprawdź IQR',command=self.check_iqr).grid(row=1,column=2,padx=5)
        ttk.Button(f,text='Zastosuj strategię',command=lambda:self.apply_operation('iqr')).grid(row=1,column=3,padx=5)
        ttk.Label(f,text='Uzasadnienie (opcjonalnie; puste = opis wybranej strategii)').grid(row=2,column=0,columnspan=4,sticky='w',pady=(10,2))
        ttk.Entry(f,textvariable=self.outlier_reason,width=70).grid(row=3,column=0,columnspan=4,sticky='we',padx=5)
        self.operation_result=ttk.Label(inside,text='Brak wykonanych operacji.');self.operation_result.pack(anchor='w',pady=10)

    def _chart_ui(self):
        f=ttk.LabelFrame(self.chart_tab,text='Parametry wizualizacji',padding=9);f.pack(fill='x',pady=(0,8))
        for i,label in enumerate(('Typ','Źródło','Kolumna X','Kolumna Y')):
            ttk.Label(f,text=label).grid(row=0,column=i,sticky='w',padx=4)
        self.chart_type_box=ttk.Combobox(f,textvariable=self.chart_name,values=list(CHART_TYPES),state='readonly',width=23)
        self.chart_type_box.grid(row=1,column=0,padx=4,pady=4)
        self.chart_type_box.bind('<<ComboboxSelected>>',lambda _e:self.refresh_chart_options())
        source=ttk.Combobox(f,textvariable=self.chart_source,values=['current','raw'],state='readonly',width=11)
        source.grid(row=1,column=1,padx=4);source.bind('<<ComboboxSelected>>',lambda _e:self.refresh_chart_options())
        self.x_box=ttk.Combobox(f,textvariable=self.x_column,state='readonly',width=22);self.x_box.grid(row=1,column=2,padx=4)
        self.y_box=ttk.Combobox(f,textvariable=self.y_column,state='readonly',width=22);self.y_box.grid(row=1,column=3,padx=4)
        ttk.Label(f,text='Tytuł (opcjonalnie)').grid(row=2,column=0,sticky='w',padx=4,pady=(8,0))
        ttk.Entry(f,textvariable=self.chart_title,width=43).grid(row=3,column=0,columnspan=2,sticky='we',padx=4,pady=3)
        ttk.Label(f,text='Niestandardowa nazwa pliku (opcjonalnie)').grid(row=4,column=0,columnspan=2,sticky='w',padx=4,pady=(8,0))
        ttk.Entry(f,textvariable=self.file_name,width=43).grid(row=5,column=0,columnspan=2,sticky='we',padx=4,pady=3)
        ttk.Label(f,textvariable=self.default_file_label,foreground='#4b6580').grid(row=6,column=0,columnspan=4,sticky='w',padx=4,pady=4)
        ttk.Button(f,text='Generuj wykres',command=self.generate_chart).grid(row=3,column=2,sticky='ew',padx=4)
        ttk.Button(f,text='Zapisz PNG',command=lambda:self.save_chart('png')).grid(row=3,column=3,sticky='ew',padx=4)
        ttk.Button(f,text='Zapisz PDF',command=lambda:self.save_chart('pdf')).grid(row=4,column=3,sticky='ew',padx=4)
        self.chart_area=ttk.LabelFrame(self.chart_tab,text='Podgląd wykresu w oknie',padding=6);self.chart_area.pack(fill='both',expand=True)
        self.chart_placeholder=ttk.Label(self.chart_area,text='Wczytaj CSV, wybierz parametry i kliknij „Generuj wykres”.')
        self.chart_placeholder.pack(expand=True)

    def _report_ui(self):
        bar=ttk.Frame(self.report_tab);bar.pack(fill='x',pady=6)
        ttk.Button(bar,text='Zapisz oczyszczone CSV',command=self.save_csv).pack(side='left',padx=4)
        ttk.Button(bar,text='Zapisz pełny raport',command=self.save_report).pack(side='left',padx=4)
        ttk.Button(bar,text='Odśwież raport',command=self.refresh_report).pack(side='left',padx=4)
        self.report_tree=self._tree(self.report_tab)

    def _err(self,title,exc):
        self.status.set(f'{title}: {exc}');messagebox.showerror(title,str(exc),parent=self)

    def _require_session(self):
        if self.session is None: raise ValueError('Najpierw wczytaj CSV.')
        return self.session

    def open_csv(self):
        chosen=filedialog.askopenfilename(parent=self,title='Otwórz CSV',initialdir=r'C:\Users\joszk\Desktop\Semestr 7\programowanie v\python-course\Projekt_2\data',filetypes=[('Pliki CSV','*.csv'),('Wszystkie pliki','*.*')])
        if chosen:self.load_path(Path(chosen))

    def open_example(self):
        self.load_path(Path(__file__).resolve().parent.parent/'data'/'california_housing_z_problemami.csv')

    def load_path(self,path:Path):
        try: loaded=DataSession.from_csv(path)
        except (OSError,ValueError,UnicodeError) as exc:
            self._err('Błąd importu CSV',exc);return False
        self.session=loaded;self.current_path=Path(path)
        self.outlier_reason.set('')
        self._clear_chart();self._refresh_all();self.status.set(f'Wczytano: {Path(path).name}')
        self.tabs.select(self.data_tab)
        return True

    def reset_data(self):
        try:
            s=self._require_session()
            if messagebox.askyesno('Reset danych','Przywrócić dane surowe?',parent=self):
                s.reset();self._after_operation('Przywrócono dane surowe.')
        except ValueError as exc:self._err('Reset danych',exc)

    def refresh_data_tab(self):
        if self.session is None:
            self.data_metrics.config(text='Brak danych');self._fill_tree(self.data_tree,[],[]);self._fill_tree(self.profile_tree,[],[]);return
        p=self.session.profile(self.source.get())
        self.data_metrics.config(text=f'Wiersze: {p["wiersze"]:,} | Kolumny: {p["kolumny"]} | Duplikaty: {p["duplikaty_pelne"]}')
        frame=self.session._source(self.source.get()).head(80)
        self._fill_tree(self.data_tree,list(map(str,frame.columns)),frame.itertuples(index=False,name=None))
        items=[]
        for col,row in p['kolumny'].iterrows():
            st=p['statystyki'].loc[col]
            items.append((col,row['typ'],row['braki'],row['braki_proc'],row['unikalne'],st.get('mean'),st.get('min'),st.get('max')))
        self._fill_tree(self.profile_tree,['Kolumna','Typ','Braki','Braki %','Unikalne','Średnia','Min','Maks'],items)

    def refresh_chart_options(self):
        kind=CHART_TYPES.get(self.chart_name.get(),'histogram')
        xs,ys=chart_columns(self.session,kind,self.chart_source.get()) if self.session else ([],[])
        self.x_box['values']=xs;self.y_box['values']=ys
        if self.x_column.get() not in xs:self.x_column.set(xs[0] if xs else '')
        if self.y_column.get() not in ys:self.y_column.set(ys[1] if len(ys)>1 and ys[0]==self.x_column.get() else (ys[0] if ys else ''))
        self.x_box.configure(state='readonly' if xs else 'disabled');self.y_box.configure(state='readonly' if ys else 'disabled')
        self._update_default_file_label()

    def _update_default_file_label(self,*_args):
        kind=CHART_TYPES.get(self.chart_name.get(),'histogram')
        try:
            name=automatic_name(kind,self.chart_source.get(),self.x_column.get(),self.y_column.get())
            shown=export_base(self.file_name.get(),kind,self.chart_source.get(),self.x_column.get(),self.y_column.get())
        except ValueError:
            name='—';shown='—'
        self.default_file_label.set(f'Nazwa automatyczna: {name}  |  Do zapisu: {shown}.png / .pdf')

    def _refresh_all(self):
        cols=list(self.session.current.columns) if self.session else []
        self.clean_box['values']=cols
        if self.clean_column.get() not in cols:self.clean_column.set(cols[0] if cols else '')
        self.refresh_chart_options();self.refresh_data_tab();self.refresh_report()
        self.summary.set(f'{self.current_path.name} • {len(self.session.current):,} wierszy • {self.session.current.shape[1]} kolumn' if self.session else 'Brak danych')

    def check_range(self):
        try:
            s=self._require_session();lo=parse_number(self.minimum.get(),'Minimum');hi=parse_number(self.maximum.get(),'Maksimum')
            self.operation_result.config(text=f'Wykryto {s.range_mask(self.clean_column.get(),lo,hi).sum()} naruszeń zakresu; dane bez zmian.')
        except (ValueError,TypeError) as exc:self._err('Błąd zakresu',exc)

    def check_iqr(self):
        try:
            s=self._require_session();f=parse_number(self.factor.get(),'Mnożnik IQR')
            col=self.clean_column.get();bounds=s.iqr_bounds(col,f)
            if bounds is None:
                info='IQR: brak wyznaczalnych progów (za mało danych lub zerowy IQR); dane bez zmian.'
            else:
                info=f'IQR (k={f:g}), progi [{bounds[0]:.6g}; {bounds[1]:.6g}]: wykryto {s.iqr_mask(col,f).sum()} odstających; dane bez zmian.'
            self.operation_result.config(text=info)
        except (ValueError,TypeError) as exc:self._err('Błąd IQR',exc)

    def apply_operation(self,kind):
        try:
            s=self._require_session();col=self.clean_column.get()
            if kind=='duplicates': count=s.drop_exact_duplicates()
            elif kind=='drop_missing':count=s.drop_missing()
            elif kind=='fill_missing':count=s.fill_missing(col,{'Mediana':'median','Średnia':'mean','Dominanta':'mode'}[self.missing_strategy.get()])
            elif kind=='range':
                a=parse_number(self.minimum.get(),'Minimum');b=parse_number(self.maximum.get(),'Maksimum')
                strat={'Oznacz':'mark','Zamień na brak':'nan','Przytnij':'clip'}[self.range_strategy.get()]
                if strat!='mark' and not messagebox.askyesno('Potwierdzenie','Zmienić wskazane wartości?',parent=self):return
                count=s.apply_range(col,a,b,strat)
            elif kind=='iqr':
                f=parse_number(self.factor.get(),'Mnożnik IQR')
                strat={'Oznacz':'mark','Przytnij':'clip','Usuń':'drop','Pozostaw':'keep'}[self.outlier_strategy.get()]
                bounds=s.iqr_bounds(col,f); detected=int(s.iqr_mask(col,f).sum())
                reason=self.outlier_reason.get().strip() or s.outlier_reason(strat)
                thresholds=f'[{bounds[0]:.6g}; {bounds[1]:.6g}]' if bounds is not None else 'niewyznaczalne'
                if not messagebox.askyesno('Potwierdzenie IQR',
                    f'Kolumna: {col}\nMnożnik IQR: {f:g}\nProgi: {thresholds}\nWykryte: {detected}\nStrategia: {self.outlier_strategy.get()}\nUzasadnienie: {reason}\n\nZastosować strategię?',parent=self):return
                count=s.handle_outliers(col,f,strat,reason=reason)
                self.outlier_reason.set('')
                self._after_operation(f'IQR: wykryto {detected}, rekordy objęte operacją: {count}; progi: {thresholds}.')
                return
            else:raise ValueError('Nieznana operacja.')
            self._after_operation(f'{kind}: liczba rekordów objętych operacją: {count}.')
        except (ValueError,KeyError,TypeError) as exc:self._err('Błąd czyszczenia',exc)

    def _after_operation(self,info):
        self._clear_chart();self._refresh_all();self.operation_result.config(text=info);self.status.set(info)

    def _ensure_canvas(self):
        if self.canvas is not None:return
        self.figure=Figure(figsize=(8,5),dpi=100,facecolor='white')
        self.chart_placeholder.pack_forget()
        self.canvas=FigureCanvasTkAgg(self.figure,master=self.chart_area)
        self.canvas.get_tk_widget().pack(side='top',fill='both',expand=True)
        self.toolbar=NavigationToolbar2Tk(self.canvas,self.chart_area,pack_toolbar=False)
        self.toolbar.update();self.toolbar.pack(side='bottom',fill='x')
        self.canvas.get_tk_widget().bind('<Configure>',self._schedule_resize,add='+')

    def _schedule_resize(self,_event=None):
        if not self._has_chart:return
        if self._plot_resize_job is not None:self.after_cancel(self._plot_resize_job)
        self._plot_resize_job=self.after(90,self._resize_layout)

    def _resize_layout(self):
        self._plot_resize_job=None
        if self.canvas is not None and self.figure is not None and self._has_chart:
            self.figure.tight_layout();self.canvas.draw_idle()

    def _clear_chart(self):
        self._has_chart=False
        if self._plot_resize_job is not None:self.after_cancel(self._plot_resize_job);self._plot_resize_job=None
        if self.figure is not None:self.figure.clear()
        if self.canvas is not None:
            self.canvas.draw_idle()
            if self.toolbar is not None:self.toolbar.update()
        else:self.chart_placeholder.pack(expand=True)

    def _parameters(self):
        session=self._require_session()
        kind=CHART_TYPES[self.chart_name.get()]
        source=self.chart_source.get()
        x=self.x_column.get() if kind!='correlation' else ''
        y=self.y_column.get() if kind=='scatter' else ''
        title=self.chart_title.get().strip()
        return session,kind,source,x,y,title

    def generate_chart(self):
        try:
            session,kind,source,x,y,title=self._parameters()
            self._ensure_canvas()
            draw_on_figure(self.figure,session,kind,x,y,source,title)
            self.toolbar.update();self.canvas.draw();self._has_chart=True
            self.status.set(f'Podgląd: {self.chart_name.get()} ({source}) — nie zapisano pliku.')
        except (ValueError,TypeError,KeyError,tk.TclError) as exc:self._err('Nie można wygenerować podglądu',exc)

    def save_chart(self,fmt):
        """Zapisuje NOWĄ, osobną figurę z aktualnych kontrolek, bez zmiany podglądu."""
        try:
            session,kind,source,x,y,title=self._parameters()
            name=export_base(self.file_name.get(),kind,source,x,y)
            initial=next_free_path(self.export_directory,name,fmt)
        except (ValueError,OSError) as exc:
            self._err('Niepoprawne parametry eksportu',exc);return
        # Dialog Windows „Zapisz jako” pokazuje WSZYSTKIE pliki (nie tylko
        # foldery/archiwa), a nazwa i typ pozostają edytowalne. W przypadku
        # zajętej nazwy dialog dostaje od razu wolną wersję z (1)/(2)...
        path=filedialog.asksaveasfilename(parent=self,title='Zapisz wykres',
            initialdir=str(self.export_directory),initialfile=initial.name,
            defaultextension='.'+fmt,
            filetypes=[(f'{fmt.upper()} — wszystkie pliki','*.*'),(fmt.upper(),f'*.{fmt}')])
        if not path:return
        requested=Path(path)
        try:
            # Generowanie dopiero po wyborze ścieżki; kliknięcie Anuluj jest tanie.
            # Wykres eksportowy nie wykorzystuje ani nie zmienia FigureCanvasTkAgg.
            fig=Figure(figsize=(9,6),dpi=110,facecolor='white')
            draw_on_figure(fig,session,kind,x,y,source,title)
            saved=save_unique(fig,requested,fmt)
        except (ValueError,OSError,TypeError) as exc:
            self._err('Błąd eksportu wykresu',exc);return
        self.export_directory=saved.parent
        self.status.set(f'Zapisano {fmt.upper()}: {saved}')

    def save_csv(self):
        try:s=self._require_session()
        except ValueError as exc:self._err('Brak danych',exc);return
        chosen=filedialog.asksaveasfilename(parent=self,initialfile='cleaned.csv',defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if not chosen:return
        try:s.export_csv(chosen)
        except (OSError,ValueError) as exc:self._err('Błąd zapisu CSV',exc);return
        self.status.set(f'Zapisano CSV: {chosen}')

    def save_report(self):
        try:s=self._require_session()
        except ValueError as exc:self._err('Brak danych',exc);return
        chosen=filedialog.askdirectory(parent=self,title='Wybierz katalog raportu')
        if not chosen:return
        try:s.export_report(chosen)
        except (OSError,ValueError) as exc:self._err('Błąd raportu',exc);return
        self.status.set(f'Zapisano raport: {chosen}')

    def refresh_report(self):
        logs=self.session.audit_log if self.session else []
        records=[(i+1,x.get('czas'),x.get('operacja'),x.get('rekordy_przed'),x.get('rekordy_po'),x.get('rekordy_dotkniete'),x.get('parametry')) for i,x in enumerate(logs)]
        self._fill_tree(self.report_tree,['Lp','Czas','Operacja','Przed','Po','Dotknięte','Parametry'],records)

    def _on_close(self):
        if self._plot_resize_job is not None:self.after_cancel(self._plot_resize_job)
        if self.canvas is not None:
            idle=getattr(self.canvas,'_idle_draw_id',None)
            if idle is not None:
                self.canvas.get_tk_widget().after_cancel(idle)
                self.canvas._idle_draw_id=None
        self.destroy()
