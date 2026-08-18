# Control de Tasaciones · NLC

Aplicación Flask local para gestionar expedientes de tasaciones inmobiliarias con exportación a Word, CSV y JSON.

## Características

- ✅ Tabla interactiva con casos de tasaciones
- ✅ 3 fases obligatorias: Anexos → Informe → Revisión
- ✅ Registro de pagos (monto, adelanto, saldo pendiente)
- ✅ Exportar a Word (.docx) con formato NLC
- ✅ Exportar a CSV/TSV para Excel/Sheets
- ✅ Respaldo JSON para sincronizar PC ↔ celular
- ✅ Búsqueda y filtros en tiempo real
- ✅ Persistencia local en SQLite

## Instalación

### 1. Requisitos
- Python 3.7+
- pip

### 2. Instalar dependencias
```bash
cd tasaciones-nlc-APP
pip install -r requirements.txt
```

### 3. Ejecutar la app
```bash
python app.py
```

La app abrirá en: **http://localhost:5000**

## Uso

### Agregar un caso
1. Escribe el cliente (nombre)
2. Escribe la ubicación/referencia
3. Haz clic en "Agregar caso"

### Marcar fases
- ☑ Anexos → ☑ Informe → ☑ Revisión
- Cuando completes las 3, el caso se tacha y pasa a "Completado"

### Registrar pagos
- Monto a cobrar
- Adelanto recibido
- El pendiente se calcula automático
- Marca "Pagado" cuando llega el saldo final

### Exportar
- **Exportar a Word** → Descarga `.docx` listo para abrir en Word/Google Docs
- **Descargar CSV** → Para Excel, Google Sheets, etc.
- **Exportar copia** → JSON para sincronizar otro equipo
- **Importar** → Carga JSON de otro equipo

## API REST

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/api/casos` | Obtiene todos los casos |
| POST | `/api/casos` | Crea nuevo caso |
| GET | `/api/casos/<id>` | Obtiene un caso |
| PATCH | `/api/casos/<id>` | Actualiza un caso |
| DELETE | `/api/casos/<id>` | Elimina un caso |
| POST | `/api/export/word` | Exporta a Word |
| POST | `/api/export/csv` | Exporta a CSV |
| POST | `/api/export/json` | Exporta a JSON |
| POST | `/api/import/json` | Importa desde JSON |
| POST | `/api/delete-completed` | Borra casos completados |
| POST | `/api/clear-all` | Borra todos los casos |

## Estructura

```
tasaciones-nlc-APP/
├── app.py                 # Flask server + rutas
├── tasaciones.db          # Base de datos (se crea automático)
├── requirements.txt       # Dependencias
├── README.md             # Este archivo
├── templates/
│   └── index.html        # UI completa (HTML + CSS + JS)
└── utils/
    ├── db.py             # Capa de base de datos
    ├── models.py         # Modelos y funciones de utilidad
    └── export.py         # Exportación (Word, CSV, JSON)
```

## Almacenamiento

- **Local:** Todos los datos se guardan en `tasaciones.db` (SQLite) en tu computadora
- **Sincronización:** Usa JSON export/import para sincronizar entre múltiples dispositivos
- **Respaldo:** Periódicamente exporta JSON para tener un respaldo seguro

## Personalizaciones

### Cambiar puerto
Edita `app.py` línea 206:
```python
app.run(debug=True, port=5001)  # Cambiar 5000 por otro puerto
```

### Colores NLC
Los colores están definidos en `utils/export.py`:
- Navy: `#1F3864` (encabezados)
- Lima: `#B4D334` (botones, totales)
- Ground: `#F1F2EC` (filas alternadas)

## Nota técnica

Esta es una app de desarrollo. Para uso en producción, considera usar un servidor WSGI como Gunicorn o Waitress.

## Autor
Generada con Claude AI basada en la estructura de Control de Tasaciones · NLC v2.0 (artifact)
