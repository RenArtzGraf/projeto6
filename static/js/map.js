let map;
let markers = [];
let crimeData = null;
let mesorregiaoLayer = null;
let mesorregiaoData = null;
let currentZoom = 7;

function initMap() {
    map = L.map('map').setView([-5.0, -39.5], 7);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    
    map.on('zoomend', handleZoomChange);
    
    loadCrimeData();
    loadMesorregiaoData();
    loadGeneralStats();
}

async function loadMesorregiaoData() {
    try {
        const response = await fetch('/api/mesorregioes-geojson');
        mesorregiaoData = await response.json();
        
        if (mesorregiaoData.error) {
            console.error('Erro ao carregar mesorregiões:', mesorregiaoData.error);
            return;
        }
        
        handleZoomChange();
        
    } catch (error) {
        console.error('Erro ao buscar mesorregiões:', error);
    }
}

function handleZoomChange() {
    currentZoom = map.getZoom();
    
    if (currentZoom < 9) {
        showMesorregioes();
    } else {
        showMunicipios();
    }
}

function showMesorregioes() {
    markers.forEach(marker => map.removeLayer(marker));
    markers = [];
    
    if (!mesorregiaoData || !mesorregiaoData.features) {
        return;
    }
    
    if (mesorregiaoLayer) {
        map.removeLayer(mesorregiaoLayer);
    }
    
    mesorregiaoLayer = L.geoJSON(mesorregiaoData, {
        style: function(feature) {
            const crimeRate = feature.properties.crime_rate || 0;
            return {
                fillColor: getColorByRate(crimeRate),
                weight: 2,
                opacity: 1,
                color: 'white',
                fillOpacity: 0.6
            };
        },
        onEachFeature: function(feature, layer) {
            const props = feature.properties;
            const popupContent = `
                <div style="text-align: center;">
                    <strong>${props.mesorregiao_name || 'Mesorregião'}</strong><br>
                    Total de Crimes: ${props.total_cvli || 0}<br>
                    Municípios: ${props.municipalities_count || 0}<br>
                    Taxa: ${props.crime_rate || 0}
                </div>
            `;
            layer.bindPopup(popupContent);
        }
    }).addTo(map);
}

function showMunicipios() {
    if (mesorregiaoLayer) {
        map.removeLayer(mesorregiaoLayer);
        mesorregiaoLayer = null;
    }
    
    if (crimeData) {
        displayDataOnMap(crimeData);
    }
}

function getColorByRate(crimeRate) {
    if (crimeRate >= 80) return '#8B0000';
    if (crimeRate >= 40) return '#DC143C';
    if (crimeRate >= 20) return '#FF8C00';
    if (crimeRate >= 10) return '#FFD700';
    return '#32CD32';
}

async function loadCrimeData() {
    try {
        const response = await fetch('/api/crime-data');
        crimeData = await response.json();
        
        if (crimeData.error) {
            console.error('Erro ao carregar dados:', crimeData.error);
            return;
        }
        
        displayDataOnMap(crimeData);
        updateLastUpdate(crimeData.last_update);
        
    } catch (error) {
        console.error('Erro ao buscar dados:', error);
    }
}

function displayDataOnMap(data) {
    markers.forEach(marker => map.removeLayer(marker));
    markers = [];
    
    data.locations.forEach(location => {
        const circleMarker = L.circleMarker([location.lat, location.lon], {
            radius: 15,
            fillColor: location.color,
            color: '#fff',
            weight: 2,
            opacity: 1,
            fillOpacity: 0.7
        }).addTo(map);
        
        const popupContent = `
            <div style="text-align: center;">
                <strong>${location.name}</strong><br>
                Taxa de Criminalidade: ${location.crime_rate}<br>
                Nível: ${location.danger_level}<br>
                Total de Crimes: ${location.total_crimes}
            </div>
        `;
        
        circleMarker.bindPopup(popupContent);
        
        circleMarker.on('click', () => {
            showLocationDetails(location.name);
        });
        
        markers.push(circleMarker);
    });
}

