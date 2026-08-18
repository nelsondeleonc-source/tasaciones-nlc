from datetime import datetime
import time

def new_caso(cliente, ref="", coordenadas="", star=False):
    """Create a new case dict"""
    caso_id = datetime.now().strftime("%Y%m%d%H%M%S") + str(int(time.time() * 1000) % 10000).zfill(4)
    return {
        'id': caso_id,
        'cliente': cliente,
        'ref': ref or "",
        'coordenadas': coordenadas or "",
        'star': star,
        'pasos': {'anexos': False, 'informe': False, 'revision': False},
        'pago': {'monto': 0, 'adelanto': 0, 'pagado': False},
        'tipo': 'Hipotecario',
        'fecha': '',
        'creado': datetime.now().isoformat(),
        'cerrado': None
    }

def caso_from_db_row(row):
    """Convert DB row dict to case model"""
    if not row:
        return None
    return {
        'id': row['id'],
        'cliente': row['cliente'],
        'ref': row['ref'],
        'coordenadas': row['coordenadas'] or "",
        'star': bool(row['star']),
        'pasos': {
            'anexos': bool(row['pasos_anexos']),
            'informe': bool(row['pasos_informe']),
            'revision': bool(row['pasos_revision'])
        },
        'pago': {
            'monto': row['pago_monto'],
            'adelanto': row['pago_adelanto'],
            'pagado': bool(row['pago_pagado'])
        },
        'tipo': row['tipo'],
        'fecha': row['fecha'],
        'creado': row['creado'],
        'cerrado': row['cerrado']
    }

def hechos(caso):
    """Count completed steps"""
    pasos = ['anexos', 'informe', 'revision']
    return sum(1 for p in pasos if caso['pasos'][p])

def is_cerrado(caso):
    """Check if case is closed (all 3 steps done)"""
    return hechos(caso) == 3

def format_money(num):
    """Format number as money (es-DO locale)"""
    if not num or num == 0:
        return "0.00"
    return f"{num:,.2f}".replace(',', '_').replace('.', ',').replace('_', '.')

def fecha_corta(iso_str):
    """Convert ISO date to short format (DD/MMM/YYYY)"""
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str)
        months_es = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
        return f"{dt.day:02d}/{months_es[dt.month-1]}/{dt.year}"
    except:
        return iso_str
