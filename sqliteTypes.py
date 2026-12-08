"""Explicit date/time conversion between Python and SQLite.

Python 3.12 deprecated the sqlite3 module's built-in adapters and
converters for dates and timestamps, which this app relies on through
detect_types=sqlite3.PARSE_DECLTYPES (the TIMESTAMP columns). Using them
now raises a DeprecationWarning, and a future Python will remove them.

These are exact copies of the built-in functions from CPython 3.13
(Lib/sqlite3/dbapi2.py) without the warnings, so values are written and
read back exactly as before. Registering them replaces the deprecated
defaults for the whole process; it only has to happen once, before any
connection is used.
"""
import datetime
import sqlite3


def adaptDate(val):
    return val.isoformat()


def adaptDatetime(val):
    return val.isoformat(" ")


def convertDate(val):
    return datetime.date(*map(int, val.split(b"-")))


def convertTimestamp(val):
    datepart, timepart = val.split(b" ")
    year, month, day = map(int, datepart.split(b"-"))
    timepart_full = timepart.split(b".")
    hours, minutes, seconds = map(int, timepart_full[0].split(b":"))
    if len(timepart_full) == 2:
        microseconds = int('{:0<6.6}'.format(timepart_full[1].decode()))
    else:
        microseconds = 0
    return datetime.datetime(year, month, day, hours, minutes, seconds,
                             microseconds)


def register():
    sqlite3.register_adapter(datetime.date, adaptDate)
    sqlite3.register_adapter(datetime.datetime, adaptDatetime)
    sqlite3.register_converter("date", convertDate)
    sqlite3.register_converter("timestamp", convertTimestamp)