async function showLocationDetails(locationName) {
    try {
        const response = await fetch(`/api/location/${encodeURIComponent(locationName)}`);
        const details = await response.json();
        
        if (details.error) {
            alert(details.error);
            return;
        }
        
        document.getElementById('detail-location-name').textContent = details.name;
        document.getElementById('detail-danger-level').textContent = details.danger_level;
        document.getElementById('detail-crime-rate').textContent = details.crime_rate;
        document.getElementById('detail-total-crimes').textContent = details.total_crimes;
        
        const crimeBreakdown = document.getElementById('crime-breakdown');
        crimeBreakdown.innerHTML = '';
        
        const sortedCrimes = Object.entries(details.crimes).sort((a, b) => b[1].count - a[1].count);
        
        sortedCrimes.forEach(([crimeType, data]) => {
            const crimeItem = document.createElement('div');
            crimeItem.className = 'crime-item';
            crimeItem.innerHTML = `
                <div>
                    <div class="crime-type">${crimeType}</div>
                    <div class="crime-percentage">${data.percentage}%</div>
                </div>
                <div class="crime-count">${data.count}</div>
            `;
            crimeBreakdown.appendChild(crimeItem);
        });
        
        document.getElementById('details-panel').classList.remove('hidden');
        
    } catch (error) {
        console.error('Erro ao buscar detalhes:', error);
    }
}

async function loadGeneralStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();
        
        if (stats.error) {
            console.error('Erro ao carregar estatísticas:', stats.error);
            return;
        }
        
        document.getElementById('total-municipalities').textContent = stats.total_municipalities;
        document.getElementById('avg-crime-rate').textContent = stats.average_crime_rate;
        document.getElementById('safest-location').textContent = 
            `${stats.safest_location.name} (${stats.safest_location.crime_rate})`;
        document.getElementById('most-dangerous').textContent = 
            `${stats.most_dangerous_location.name} (${stats.most_dangerous_location.crime_rate})`;
        
    } catch (error) {
        console.error('Erro ao buscar estatísticas:', error);
    }
}

function updateLastUpdate(timestamp) {
    if (timestamp) {
        const date = new Date(timestamp);
        const formattedDate = date.toLocaleString('pt-BR');
        document.getElementById('last-update').textContent = formattedDate;
    }
}

function searchLocation() {
    const searchTerm = document.getElementById('search-input').value.trim().toLowerCase();
    
    if (!searchTerm) {
        alert('Por favor, digite o nome de um município');
        return;
    }
    
    if (!crimeData) {
        alert('Dados ainda não carregados');
        return;
    }
    
    const location = crimeData.locations.find(loc => 
        loc.name.toLowerCase().includes(searchTerm)
    );
    
    if (location) {
        map.setView([location.lat, location.lon], 10);
        showLocationDetails(location.name);
    } else {
        alert(`Município "${searchTerm}" não encontrado`);
    }
}

async function refreshData() {
    const btn = document.getElementById('refresh-btn');
    btn.disabled = true;
    btn.textContent = 'Atualizando...';
    
    try {
        const response = await fetch('/api/update-data', {
            method: 'POST'
        });
        const result = await response.json();
        
        if (result.error) {
            alert('Erro ao atualizar: ' + result.error);
        } else {
            alert('Dados atualizados com sucesso!');
            loadCrimeData();
            loadGeneralStats();
        }
    } catch (error) {
        console.error('Erro ao atualizar dados:', error);
        alert('Erro ao atualizar dados');
    } finally {
        btn.disabled = false;
        btn.textContent = 'Atualizar Dados';
    }
}

document.addEventListener('DOMContentLoaded', () => {
    initMap();
    
    document.getElementById('search-btn').addEventListener('click', searchLocation);
    document.getElementById('search-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            searchLocation();
        }
    });
    
    document.getElementById('close-details').addEventListener('click', () => {
        document.getElementById('details-panel').classList.add('hidden');
    });
    
    document.getElementById('refresh-btn').addEventListener('click', refreshData);
});
