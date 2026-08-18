"""
Control de Tasaciones · NLC
Flask app for managing appraisal cases
"""
from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
import json
from io import BytesIO

from utils import db, models, export, backup

app = Flask(__name__, template_folder='templates', static_folder='static')

# Initialize DB on startup
db.init_db()


def _casos_actuales_json():
    casos = [models.caso_from_db_row(row) for row in db.get_all_casos()]
    return export.export_json(casos)


backup.iniciar_respaldo_periodico(_casos_actuales_json)

@app.route('/')
def index():
    """Serve main HTML"""
    return render_template('index.html')

@app.route('/api/casos', methods=['GET'])
def get_casos():
    """Get all cases"""
    casos = db.get_all_casos()
    result = []
    for row in casos:
        caso = models.caso_from_db_row(row)
        if caso:
            result.append(caso)
    return jsonify(result)

@app.route('/api/casos', methods=['POST'])
def create_caso():
    """Create new case"""
    data = request.json or {}
    cliente = (data.get('cliente') or '').strip()
    if not cliente:
        return jsonify({'error': 'Cliente is required'}), 400

    caso = models.new_caso(cliente, data.get('ref', ''), data.get('coordenadas', ''))
    db.insert_caso(caso)
    return jsonify(caso), 201

@app.route('/api/casos/<caso_id>', methods=['GET'])
def get_caso(caso_id):
    """Get single case"""
    row = db.get_caso(caso_id)
    if not row:
        return jsonify({'error': 'Not found'}), 404
    caso = models.caso_from_db_row(row)
    return jsonify(caso)

@app.route('/api/casos/<caso_id>', methods=['PATCH'])
def update_caso(caso_id):
    """Update case"""
    row = db.get_caso(caso_id)
    if not row:
        return jsonify({'error': 'Not found'}), 404

    data = request.json
    updates = {}

    # Handle nested updates (pasos.*, pago.*)
    for key, val in data.items():
        if key == 'pasos':
            for pkey, pval in val.items():
                if pkey in ['anexos', 'informe', 'revision']:
                    updates[f'pasos.{pkey}'] = pval
        elif key == 'pago':
            for pkey, pval in val.items():
                if pkey in ['monto', 'adelanto', 'pagado']:
                    updates[f'pago.{pkey}'] = pval
        elif key in ['cliente', 'ref', 'star', 'tipo', 'fecha', 'cerrado']:
            updates[key] = val

    # Check if all pasos done -> set cerrado
    if 'pasos' in data:
        caso_dict = models.caso_from_db_row(row)
        pasos = caso_dict['pasos'].copy()
        for k, v in data['pasos'].items():
            pasos[k] = v
        num_pasos = sum(1 for v in pasos.values() if v)
        if num_pasos == 3:
            updates['cerrado'] = datetime.now().isoformat()
        elif num_pasos < 3:
            updates['cerrado'] = None

    db.update_caso(caso_id, updates)
    row = db.get_caso(caso_id)
    caso = models.caso_from_db_row(row)
    return jsonify(caso)

@app.route('/api/casos/<caso_id>', methods=['DELETE'])
def delete_caso(caso_id):
    """Delete case"""
    row = db.get_caso(caso_id)
    if not row:
        return jsonify({'error': 'Not found'}), 404
    db.delete_caso(caso_id)
    return '', 204

@app.route('/api/export/word', methods=['POST'])
def export_word_endpoint():
    """Export cases as Word document"""
    data = request.json or {}
    casos_ids = data.get('casos', None)

    casos = db.get_all_casos()
    result = []
    for row in casos:
        caso = models.caso_from_db_row(row)
        if caso and (not casos_ids or caso['id'] in casos_ids):
            result.append(caso)

    if not result:
        return jsonify({'error': 'No cases to export'}), 400

    word_bytes = export.export_word(result)
    return send_file(
        BytesIO(word_bytes),
        mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        as_attachment=True,
        download_name=f"tasaciones-{datetime.now().strftime('%Y-%m-%d')}.docx"
    )

@app.route('/api/export/excel', methods=['POST'])
def export_excel_endpoint():
    """Export cases as a real formatted Excel workbook"""
    data = request.json or {}
    casos_ids = data.get('casos', None)

    casos = db.get_all_casos()
    result = []
    for row in casos:
        caso = models.caso_from_db_row(row)
        if caso and (not casos_ids or caso['id'] in casos_ids):
            result.append(caso)

    if not result:
        return jsonify({'error': 'No cases to export'}), 400

    excel_bytes = export.export_excel(result)
    return send_file(
        BytesIO(excel_bytes),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f"tasaciones-{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    )

@app.route('/api/export/json', methods=['POST'])
def export_json_endpoint():
    """Export cases as JSON"""
    data = request.json or {}
    casos_ids = data.get('casos', None)

    casos = db.get_all_casos()
    result = []
    for row in casos:
        caso = models.caso_from_db_row(row)
        if caso and (not casos_ids or caso['id'] in casos_ids):
            result.append(caso)

    json_str = export.export_json(result)
    return send_file(
        BytesIO(json_str.encode('utf-8')),
        mimetype='application/json',
        as_attachment=True,
        download_name=f"tasaciones-{datetime.now().strftime('%Y-%m-%d')}.json"
    )

@app.route('/api/import/json', methods=['POST'])
def import_json_endpoint():
    """Import cases from JSON"""
    data = request.json
    if not data or 'casos' not in data:
        return jsonify({'error': 'Invalid JSON'}), 400

    try:
        casos = data['casos']
        # Clear all existing casos
        db.delete_all_casos()
        # Insert imported cases
        for caso in casos:
            db.insert_caso(caso)
        return jsonify({'success': True, 'count': len(casos)})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/delete-completed', methods=['POST'])
def delete_completed():
    """Delete all completed cases"""
    casos = db.get_all_casos()
    for row in casos:
        caso = models.caso_from_db_row(row)
        if caso and models.is_cerrado(caso):
            db.delete_caso(caso['id'])
    return jsonify({'success': True})

@app.route('/api/clear-all', methods=['POST'])
def clear_all():
    """Delete all cases (with confirmation)"""
    db.delete_all_casos()
    return jsonify({'success': True})

if __name__ == '__main__':
    print("[INICIO] Control de Tasaciones · NLC")
    print("[URL] Abre: http://localhost:5000")
    app.run(debug=True, port=5000)
