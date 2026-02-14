import sqlite3

conn = sqlite3.connect("datos.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT,
    mensaje TEXT,
    ultima_letra TEXT,
    contador INTEGER,
    fecha TEXT
)
""")

conn.commit()
conn.close()
