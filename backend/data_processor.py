import json
import os
from datetime import datetime

class DataProcessor:
    def __init__(self):
        self.data_file = os.path.join('data', 'crime_data.json')
    
    def get_processed_data(self):
        """
        Retorna dados processados para o mapa
        """
        if not os.path.exists(self.data_file):
            return {'error': 'Dados não disponíveis. Execute a coleta primeiro.'}
        
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        processed = {
            'last_update': data.get('last_update'),
            'source': data.get('source'),
            'locations': []
        }
        
        for municipality in data.get('municipalities', []):
            location = {
                'name': municipality['name'],
                'lat': municipality['lat'],
                'lon': municipality['lon'],
                'crime_rate': municipality['crime_rate'],
                'danger_level': self._calculate_danger_level(municipality['crime_rate']),
                'color': self._get_color_by_rate(municipality['crime_rate']),
                'total_crimes': sum(municipality['crimes'].values()),
                'crimes': municipality['crimes']
            }
            processed['locations'].append(location)
        
        return processed
    
    def get_location_details(self, location_name):
        """
        Retorna detalhes de uma localização específica
        """
        if not os.path.exists(self.data_file):
            return None
        
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for municipality in data.get('municipalities', []):
            if municipality['name'].lower() == location_name.lower():
                crimes = municipality['crimes']
                total = sum(crimes.values())
                
                crime_percentages = {
                    crime: {'count': count, 'percentage': round((count / total) * 100, 1)}
                    for crime, count in crimes.items()
                }
                
                most_common = max(crimes.items(), key=lambda x: x[1])
                
                return {
                    'name': municipality['name'],
                    'crime_rate': municipality['crime_rate'],
                    'danger_level': self._calculate_danger_level(municipality['crime_rate']),
                    'total_crimes': total,
                    'crimes': crime_percentages,
                    'most_common_crime': {
                        'type': most_common[0],
                        'count': most_common[1]
                    }
                }
        
        return None
    
    def get_general_stats(self):
        """
        Retorna estatísticas gerais
        """
        if not os.path.exists(self.data_file):
            return {'error': 'Dados não disponíveis'}
        
        with open(self.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        municipalities = data.get('municipalities', [])
        
        if not municipalities:
            return {'error': 'Sem dados de municípios'}
        
        crime_rates = [m['crime_rate'] for m in municipalities]
        
        safest = min(municipalities, key=lambda x: x['crime_rate'])
        most_dangerous = max(municipalities, key=lambda x: x['crime_rate'])
        
        total_crimes_by_type = {}
        for m in municipalities:
            for crime_type, count in m['crimes'].items():
                total_crimes_by_type[crime_type] = total_crimes_by_type.get(crime_type, 0) + count
        
        return {
            'total_municipalities': len(municipalities),
            'average_crime_rate': round(sum(crime_rates) / len(crime_rates), 2),
            'safest_location': {
                'name': safest['name'],
                'crime_rate': safest['crime_rate']
            },
            'most_dangerous_location': {
                'name': most_dangerous['name'],
                'crime_rate': most_dangerous['crime_rate']
            },
            'total_crimes_by_type': total_crimes_by_type
        }
    
    def _calculate_danger_level(self, crime_rate):
        """
        Calcula nível de perigo baseado na taxa de criminalidade
        """
        if crime_rate >= 80:
            return 'Muito Alto'
        elif crime_rate >= 40:
            return 'Alto'
        elif crime_rate >= 20:
            return 'Médio'
        elif crime_rate >= 10:
            return 'Baixo'
        else:
            return 'Muito Baixo'
    
    def _get_color_by_rate(self, crime_rate):
        """
        Retorna cor baseada na taxa de criminalidade
        """
        if crime_rate >= 80:
            return '#8B0000'
        elif crime_rate >= 40:
            return '#DC143C'
        elif crime_rate >= 20:
            return '#FF8C00'
        elif crime_rate >= 10:
            return '#FFD700'
        else:
            return '#32CD32'
