from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler
from backend.data_collector import DataCollector
from backend.data_processor import DataProcessor
from backend.mesorregion_processor import MesorregionProcessor
from backend.geo_manager import GeoManager
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('SESSION_SECRET', 'dev-secret-key')

data_collector = DataCollector()
data_processor = DataProcessor()
mesorregion_processor = MesorregionProcessor()
geo_manager = GeoManager()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/crime-data')
def get_crime_data():
    try:
        data = data_processor.get_processed_data()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/location/<location_name>')
def get_location_details(location_name):
    try:
        details = data_processor.get_location_details(location_name)
        if details:
            return jsonify(details)
        return jsonify({'error': 'Localização não encontrada'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update-data', methods=['POST'])
def update_data():
    try:
        data_collector.collect_data()
        return jsonify({'message': 'Dados atualizados com sucesso', 'timestamp': datetime.now().isoformat()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    try:
        stats = data_processor.get_general_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/mesorregioes')
def get_mesorregioes():
    try:
        mesorregioes_data = mesorregion_processor.aggregate_by_mesorregiao()
        return jsonify(mesorregioes_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/mesorregioes-geojson')
def get_mesorregioes_geojson():
    try:
        geojson_with_data = mesorregion_processor.get_mesorregiao_geojson_with_data()
        return jsonify(geojson_with_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/historical-data')
def get_historical_data():
    try:
        historical_data = mesorregion_processor.get_historical_data_for_charts()
        return jsonify(historical_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/charts-data')
def get_charts_data():
    try:
        charts_data = mesorregion_processor.get_historical_data_for_charts()
        return jsonify(charts_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-geo-data', methods=['POST'])
def download_geo_data():
    try:
        geo_manager.download_mesorregioes_geojson()
        geo_manager.download_municipios_geojson()
        return jsonify({'message': 'Dados geográficos baixados com sucesso', 'timestamp': datetime.now().isoformat()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def scheduled_update():
    print(f"[{datetime.now()}] Iniciando atualização automática dos dados...")
    try:
        data_collector.collect_data()
        print(f"[{datetime.now()}] Atualização concluída com sucesso!")
    except Exception as e:
        print(f"[{datetime.now()}] Erro na atualização: {str(e)}")

def init_data():
    if not os.path.exists(os.path.join('data', 'crime_data.json')):
        print("Dados iniciais não encontrados. Coletando dados...")
        data_collector.collect_data()

init_data()

scheduler = BackgroundScheduler()
scheduler.add_job(func=scheduled_update, trigger="interval", weeks=1)
scheduler.start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
