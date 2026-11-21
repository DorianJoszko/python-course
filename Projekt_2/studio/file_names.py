"""Schemat nazw i bezkolizyjny, atomowy eksport wykresów."""
from __future__ import annotations
import os
import re
from pathlib import Path
from matplotlib.figure import Figure

_RESERVED = {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))}


def clean_filename(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', name.strip()).rstrip(' .')
    if not cleaned or cleaned in {'.','..'}:
        raise ValueError('Nazwa pliku nie może być pusta.')
    if cleaned.split('.')[0].upper() in _RESERVED:
        cleaned = '_' + cleaned
    return cleaned[:150].rstrip(' .')


def automatic_name(kind: str, source: str, x: str='', y: str='') -> str:
    kinds = {'histogram':'histogram','scatter':'scatter','box':'box','bar':'bar','correlation':'korelacja'}
    if kind not in kinds or source not in {'raw','current'}:
        raise ValueError('Nieobsługiwane parametry nazwy wykresu.')
    parts = [kinds[kind], source]
    if kind != 'correlation':
        if not x: raise ValueError('Brak kolumny X.')
        parts.append(clean_filename(x))
    if kind == 'scatter':
        if not y: raise ValueError('Brak kolumny Y.')
        parts.append(clean_filename(y))
    return '-'.join(parts)


def export_base(custom: str, kind: str, source: str, x: str='', y: str='') -> str:
    custom = (custom or '').strip()
    if not custom:
        return automatic_name(kind, source, x, y)
    if custom.lower().endswith(('.png','.pdf')):
        custom = custom.rsplit('.', 1)[0]
    return clean_filename(custom)


def next_free_path(directory: str | Path, basename: str, fmt: str) -> Path:
    directory = Path(directory)
    base = clean_filename(basename)
    fmt = fmt.lower().lstrip('.')
    if fmt not in {'png','pdf'}: raise ValueError('Dostępne formaty: PNG i PDF.')
    index = 0
    while True:
        name = f'{base}{f"({index})" if index else ""}.{fmt}'
        candidate = directory / name
        if not candidate.exists(): return candidate
        index += 1


def save_unique(fig: Figure, chosen_path: str | Path, fmt: str) -> Path:
    """Zapis ekskluzywny: wybrana nazwa lub następna wolna (1), (2)..."""
    fmt = fmt.lower()
    if fmt not in ('png', 'pdf'): raise ValueError('Nieobsługiwany format.')
    chosen = Path(chosen_path)
    if not chosen.parent.is_dir(): raise FileNotFoundError(f'Brak katalogu: {chosen.parent}')
    stem = chosen.stem if chosen.suffix.lower() in ('.png','.pdf') else chosen.name
    stem = clean_filename(stem)
    # Gdy użytkownik ręcznie wskaże zajęte name(1).png, zwiększaj licznik
    # w tej samej rodzinie, bez produkowania name(1)(1).png.
    numbered = re.fullmatch(r'(.+?)\((\d+)\)', stem)
    family = numbered.group(1) if numbered else stem
    target = chosen.parent / (stem + '.' + fmt)
    if target.exists():
        target = next_free_path(chosen.parent, family, fmt)
    while True:
        try:
            with target.open('xb') as handle:
                try:
                    fig.savefig(handle, format=fmt, dpi=160, bbox_inches='tight')
                    handle.flush()
                    os.fsync(handle.fileno())
                except BaseException:
                    handle.close()
                    target.unlink(missing_ok=True)
                    raise
            return target
        except FileExistsError:
            target = next_free_path(chosen.parent, family, fmt)
