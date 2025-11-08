import requests
import json
import os
from datetime import datetime

class GeoManager:
    def __init__(self):
        self.data_dir = 'data'
        self.mesorregioes_file = os.path.join(self.data_dir, 'mesorregioes_ce.json')
        self.municipios_geojson_file = os.path.join(self.data_dir, 'municipios_ce.geojson')
        
        self.mesorregioes_ids = {
            '2301': 'Noroeste Cearense',
            '2302': 'Norte Cearense',
            '2303': 'Metropolitana de Fortaleza',
            '2304': 'Sertões Cearenses',
            '2305': 'Jaguaribe',
            '2306': 'Centro-Sul Cearense',
            '2307': 'Sul Cearense'
        }
        
        self.municipio_to_mesorregiao = {}
        
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def download_mesorregioes_geojson(self):
        """
        Baixa GeoJSON das 7 mesorregiões do Ceará via API do IBGE
        """
        print("Baixando dados geográficos das mesorregiões do Ceará...")
        
        mesorregioes_data = {
            'type': 'FeatureCollection',
            'features': [],
            'metadata': {
                'source': 'IBGE API - Malhas Territoriais',
                'download_date': datetime.now().isoformat(),
                'state': 'Ceará',
                'total_mesorregioes': 7
            }
        }
        
        for mesorregiao_id, mesorregiao_name in self.mesorregioes_ids.items():
            try:
                url = f"https://servicodados.ibge.gov.br/api/v3/malhas/mesorregioes/{mesorregiao_id}"
                params = {'formato': 'application/vnd.geo+json'}
                
                print(f"  Baixando {mesorregiao_name} (ID: {mesorregiao_id})...")
                response = requests.get(url, params=params, timeout=30)
                
                if response.status_code == 200:
                    geojson = response.json()
                    
                    feature = None
                    if isinstance(geojson, list) and len(geojson) > 0:
                        raw_data = geojson[0]
                    elif isinstance(geojson, dict):
                        raw_data = geojson
                    else:
                        print(f"    Formato inesperado para {mesorregiao_name}")
                        continue
                    
                    if raw_data.get('type') == 'FeatureCollection' and 'features' in raw_data:
                        if len(raw_data['features']) > 0:
                            feature = raw_data['features'][0]
                    elif raw_data.get('type') == 'Feature':
                        feature = raw_data
                    else:
                        feature = raw_data
                    
                    if not feature:
                        print(f"    Formato inesperado para {mesorregiao_name}")
                        continue
                    
                    if 'properties' not in feature:
                        feature['properties'] = {}
                    
                    feature['properties']['mesorregiao_id'] = mesorregiao_id
                    feature['properties']['mesorregiao_name'] = mesorregiao_name
                    feature['properties']['codmes'] = mesorregiao_id
                    
                    mesorregioes_data['features'].append(feature)
                    print(f"    ✓ {mesorregiao_name} baixada com sucesso")
                else:
                    print(f"    ✗ Erro ao baixar {mesorregiao_name}: Status {response.status_code}")
                    
            except Exception as e:
                print(f"    ✗ Erro ao baixar {mesorregiao_name}: {str(e)}")
        
        with open(self.mesorregioes_file, 'w', encoding='utf-8') as f:
            json.dump(mesorregioes_data, f, ensure_ascii=False, indent=2)
        
        print(f"✓ Dados das mesorregiões salvos em {self.mesorregioes_file}")
        return mesorregioes_data
    
    def download_municipios_geojson(self):
        """
        Baixa GeoJSON dos municípios do Ceará
        """
        print("Baixando GeoJSON dos municípios do Ceará...")
        
        try:
            url = "https://servicodados.ibge.gov.br/api/v3/malhas/estados/CE"
            params = {
                'formato': 'application/vnd.geo+json',
                'intrarregiao': 'municipio'
            }
            
            response = requests.get(url, params=params, timeout=60)
            
            if response.status_code == 200:
                geojson = response.json()
                
                with open(self.municipios_geojson_file, 'w', encoding='utf-8') as f:
                    json.dump(geojson, f, ensure_ascii=False, indent=2)
                
                print(f"✓ GeoJSON dos municípios salvo em {self.municipios_geojson_file}")
                return geojson
            else:
                print(f"✗ Erro ao baixar municípios: Status {response.status_code}")
                return None
                
        except Exception as e:
            print(f"✗ Erro ao baixar municípios: {str(e)}")
            return None
    
    def get_mesorregioes_data(self):
        """
        Retorna dados das mesorregiões (baixa se não existir)
        """
        if not os.path.exists(self.mesorregioes_file):
            return self.download_mesorregioes_geojson()
        
        with open(self.mesorregioes_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_municipios_geojson(self):
        """
        Retorna GeoJSON dos municípios (baixa se não existir)
        """
        if not os.path.exists(self.municipios_geojson_file):
            return self.download_municipios_geojson()
        
        with open(self.municipios_geojson_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def build_municipio_mesorregiao_map(self):
        """
        Constrói mapeamento de município para mesorregião
        Baseado em dados conhecidos das mesorregiões do Ceará
        """
        self.municipio_to_mesorregiao = {
            'Noroeste Cearense': ['Sobral', 'Tianguá', 'São Benedito', 'Guaraciaba do Norte', 
                                   'Ibiapina', 'Ubajara', 'Camocim', 'Granja', 'Acaraú', 
                                   'Viçosa do Ceará', 'Meruoca', 'Massapê', 'Santana do Acaraú',
                                   'Marco', 'Morrinhos', 'Chaval', 'Barroquinha', 'Cruz',
                                   'Bela Cruz', 'Jijoca de Jericoacoara', 'Groaíras', 'Alcântaras',
                                   'Mucambo', 'Senador Sá', 'Pacujá', 'Moraújo', 'Reriutaba',
                                   'Varjota', 'Pires Ferreira', 'Frecheirinha', 'Coreaú',
                                   'Uruoca', 'Martinópole', 'Carnaubal', 'Ipu', 'Ipueiras',
                                   'Hidrolândia', 'Ipaporanga', 'Poranga'],
            
            'Norte Cearense': ['Itapipoca', 'Santa Quitéria', 'Canindé', 'Amontada', 
                               'Itarema', 'Tururu', 'Umirim', 'Pentecoste', 'Apuiarés',
                               'General Sampaio', 'Tejuçuoca', 'Irauçuba', 'Itapajé',
                               'Uruburetama', 'Trairi', 'Paraipaba', 'Paracuru', 'São Gonçalo do Amarante',
                               'São Luís do Curu', 'Miraíma', 'Catunda', 'Catarina',
                               'Boa Viagem', 'Monsenhor Tabosa', 'Pedra Branca', 'Caridade',
                               'Itatira'],
            
            'Metropolitana de Fortaleza': ['Fortaleza', 'Caucaia', 'Maracanaú', 'Aquiraz',
                                            'Pacatuba', 'Maranguape', 'Eusébio', 'Itaitinga',
                                            'Guaiúba', 'Horizonte', 'Pacajus', 'Chorozinho',
                                            'Ocara', 'Pindoretama', 'Cascavel', 'Beberibe',
                                            'Aracati', 'Fortim', 'Icapuí', 'Redenção',
                                            'Acarape', 'Barreira', 'Aracoiaba', 'Baturité',
                                            'Capistrano', 'Guaramiranga', 'Mulungu', 'Palmácia',
                                            'Pacoti', 'Itapiúna', 'Caridade'],
            
            'Jaguaribe': ['Limoeiro do Norte', 'Russas', 'Morada Nova', 'Icó', 'Jaguaribe',
                          'Quixeré', 'Tabuleiro do Norte', 'São João do Jaguaribe', 'Alto Santo',
                          'Jaguaretama', 'Jaguaribara', 'Iracema', 'Potiretama', 'Pereiro',
                          'Ererê', 'Jaguaruana', 'Itaiçaba'],
            
            'Sertões Cearenses': ['Crateús', 'Quixadá', 'Senador Pompeu', 'Tauá', 'Quixeramobim',
                                   'Iguatu', 'Independência', 'Novo Oriente', 'Parambu', 'Aiuaba',
                                   'Arneiroz', 'Saboeiro', 'Mombaça', 'Piquet Carneiro', 'Pedra Branca',
                                   'Solonópole', 'Milhã', 'Banabuiú', 'Choró', 'Ibaretama',
                                   'Deputado Irapuan Pinheiro', 'Madalena', 'Boa Viagem', 'Monsenhor Tabosa',
                                   'Tamboril', 'Nova Russas', 'Ararendá', 'Santa Quitéria',
                                   'Canindé'],
            
            'Centro-Sul Cearense': ['Iguatu', 'Várzea Alegre', 'Cariús', 'Cedro', 'Icó',
                                     'Orós', 'Jucás', 'Quixelô', 'Umari', 'Baixio',
                                     'Lavras da Mangabeira', 'Ipaumirim', 'Granjeiro', 'Acopiara',
                                     'Catarina', 'Saboeiro', 'Aiuaba', 'Antonina do Norte',
                                     'Altaneira', 'Tarrafas', 'Assaré', 'Campos Sales',
                                     'Potengi', 'Parambu', 'Tauá'],
            
            'Sul Cearense': ['Juazeiro do Norte', 'Crato', 'Barbalha', 'Brejo Santo',
                             'Missão Velha', 'Mauriti', 'Milagres', 'Jardim', 'Porteiras',
                             'Penaforte', 'Jati', 'Abaiara', 'Aurora', 'Barro',
                             'Caririaçu', 'Farias Brito', 'Nova Olinda', 'Santana do Cariri',
                             'Várzea Alegre', 'Cedro', 'Lavras da Mangabeira', 'Araripe',
                             'Assaré', 'Campos Sales', 'Potengi', 'Salitre', 'Tarrafas',
                             'Altaneira', 'Antonina do Norte']
        }
        
        inverted_map = {}
        for mesorregiao, municipios in self.municipio_to_mesorregiao.items():
            for municipio in municipios:
                inverted_map[municipio.lower()] = mesorregiao
        
        return inverted_map
    
    def get_mesorregiao_for_municipio(self, municipio_name):
        """
        Retorna o nome da mesorregião para um município
        """
        if not self.municipio_to_mesorregiao:
            self.municipio_to_mesorregiao = self.build_municipio_mesorregiao_map()
        
        return self.municipio_to_mesorregiao.get(municipio_name.lower(), 'Desconhecida')
