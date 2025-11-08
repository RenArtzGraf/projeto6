import requests
import pandas as pd
import json
import os
from datetime import datetime
from unidecode import unidecode

class DataCollector:
    def __init__(self):
        self.data_dir = 'data'
        self.output_file = os.path.join(self.data_dir, 'crime_data.json')
        self.cvli_file_old = os.path.join(self.data_dir, 'CVLI_2025.xlsx')
        self.cvli_file_historical = os.path.join(self.data_dir, 'CVLI_2009-2024.xlsx')
        self.coords_file = os.path.join(self.data_dir, 'municipios_ce_coords.csv')
        
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def collect_data(self):
        """
        Coleta dados de criminalidade de fontes públicas
        Prioriza arquivo histórico CVLI_2009-2024.xlsx se disponível
        """
        print("Coletando dados de segurança pública...")
        
        if os.path.exists(self.cvli_file_historical):
            print(f"Lendo dados históricos do arquivo: {self.cvli_file_historical}")
            crime_data = self._process_historical_cvli_data()
        elif os.path.exists(self.cvli_file_old):
            print(f"Lendo dados do arquivo CVLI: {self.cvli_file_old}")
            crime_data = self._process_cvli_data()
        else:
            raise FileNotFoundError(f"Arquivo de dados CVLI não encontrado. Certifique-se de que {self.cvli_file_historical} ou {self.cvli_file_old} existe no diretório data/")
        
        with open(self.output_file, 'w', encoding='utf-8') as f:
            json.dump(crime_data, f, ensure_ascii=False, indent=2)
        
        print(f"Dados salvos em {self.output_file}")
        return crime_data
    
    def _process_historical_cvli_data(self):
        """
        Processa dados históricos do arquivo CVLI_2009-2024.xlsx
        Nova estrutura: Município, AIS, Natureza, Data, Hora, Dia da Semana, 
        Meio Empregado, Gênero, Idade da Vítima, Escolaridade da Vítima, Raça da Vítima
        """
        print("Processando dados históricos (2009-2024)...")
        df_cvli = pd.read_excel(self.cvli_file_historical)
        
        print(f"Total de registros: {len(df_cvli)}")
        print(f"Colunas encontradas: {df_cvli.columns.tolist()}")
        
        df_cvli['Data'] = pd.to_datetime(df_cvli['Data'], errors='coerce')
        df_cvli['Ano'] = df_cvli['Data'].dt.year
        
        coords_map = self._load_coordinates()
        
        municipalities = []
        municipality_crimes = df_cvli.groupby('Município').size().reset_index(name='total_crimes')
        
        crime_counts = municipality_crimes['total_crimes'].tolist()
        
        crime_percentiles = {}
        if len(crime_counts) > 0:
            for _, row in municipality_crimes.iterrows():
                total = int(row['total_crimes'])
                percentile = sum(1 for c in crime_counts if c < total) / len(crime_counts) * 100
                crime_percentiles[row['Município']] = max(1, int(percentile))
        else:
            for _, row in municipality_crimes.iterrows():
                crime_percentiles[row['Município']] = 50
        
        for _, row in municipality_crimes.iterrows():
            municipio = row['Município']
            municipio_normalized = self._normalize_name(municipio)
            
            coords = coords_map.get(municipio_normalized, {'lat': -5.0, 'lon': -39.5})
            
            total_crimes = int(row['total_crimes'])
            crime_rate = crime_percentiles[municipio]
            
            df_mun = df_cvli[df_cvli['Município'] == municipio]
            
            crimes = {'CVLI': total_crimes}
            
            if 'Natureza' in df_cvli.columns:
                natureza_counts = df_mun['Natureza'].value_counts()
                for natureza, count in natureza_counts.items():
                    if pd.notna(natureza) and isinstance(natureza, str):
                        crimes[natureza] = int(count)
            
            yearly_data = {}
            if 'Ano' in df_mun.columns:
                yearly_counts = df_mun.groupby('Ano').size()
                for year, count in yearly_counts.items():
                    if pd.notna(year):
                        yearly_data[int(year)] = int(count)
            
            demographic_data = {}
            
            if 'Gênero' in df_mun.columns:
                gender_counts = df_mun['Gênero'].value_counts()
                demographic_data['genero'] = {str(k): int(v) for k, v in gender_counts.items() if pd.notna(k)}
            
            if 'Raça da Vítima' in df_mun.columns:
                race_counts = df_mun['Raça da Vítima'].value_counts()
                demographic_data['raca'] = {str(k): int(v) for k, v in race_counts.items() if pd.notna(k)}
            
            if 'Idade da Vítima' in df_mun.columns:
                age_data = pd.to_numeric(df_mun['Idade da Vítima'], errors='coerce').dropna()
                if len(age_data) > 0:
                    demographic_data['idade_media'] = float(age_data.mean())
            
            if 'Meio Empregado' in df_mun.columns:
                meio_counts = df_mun['Meio Empregado'].value_counts()
                demographic_data['meio_empregado'] = {str(k): int(v) for k, v in meio_counts.items() if pd.notna(k)}
            
            municipalities.append({
                'name': municipio,
                'lat': coords['lat'],
                'lon': coords['lon'],
                'crime_rate': crime_rate,
                'crimes': crimes,
                'yearly_data': yearly_data,
                'demographic_data': demographic_data
            })
        
        municipalities.sort(key=lambda x: x['crime_rate'], reverse=True)
        
        years_available = sorted(df_cvli['Ano'].dropna().unique().tolist())
        
        return {
            'last_update': datetime.now().isoformat(),
            'source': 'SSPDS/Supesp - Ceará (CVLI 2009-2024)',
            'municipalities': municipalities,
            'metadata': {
                'total_municipalities': len(municipalities),
                'state': 'Ceará',
                'total_cvli': int(df_cvli.shape[0]),
                'years_available': [int(y) for y in years_available],
                'year_range': f"{int(min(years_available))}-{int(max(years_available))}" if years_available else "N/A",
                'has_demographic_data': True
            }
        }
    
    def _process_cvli_data(self):
        """
        Processa dados reais do arquivo CVLI da SSPDS/Supesp (formato antigo)
        """
        df_cvli = pd.read_excel(self.cvli_file_old)
        
        coords_map = self._load_coordinates()
        
        municipality_crimes = df_cvli.groupby('Município').size().reset_index(name='total_crimes')
        
        municipality_natureza = df_cvli.groupby(['Município', 'Natureza']).size().reset_index(name='count')
        
        crime_counts = municipality_crimes['total_crimes'].tolist()
        
        crime_percentiles = {}
        if len(crime_counts) > 0:
            for _, row in municipality_crimes.iterrows():
                total = int(row['total_crimes'])
                percentile = sum(1 for c in crime_counts if c < total) / len(crime_counts) * 100
                crime_percentiles[row['Município']] = max(1, int(percentile))
        else:
            for _, row in municipality_crimes.iterrows():
                crime_percentiles[row['Município']] = 50
        
        municipalities = []
        
        for _, row in municipality_crimes.iterrows():
            municipio = row['Município']
            municipio_normalized = self._normalize_name(municipio)
            
            coords = coords_map.get(municipio_normalized, {'lat': -5.0, 'lon': -39.5})
            
            total_crimes = int(row['total_crimes'])
            crime_rate = crime_percentiles[municipio]
            
            crimes = {'CVLI': total_crimes}
            
            natureza_data = municipality_natureza[municipality_natureza['Município'] == municipio]
            for _, nat_row in natureza_data.iterrows():
                natureza = nat_row['Natureza']
                count = int(nat_row['count'])
                if pd.notna(natureza) and isinstance(natureza, str):
                    crimes[natureza] = count
            
            municipalities.append({
                'name': municipio,
                'lat': coords['lat'],
                'lon': coords['lon'],
                'crime_rate': crime_rate,
                'crimes': crimes
            })
        
        municipalities.sort(key=lambda x: x['crime_rate'], reverse=True)
        
        return {
            'last_update': datetime.now().isoformat(),
            'source': 'SSPDS/Supesp - Ceará (CVLI 2025)',
            'municipalities': municipalities,
            'metadata': {
                'total_municipalities': len(municipalities),
                'state': 'Ceará',
                'total_cvli': int(df_cvli.shape[0])
            }
        }
    
    def _load_coordinates(self):
        """
        Carrega coordenadas dos municípios do Ceará
        """
        coords_map = {}
        
        if os.path.exists(self.coords_file):
            df_coords = pd.read_csv(self.coords_file)
            
            for _, row in df_coords.iterrows():
                nome_normalized = self._normalize_name(row['nome'])
                coords_map[nome_normalized] = {
                    'lat': float(row['latitude']),
                    'lon': float(row['longitude'])
                }
        
        return coords_map
    
    def _normalize_name(self, name):
        """
        Normaliza nome do município para comparação
        """
        if pd.isna(name):
            return ''
        return unidecode(str(name).strip().lower())
    
    def fetch_from_ceara_transparente(self):
        """
        Placeholder para integração futura com API do Ceará Transparente
        """
        pass
