"""Shared daily validation. Only load explicitly selected, external daily counts."""
import csv
from pathlib import Path

import numpy as np
import pandas as pd

from prepare_daily import prepare, REQUIRED_HEALTH, REQUIRED_MSG
from instagram_daily_pipeline import FILES

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'Health': ('dsa210_health_daily_private.csv', REQUIRED_HEALTH),
    'WhatsApp': ('whatsapp_daily_activity_anonymized.csv', REQUIRED_MSG),
    'Instagram': ('instagram_daily_PRIVATE.csv', {'date', *FILES}),
}


class InputError(ValueError):
    """Messages contain only fixed source names, field names and validation rules."""


def load_private(directory):
    """Never discover files by glob, current directory or a fallback setting."""
    try:
        folder = Path(directory).expanduser()
        if not folder.is_absolute():
            raise InputError('Choose an absolute directory outside Git.')
        folder = folder.resolve(strict=True)
        if not folder.is_dir() or any(p == ROOT or (p / '.git').exists()
                                      for p in (folder, *folder.parents)):
            raise InputError('Choose a directory outside Git.')
    except (OSError, RuntimeError, TypeError, ValueError):
        raise InputError('Choose an existing absolute directory outside Git.') from None

    frames = []
    for source, (name, columns) in SOURCES.items():
        path = folder / name
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
                raise InputError(f'{source}: expected a regular, unlinked CSV file.')
            with path.open(encoding='utf-8-sig', newline='') as stream:
                reader = csv.reader(stream, strict=True)
                header = next(reader, [])
                if len(header) != len(columns) or set(header) != columns:
                    raise InputError(f'{source}: check required, extra or duplicate columns.')
                rows = []
                for row in reader:
                    if len(row) != len(header):
                        raise InputError(f'{source}: malformed CSV row.')
                    rows.append([v.strip() or np.nan for v in row])
                frames.append(pd.DataFrame(rows, columns=header))
        except (OSError, csv.Error, UnicodeError):
            raise InputError(f'{source}: unable to read UTF-8 CSV.') from None
    return frames


def checked(frame, source):
    required = SOURCES[source][1]
    if frame.empty or not frame.columns.is_unique or set(frame) != required:
        raise InputError(f'{source}: check schema and supply at least one daily row.')
    x = frame.copy()
    for col in sorted(required):
        if col in ('date', 'cycle_start_date'):
            if not pd.api.types.is_datetime64_any_dtype(x[col]):
                if not x[col].dropna().astype(str).str.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}').all():
                    raise InputError(f'{source}: expected YYYY-MM-DD in {col}.')
            parsed = pd.to_datetime(x[col], format='%Y-%m-%d', errors='coerce')
            if (parsed.isna() & x[col].notna()).any() or parsed.dt.tz is not None or (
                    parsed.dropna() != parsed.dropna().dt.normalize()).any():
                raise InputError(f'{source}: invalid calendar date in {col}.')
            x[col] = parsed
        else:
            values = pd.to_numeric(x[col], errors='coerce')
            observed = values.dropna()
            if ((values.isna() & x[col].notna()).any() or
                    not (np.isfinite(observed) & (observed >= 0) & (observed % 1 == 0)).all()):
                raise InputError(f'{source}: expected nonnegative whole numbers in {col}.')
            x[col] = values
    if x.date.isna().any() or x.date.duplicated().any():
        raise InputError(f'{source}: missing or duplicate daily date.')
    return x.sort_values('date')


def _calendars(health, chat, instagram, *, require_overlap=True):
    h = checked(health, 'Health')
    w = checked(chat, 'WhatsApp')
    g = checked(instagram, 'Instagram')
    if not h.is_partial_day.isin([0, 1]).all() or not h.period_flow_recorded.dropna().isin([0, 1]).all():
        raise InputError('Health: expected binary flags and complete partial-day status.')
    elapsed = (h.date - h.cycle_start_date).dt.days + 1
    if (elapsed.lt(1).any() or h.cycle_day.lt(1).any() or
            (elapsed.notna() & h.cycle_day.notna() & elapsed.ne(h.cycle_day)).any() or
            not h.cycle_start_date.dropna().is_monotonic_increasing):
        raise InputError('Health: inconsistent onset or cycle day.')
    daily = prepare(h, w).merge(g, on='date', how='left', validate='one_to_one')
    if daily.empty:
        raise InputError('Health: no completed days.')
    audit = {'Health calendar gaps': (h.date.max() - h.date.min()).days + 1 - len(h),
             'Partial days excluded': h.is_partial_day.sum(), 'Retained days': len(daily)}
    for source, table in [('WhatsApp', w), ('Instagram', g)]:
        matches = daily.date.isin(table.date).sum()
        if require_overlap and not matches:
            raise InputError(f'{source}: no dates overlap completed Health days.')
        audit[source + ' absent dates'] = len(daily) - matches
        audit[source + ' rows outside retained dates'] = len(table) - matches
    # Part II uses digital coverage only, excluding explicitly incomplete days.
    digital = w.merge(g, on='date', how='inner', validate='one_to_one')
    partial = h.loc[h.is_partial_day.eq(1), 'date']
    digital = digital.loc[~digital.date.isin(partial)].sort_values('date').reset_index(drop=True)
    audit['WhatsApp and Instagram shared dates'] = len(digital)
    audit['Shared dates on completed Health calendar'] = digital.date.isin(daily.date).sum()
    return daily, pd.Series(audit, name='Days'), digital


def assemble(health, chat, instagram):
    return _calendars(health, chat, instagram)[:2]


def private_daily(directory):
    return private_calendars(directory, require_overlap=True)[:2]


def private_calendars(directory, *, require_overlap=False):
    """Only legacy Health-aligned callers require overlap with each source."""
    try:
        return _calendars(*load_private(directory), require_overlap=require_overlap)
    except InputError:
        raise
    except Exception:
        # Never propagate a library traceback containing input values to a notebook.
        raise InputError('Check daily CSV formats and calendar alignment.') from None
