import datetime
import sqlite3
import warnings

import sqliteTypes


def connect():
    sqliteTypes.register()
    db = sqlite3.connect(':memory:', detect_types=sqlite3.PARSE_DECLTYPES)
    db.execute('CREATE TABLE t (ts TIMESTAMP, d DATE)')
    return db


def test_round_trip_without_deprecation_warnings():
    values = [
        datetime.datetime(2026, 12, 8, 21, 54, 47),
        datetime.datetime(2026, 12, 8, 21, 54, 47, 123456),
        datetime.datetime(1999, 1, 1, 0, 0, 0, 1),
    ]
    db = connect()
    with warnings.catch_warnings():
        warnings.simplefilter('error', DeprecationWarning)
        for value in values:
            db.execute('DELETE FROM t')
            db.execute('INSERT INTO t VALUES (?, ?)', (value, value.date()))
            ts, d = db.execute('SELECT ts, d FROM t').fetchone()
            assert ts == value
            assert d == value.date()


def test_stored_text_format_is_unchanged():
    # Same text the deprecated default adapters wrote, so existing rows and
    # SQL that compares against them keep working.
    db = connect()
    db.execute('INSERT INTO t VALUES (?, ?)',
               (datetime.datetime(2026, 12, 8, 9, 5, 7, 250000),
                datetime.date(2026, 12, 8)))
    ts, d = db.execute('SELECT CAST(ts AS TEXT), CAST(d AS TEXT) FROM t').fetchone()
    assert ts == '2026-12-08 09:05:07.250000'
    assert d == '2026-12-08'


def test_reads_existing_text_formats():
    assert sqliteTypes.convertTimestamp(b'2026-12-08 09:05:07') == \
        datetime.datetime(2026, 12, 8, 9, 5, 7)
    # SQLite's own datetime('now') and short fractions, as stored by SQL.
    assert sqliteTypes.convertTimestamp(b'2026-12-08 09:05:07.5') == \
        datetime.datetime(2026, 12, 8, 9, 5, 7, 500000)
