# database.py - VERSIÓN CORREGIDA
import sqlite3
import pandas as pd
from datetime import datetime

class Database:
    def __init__(self, db_name="data/partidas.db"):
        """Inicializa la conexión a la base de datos"""
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        """Crea las tablas si no existen"""
        # Tabla Partidas - EloPartida ahora es VARCHAR
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Partidas (
                idPartida INTEGER PRIMARY KEY AUTOINCREMENT,
                TiempoPartida INTEGER,
                FechaPartida DATETIME DEFAULT CURRENT_TIMESTAMP,
                EloPartida VARCHAR(20),  -- CAMBIADO: VARCHAR en lugar de INTEGER
                GanadorPartida VARCHAR(10)
            )
        ''')
        
        # Tabla Jugadores - EloActual también VARCHAR
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS Jugadores (
                idJugador INTEGER PRIMARY KEY AUTOINCREMENT,
                Nombre VARCHAR(100) NOT NULL UNIQUE,
                EloActual VARCHAR(20)  -- NUEVO: para seguir el elo actual del jugador
            )
        ''')
        
        # Tabla PartidaJugadores - Elo ahora VARCHAR
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS PartidaJugadores (
                idPartida INTEGER,
                idJugador INTEGER,
                Elo VARCHAR(20),  -- CAMBIADO: VARCHAR en lugar de INTEGER
                Rol VARCHAR(20),
                Campeón VARCHAR(50),
                Equipo VARCHAR(10),
                Asesinatos INTEGER DEFAULT 0,
                Muertes INTEGER DEFAULT 0,
                Asistencias INTEGER DEFAULT 0,
                Runas VARCHAR(100),
                Notas TEXT,  -- ✅ Ya existe para notas del matchup
                PRIMARY KEY (idPartida, idJugador),
                FOREIGN KEY (idPartida) REFERENCES Partidas(idPartida),
                FOREIGN KEY (idJugador) REFERENCES Jugadores(idJugador)
            )
        ''')
        
        self.conn.commit()
        print("✅ Tablas creadas y verificadas")
    
    def insertar_partida(self, tiempo, elo_promedio, ganador):
        """Inserta una nueva partida"""
        self.cursor.execute('''
            INSERT INTO Partidas (TiempoPartida, EloPartida, GanadorPartida)
            VALUES (?, ?, ?)
        ''', (tiempo, elo_promedio, ganador))  # elo_promedio ya es string
        self.conn.commit()
        return self.cursor.lastrowid
    
    def insertar_jugador(self, nombre, elo=None):
        """Inserta un nuevo jugador si no existe"""
        try:
            if elo:
                self.cursor.execute('''
                    INSERT OR IGNORE INTO Jugadores (Nombre, EloActual) VALUES (?, ?)
                ''', (nombre, elo))
            else:
                self.cursor.execute('''
                    INSERT OR IGNORE INTO Jugadores (Nombre) VALUES (?)
                ''', (nombre,))
            
            self.conn.commit()
            
            # Obtener el ID del jugador
            self.cursor.execute('SELECT idJugador FROM Jugadores WHERE Nombre = ?', (nombre,))
            result = self.cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            print(f"Error insertando jugador: {e}")
            return None
    
    def insertar_jugador_partida(self, datos_jugador):
        """Inserta un jugador en una partida"""
        self.cursor.execute('''
            INSERT INTO PartidaJugadores 
            (idPartida, idJugador, Elo, Rol, Campeón, Equipo, Asesinatos, Muertes, Asistencias, Runas, Notas)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', datos_jugador)
        self.conn.commit()
    
    def obtener_jugadores(self):
        """Obtiene lista de todos los jugadores"""
        self.cursor.execute("SELECT idJugador, Nombre FROM Jugadores ORDER BY Nombre")
        return self.cursor.fetchall()
    
    def obtener_partidas_recientes(self, limite=10):
        """Obtiene las partidas más recientes"""
        query = '''
            SELECT idPartida, FechaPartida, TiempoPartida, GanadorPartida 
            FROM Partidas 
            ORDER BY FechaPartida DESC 
            LIMIT ?
        '''
        self.cursor.execute(query, (limite,))
        return self.cursor.fetchall()
    
    def obtener_matchups(self, campeon1=None, campeon2=None):
        """Consulta estadísticas de matchups"""
        query = '''
            SELECT 
                pj1.Campeón AS Campeón1,
                pj2.Campeón AS Campeón2,
                pj1.Rol,
                COUNT(*) AS Enfrentamientos,
                AVG(pj1.Asesinatos) AS AvgKills_C1,
                AVG(pj1.Muertes) AS AvgDeaths_C1,
                AVG(pj1.Asistencias) AS AvgAssists_C1
            FROM PartidaJugadores pj1
            JOIN PartidaJugadores pj2 ON pj1.idPartida = pj2.idPartida
            WHERE pj1.idJugador != pj2.idJugador
              AND pj1.Rol = pj2.Rol
        '''
        
        params = []
        if campeon1 and campeon2:
            query += " AND ((pj1.Campeón = ? AND pj2.Campeón = ?) OR (pj1.Campeón = ? AND pj2.Campeón = ?))"
            params = [campeon1, campeon2, campeon2, campeon1]
        
        query += " GROUP BY pj1.Campeón, pj2.Campeón, pj1.Rol"
        
        self.cursor.execute(query, params)
        columns = ['Campeón1', 'Campeón2', 'Rol', 'Enfrentamientos', 'AvgKills_C1', 'AvgDeaths_C1', 'AvgAssists_C1']
        data = self.cursor.fetchall()
        
        if data:
            return pd.DataFrame(data, columns=columns)
        else:
            return pd.DataFrame(columns=columns)
    
    def close(self):
        """Cierra la conexión"""
        self.conn.close()