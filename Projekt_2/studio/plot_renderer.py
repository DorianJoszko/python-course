"""Wszystkie wykresy rysowane na jednym obiekcie Figure (podgląd GUI)."""
from __future__ import annotations
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure
from .plots import correlation_table
from .session import DataSession


def draw_on_figure(fig: Figure, session: DataSession, kind: str,
                   x: str='', y: str='', source: str='current', title: str='') -> Figure:
    df = session._source(source)
    if kind not in ('histogram','scatter','box','bar','correlation'):
        raise ValueError('Nieznany typ wykresu.')
    if kind == 'correlation':
        corr = correlation_table(session,source)
    else:
        if not x or x not in df: raise ValueError('Niepoprawna kolumna X.')
        if kind == 'scatter' and (not y or y not in df):
            raise ValueError('Dla wykresu punktowego wymagana jest kolumna Y.')
        if kind in ('histogram','scatter','box'):
            for col in ([x,y] if kind=='scatter' else [x]):
                if not pd.api.types.is_numeric_dtype(df[col]) or df[col].dropna().nunique()<2:
                    raise ValueError(f'Kolumna {col} musi być liczbowa i niestała.')
        if kind == 'bar' and df[x].dropna().empty:
            raise ValueError('Kolumna kategorii nie ma danych.')
        if kind == 'scatter' and df[[x,y]].dropna().empty:
            raise ValueError('Brak kompletnych par X/Y.')
    fig.clear() # wszystkie stare osie, w tym colorbar heatmapy
    ax=fig.add_subplot(111)
    if kind=='correlation':
        sns.heatmap(corr,annot=True,fmt='.2f',cmap='coolwarm',center=0,vmin=-1,vmax=1,ax=ax)
        ax.set_title(title or f'Korelacje Pearsona ({source}) — nie oznaczają przyczynowości')
        ax.tick_params(axis='x',labelrotation=90)
    elif kind=='histogram':
        sns.histplot(df[x].dropna(),bins=30,ax=ax,color='#2563eb')
        ax.set(xlabel=x,ylabel='Liczba rekordów')
    elif kind=='scatter':
        sns.scatterplot(data=df[[x,y]].dropna(),x=x,y=y,ax=ax,s=15,alpha=.45)
    elif kind=='box':
        sns.boxplot(y=df[x],ax=ax,color='#93c5fd')
        ax.set(xlabel='Rozkład wartości',ylabel=x)
    else:
        counts=df[x].dropna().astype(str).value_counts().head(15)
        sns.barplot(x=counts.index,y=counts.values,ax=ax,color='#2563eb')
        ax.set(xlabel=x,ylabel='Liczba rekordów')
        ax.tick_params(axis='x',rotation=35)
    if kind!='correlation':
        ax.set_title(title or f'{kind.capitalize()}: {x}' + (f' vs {y}' if y else '') + f' ({source})')
        ax.grid(axis='y',alpha=.18)
    fig.tight_layout()
    return fig
