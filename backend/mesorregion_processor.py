import json
import os
from backend.geo_manager import GeoManager

class MesorregionProcessor:
    def __init__(self):
        self.data_file = os.path.join('data', 'crime_data.json')
        self.geo_manager = GeoManager()
        self.mesorregiao_map = self.geo_manager.build_municipio_mesorregiao_map()
        
    def aggregate_by_mesorregiao(self):
        """
        Agrega dados de criminalidade por mesorregião
        """
        if not os.path.exists(self.data_file):
            return {'error': 'Dados não disponíveis'}
        
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        mesorregioes_data = {}
        
        mesorregiao_names = [
            'Noroeste Cearense',
            'Norte Cearense',
            'Metropolitana de Fortaleza',
            'Sertões Cearenses',
            'Jaguaribe',
            'Centro-Sul Cearense',
            'Sul Cearense'
        ]
        
        for mesorregiao in mesorregiao_names:
            mesorregioes_data[mesorregiao] = {
                'name': mesorregiao,
                'total_crimes': 0,
                'total_cvli': 0,
                'municipalities': [],
                'crimes_by_type': {},
                'yearly_data': {},
                'demographic_data': {
                    'genero': {},
                    'raca': {},
                    'meio_empregado': {}
                },
                'crime_rate': 0
            }
        
        for municipality in data.get('municipalities', []):
            municipio_name = municipality['name']
            mesorregiao = self.mesorregiao_map.get(municipio_name.lower(), 'Desconhecida')
            
            if mesorregiao not in mesorregioes_data:
                continue
            
            mesorregioes_data[mesorregiao]['municipalities'].append(municipio_name)
            mesorregioes_data[mesorregiao]['total_crimes'] += municipality.get('crimes', {}).get('CVLI', 0)
            mesorregioes_data[mesorregiao]['total_cvli'] += municipality.get('crimes', {}).get('CVLI', 0)
            
            for crime_type, count in municipality.get('crimes', {}).items():
                if crime_type not in mesorregioes_data[mesorregiao]['crimes_by_type']:
                    mesorregioes_data[mesorregiao]['crimes_by_type'][crime_type] = 0
                mesorregioes_data[mesorregiao]['crimes_by_type'][crime_type] += count
            
            for year, count in municipality.get('yearly_data', {}).items():
                if year not in mesorregioes_data[mesorregiao]['yearly_data']:
                    mesorregioes_data[mesorregiao]['yearly_data'][year] = 0
                mesorregioes_data[mesorregiao]['yearly_data'][year] += count
            
            demographic = municipality.get('demographic_data', {})
            
            for gender, count in demographic.get('genero', {}).items():
                if gender not in mesorregioes_data[mesorregiao]['demographic_data']['genero']:
                    mesorregioes_data[mesorregiao]['demographic_data']['genero'][gender] = 0
                mesorregioes_data[mesorregiao]['demographic_data']['genero'][gender] += count
            
            for race, count in demographic.get('raca', {}).items():
                if race not in mesorregioes_data[mesorregiao]['demographic_data']['raca']:
                    mesorregioes_data[mesorregiao]['demographic_data']['raca'][race] = 0
                mesorregioes_data[mesorregiao]['demographic_data']['raca'][race] += count
            
            for meio, count in demographic.get('meio_empregado', {}).items():
                if meio not in mesorregioes_data[mesorregiao]['demographic_data']['meio_empregado']:
                    mesorregioes_data[mesorregiao]['demographic_data']['meio_empregado'][meio] = 0
                mesorregioes_data[mesorregiao]['demographic_data']['meio_empregado'][meio] += count
        
        crime_counts = [m['total_cvli'] for m in mesorregioes_data.values() if m['total_cvli'] > 0]
        if crime_counts:
            max_crimes = max(crime_counts)
            min_crimes = min(crime_counts)
            
            for mesorregiao in mesorregioes_data.values():
                total = mesorregiao['total_cvli']
                if max_crimes > min_crimes and total > 0:
                    mesorregiao['crime_rate'] = int(((total - min_crimes) / (max_crimes - min_crimes)) * 100)
                else:
                    mesorregiao['crime_rate'] = 50 if total > 0 else 0
        
        mesorregioes_list = [v for k, v in mesorregioes_data.items() if v['total_crimes'] > 0]
        mesorregioes_list.sort(key=lambda x: x['crime_rate'], reverse=True)
        
        return {
            'mesorregioes': mesorregioes_list,
            'total_mesorregioes': len(mesorregioes_list),
            'metadata': data.get('metadata', {})
        }
    
    def get_mesorregiao_geojson_with_data(self):
        """
        Combina GeoJSON das mesorregiões com dados de criminalidade
        """
        mesorregioes_geojson = self.geo_manager.get_mesorregioes_data()
        aggregated_data = self.aggregate_by_mesorregiao()
        
        if 'error' in aggregated_data:
            return mesorregioes_geojson
        
        mesorregiao_data_map = {m['name']: m for m in aggregated_data['mesorregioes']}  # type: ignore
        
        for feature in mesorregioes_geojson.get('features', []):
            mesorregiao_name = feature['properties'].get('mesorregiao_name', '')
            
            if mesorregiao_name in mesorregiao_data_map:
                crime_data = mesorregiao_data_map[mesorregiao_name]
                feature['properties']['mesorregiao_name'] = mesorregiao_name
                feature['properties']['total_crimes'] = crime_data['total_crimes']  # type: ignore
                feature['properties']['total_cvli'] = crime_data['total_cvli']  # type: ignore
                feature['properties']['crime_rate'] = crime_data['crime_rate']  # type: ignore
                feature['properties']['crimes_by_type'] = crime_data['crimes_by_type']  # type: ignore
                feature['properties']['municipalities_count'] = len(crime_data['municipalities'])  # type: ignore
            else:
                feature['properties']['mesorregiao_name'] = mesorregiao_name or 'Desconhecida'
                feature['properties']['total_crimes'] = 0
                feature['properties']['total_cvli'] = 0
                feature['properties']['crime_rate'] = 0
                feature['properties']['municipalities_count'] = 0
                feature['properties']['crimes_by_type'] = {}
        
        return mesorregioes_geojson
    
    def get_historical_data_for_charts(self):
        """
        Prepara dados históricos para visualização em gráficos
        """
        if not os.path.exists(self.data_file):
            return {'error': 'Dados não disponíveis'}
        
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        metadata = data.get('metadata', {})
        years_available = metadata.get('years_available', [])
        
        yearly_totals = {}
        for municipality in data.get('municipalities', []):
            for year, count in municipality.get('yearly_data', {}).items():
                year_str = str(year)
                if year_str not in yearly_totals:
                    yearly_totals[year_str] = 0
                yearly_totals[year_str] += count
        
        mesorregiao_yearly = {}
        for municipality in data.get('municipalities', []):
            municipio_name = municipality['name']
            mesorregiao = self.mesorregiao_map.get(municipio_name.lower(), 'Desconhecida')
            
            if mesorregiao not in mesorregiao_yearly:
                mesorregiao_yearly[mesorregiao] = {}
            
            for year, count in municipality.get('yearly_data', {}).items():
                year_str = str(year)
                if year_str not in mesorregiao_yearly[mesorregiao]:
                    mesorregiao_yearly[mesorregiao][year_str] = 0
                mesorregiao_yearly[mesorregiao][year_str] += count
        
        crime_type_totals = {}
        for municipality in data.get('municipalities', []):
            for crime_type, count in municipality.get('crimes', {}).items():
                if crime_type not in crime_type_totals:
                    crime_type_totals[crime_type] = 0
                crime_type_totals[crime_type] += count
        
        gender_totals = {}
        race_totals = {}
        meio_totals = {}
        
        for municipality in data.get('municipalities', []):
            demographic = municipality.get('demographic_data', {})
            
            for gender, count in demographic.get('genero', {}).items():
                if gender not in gender_totals:
                    gender_totals[gender] = 0
                gender_totals[gender] += count
            
            for race, count in demographic.get('raca', {}).items():
                if race not in race_totals:
                    race_totals[race] = 0
                race_totals[race] += count
            
            for meio, count in demographic.get('meio_empregado', {}).items():
                if meio not in meio_totals:
                    meio_totals[meio] = 0
                meio_totals[meio] += count
        
        return {
            'yearly_totals': yearly_totals,
            'mesorregiao_yearly': mesorregiao_yearly,
            'crime_type_totals': crime_type_totals,
            'demographic_data': {
                'genero': gender_totals,
                'raca': race_totals,
                'meio_empregado': meio_totals
            },
            'years_available': years_available,
            'metadata': metadata
        }
