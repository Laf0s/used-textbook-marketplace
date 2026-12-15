"""The Database container of Used Textbook Marketplace: one SQLite file.

The tables match the ERD of docs/2-structure — same names, same keys, same constraints.
"""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
  id     INTEGER PRIMARY KEY,
  name   TEXT NOT NULL,
  email  TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS textbooks (
  id      INTEGER PRIMARY KEY,
  title   TEXT NOT NULL,
  author  TEXT NOT NULL,
  isbn    TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS courses (
  id    INTEGER PRIMARY KEY,
  code  TEXT NOT NULL UNIQUE,
  name  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS textbook_courses (
  textbook_id  INTEGER NOT NULL REFERENCES textbooks (id),
  course_id    INTEGER NOT NULL REFERENCES courses (id),
  PRIMARY KEY (textbook_id, course_id)
);

CREATE TABLE IF NOT EXISTS listings (
  id           INTEGER PRIMARY KEY,
  seller_id    INTEGER NOT NULL REFERENCES students (id),
  buyer_id     INTEGER REFERENCES students (id),
  textbook_id  INTEGER NOT NULL REFERENCES textbooks (id),
  condition    TEXT NOT NULL,
  price        REAL NOT NULL CHECK (price > 0),
  created_at   TEXT NOT NULL,
  status       TEXT NOT NULL CHECK (status IN ('Available', 'Reserved', 'Sold', 'Cancelled', 'Expired')),
  CHECK (buyer_id IS NULL OR buyer_id != seller_id)
);

CREATE TABLE IF NOT EXISTS payments (
  id          INTEGER PRIMARY KEY,
  listing_id  INTEGER NOT NULL UNIQUE REFERENCES listings (id),
  amount      REAL NOT NULL CHECK (amount > 0),
  paid_at     TEXT NOT NULL,
  refunded    INTEGER NOT NULL DEFAULT 0 CHECK (refunded IN (0, 1))
);
"""

DEMO_DATA = """
INSERT INTO students (id, name, email) VALUES
  (1, 'Olena Kovalenko', 'olena.kovalenko@uni.example'),
  (2, 'Taras Melnyk',    'taras.melnyk@uni.example'),
  (3, 'Daryna Bondar',   'daryna.bondar@uni.example');

INSERT INTO courses (id, code, name) VALUES
  (1, 'CS-201', 'Algorithms and Data Structures'),
  (2, 'CS-301', 'Database Systems'),
  (3, 'SE-305', 'Software Modeling and Analysis');

INSERT INTO textbooks (id, title, author, isbn) VALUES
  (1, 'Introduction to Algorithms', 'Cormen, Leiserson, Rivest, Stein', '978-0262046305'),
  (2, 'Database System Concepts',   'Silberschatz, Korth, Sudarshan',   '978-0078022159'),
  (3, 'UML Distilled',              'Martin Fowler',                    '978-0321193681');

INSERT INTO textbook_courses (textbook_id, course_id) VALUES
  (1, 1),
  (2, 2),
  (3, 3),
  (2, 3);

INSERT INTO listings (id, seller_id, buyer_id, textbook_id, condition, price, created_at, status) VALUES
  (1, 1, NULL, 1, 'Good',      35.00, '2026-12-01T10:00:00+00:00', 'Available'),
  (2, 1, NULL, 2, 'Like New',  42.50, '2026-12-02T12:00:00+00:00', 'Available'),
  (3, 2, NULL, 3, 'Fair',      18.00, '2026-12-03T09:30:00+00:00', 'Available');
"""


def connect(path="marketplace.db", demo_data=False):
    """Opens the SQLite database, creates tables if missing, and optionally loads demo data."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    if demo_data and db.execute("SELECT COUNT(*) FROM listings").fetchone()[0] == 0:
        db.executescript(DEMO_DATA)
    return db
