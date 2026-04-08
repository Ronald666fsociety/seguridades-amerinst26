import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="asistencia.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        # Tabla de personas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS personas (
                carnet TEXT PRIMARY KEY,
                nombre TEXT NOT NULL
            )
        ''')
        # Tabla de registros (biométrico)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS registros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_carnet TEXT,
                timestamp DATETIME,
                tipo TEXT,
                FOREIGN KEY (person_carnet) REFERENCES personas (carnet)
            )
        ''')
        self.conn.commit()

    def get_persona(self, carnet):
        cursor = self.conn.cursor()
        cursor.execute("SELECT nombre FROM personas WHERE carnet = ?", (carnet,))
        return cursor.fetchone()

    def add_persona(self, carnet, nombre):
        try:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO personas (carnet, nombre) VALUES (?, ?)", (carnet, nombre))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def add_registro(self, carnet, tipo):
        cursor = self.conn.cursor()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO registros (person_carnet, timestamp, tipo) VALUES (?, ?, ?)", 
                       (carnet, timestamp, tipo))
        self.conn.commit()
        return timestamp

    def get_last_registros(self, limit=15):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT p.nombre, r.person_carnet, r.timestamp, r.tipo 
            FROM registros r
            JOIN personas p ON r.person_carnet = p.carnet
            ORDER BY r.id DESC LIMIT ?
        ''', (limit,))
        return cursor.fetchall()

    def get_reporte_data(self, fecha_inicio, fecha_fin):
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT p.carnet, p.nombre, r.timestamp, r.tipo 
            FROM registros r
            JOIN personas p ON r.person_carnet = p.carnet
            WHERE r.timestamp BETWEEN ? AND ?
            ORDER BY r.timestamp ASC
        ''', (fecha_inicio + " 00:00:00", fecha_fin + " 23:59:59"))
        return cursor.fetchall()

    def get_stats_por_dia(self):
        cursor = self.conn.cursor()
        #strftime('%w', ...) returns 0-6 for Sunday-Saturday
        cursor.execute('''
            SELECT strftime('%w', timestamp) as dia, COUNT(*) 
            FROM registros 
            GROUP BY dia
        ''')
        return cursor.fetchall()
