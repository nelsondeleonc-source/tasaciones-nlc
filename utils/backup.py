"""Respaldo automático: la propia app se respalda a GitHub cada cierto tiempo.

Se activa solo si existe la variable de entorno GITHUB_TOKEN (un Personal
Access Token de GitHub con permiso de escritura sobre el repo). Sin ese
token, el ciclo se omite en silencio — pensado para que correr localmente
sin configurar nada no truene ni haga ruido.
"""
import os
import json
import base64
import threading
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone

GITHUB_REPO = os.environ.get('GITHUB_REPO', 'nelsondeleonc-source/tasaciones-nlc')
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN', '')
BACKUP_INTERVAL_HOURS = float(os.environ.get('BACKUP_INTERVAL_HOURS', '4'))
MAX_BACKUPS = 60

API_BASE = f'https://api.github.com/repos/{GITHUB_REPO}/contents/respaldos'


def _gh_request(url, method='GET', body=None):
    req = urllib.request.Request(url, method=method)
    req.add_header('Authorization', f'token {GITHUB_TOKEN}')
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('User-Agent', 'tasaciones-nlc-backup')
    data = None
    if body is not None:
        data = json.dumps(body).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
    with urllib.request.urlopen(req, data=data, timeout=30) as resp:
        raw = resp.read()
        return json.loads(raw.decode('utf-8')) if raw else None


def _listar_respaldos():
    try:
        return _gh_request(API_BASE)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return []
        raise


def _limpiar_viejos(archivos):
    if not archivos:
        return
    ordenados = sorted(archivos, key=lambda f: f['name'])
    sobrantes = ordenados[:-MAX_BACKUPS] if len(ordenados) > MAX_BACKUPS else []
    for f in sobrantes:
        try:
            _gh_request(
                f"{API_BASE}/{f['name']}", method='DELETE',
                body={'message': f"Limpieza respaldo antiguo {f['name']}", 'sha': f['sha']}
            )
        except Exception as e:
            print(f'[backup] no se pudo borrar {f["name"]}: {e}')


def hacer_respaldo(casos_json_str):
    """Sube un respaldo con marca de tiempo. No hace nada si no hay token o si falla la red."""
    if not GITHUB_TOKEN:
        return False
    try:
        nombre = datetime.now(timezone.utc).strftime('respaldo-tasaciones-%Y-%m-%d-%H%M.json')
        contenido_b64 = base64.b64encode(casos_json_str.encode('utf-8')).decode('ascii')
        _gh_request(
            f'{API_BASE}/{nombre}', method='PUT',
            body={'message': f'Respaldo automático {nombre}', 'content': contenido_b64}
        )
        print(f'[backup] respaldo subido: {nombre}')
        _limpiar_viejos(_listar_respaldos())
        return True
    except Exception as e:
        print(f'[backup] falló el respaldo automático: {e}')
        return False


def iniciar_respaldo_periodico(export_json_fn):
    """Hilo en segundo plano: respalda de inmediato y luego cada BACKUP_INTERVAL_HOURS."""
    def loop():
        while True:
            try:
                hacer_respaldo(export_json_fn())
            except Exception as e:
                print(f'[backup] error en ciclo de respaldo: {e}')
            time.sleep(BACKUP_INTERVAL_HOURS * 3600)

    threading.Thread(target=loop, daemon=True).start()
