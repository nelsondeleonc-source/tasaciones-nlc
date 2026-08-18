import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "tasaciones.db"

def init_db():
    """Initialize database with schema"""
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS casos (
        id TEXT PRIMARY KEY,
        cliente TEXT NOT NULL,
        ref TEXT,
        coordenadas TEXT,
        star BOOLEAN DEFAULT 0,
        tipo TEXT DEFAULT 'Hipotecario',
        fecha TEXT,
        pasos_anexos BOOLEAN DEFAULT 0,
        pasos_informe BOOLEAN DEFAULT 0,
        pasos_revision BOOLEAN DEFAULT 0,
        pago_monto REAL DEFAULT 0,
        pago_adelanto REAL DEFAULT 0,
        pago_pagado BOOLEAN DEFAULT 0,
        creado TEXT NOT NULL,
        cerrado TEXT
    )''')

    conn.commit()
    conn.close()

def get_conn():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def dict_from_row(row):
    """Convert sqlite3.Row to dict"""
    if row is None:
        return None
    return dict(row)

def get_all_casos():
    """Get all cases from DB"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT * FROM casos ORDER BY creado DESC')
    casos = [dict_from_row(row) for row in c.fetchall()]
    conn.close()
    return casos

def get_caso(caso_id):
    """Get single case by ID"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('SELECT * FROM casos WHERE id = ?', (caso_id,))
    caso = dict_from_row(c.fetchone())
    conn.close()
    return caso

def insert_caso(caso_dict):
    """Insert a new case"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('''INSERT INTO casos
        (id, cliente, ref, coordenadas, star, tipo, fecha, pasos_anexos, pasos_informe, pasos_revision,
         pago_monto, pago_adelanto, pago_pagado, creado, cerrado)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (caso_dict['id'], caso_dict['cliente'], caso_dict['ref'], caso_dict.get('coordenadas') or '',
         caso_dict['star'], caso_dict['tipo'], caso_dict.get('fecha') or '',
         caso_dict['pasos']['anexos'], caso_dict['pasos']['informe'], caso_dict['pasos']['revision'],
         caso_dict['pago']['monto'], caso_dict['pago']['adelanto'], caso_dict['pago']['pagado'],
         caso_dict['creado'], caso_dict['cerrado']))
    conn.commit()
    conn.close()

def update_caso(caso_id, updates):
    """Update case fields"""
    conn = get_conn()
    c = conn.cursor()

    # Map updates to DB columns
    mappings = {
        'cliente': 'cliente',
        'ref': 'ref',
        'star': 'star',
        'tipo': 'tipo',
        'fecha': 'fecha',
        'pasos.anexos': 'pasos_anexos',
        'pasos.informe': 'pasos_informe',
        'pasos.revision': 'pasos_revision',
        'pago.monto': 'pago_monto',
        'pago.adelanto': 'pago_adelanto',
        'pago.pagado': 'pago_pagado',
        'cerrado': 'cerrado'
    }

    for key, val in updates.items():
        if key in mappings:
            col = mappings[key]
            c.execute(f'UPDATE casos SET {col} = ? WHERE id = ?', (val, caso_id))

    conn.commit()
    conn.close()

def delete_caso(caso_id):
    """Delete a case"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM casos WHERE id = ?', (caso_id,))
    conn.commit()
    conn.close()

def delete_all_casos():
    """Delete all cases (be careful!)"""
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM casos')
    conn.commit()
    conn.close()
