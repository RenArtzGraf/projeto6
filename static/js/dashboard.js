let chartsData = null;
let charts = {};

async function loadDashboardData() {
    if (chartsData) {
        return;
    }
    
    try {
        const response = await fetch('/api/charts-data');
        chartsData = await response.json();
        
        if (chartsData.error) {
            console.error('Erro ao carregar dados do dashboard:', chartsData.error);
            return;
        }
        
        createYearlyChart();
        createMesorregiaoChart();
        createCrimeTypeChart();
        createGenderChart();
        createRaceChart();
        createWeaponChart();
        
    } catch (error) {
        console.error('Erro ao buscar dados do dashboard:', error);
    }
}

function createYearlyChart() {
    const ctx = document.getElementById('yearly-chart');
    if (!ctx) return;
    
    const yearlyData = chartsData.yearly_totals || {};
    const years = Object.keys(yearlyData).sort();
    const values = years.map(year => yearlyData[year]);
    
    if (charts.yearly) {
        charts.yearly.destroy();
    }
    
    charts.yearly = new Chart(ctx, {
        type: 'line',
        data: {
            labels: years,
            datasets: [{
                label: 'Total de CVLI por Ano',
                data: values,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

function createMesorregiaoChart() {
    const ctx = document.getElementById('mesorregiao-chart');
    if (!ctx) return;
    
    const mesorregiaoData = chartsData.mesorregiao_yearly || {};
    const mesorregioes = Object.keys(mesorregiaoData);
    
    const totals = mesorregioes.map(mesorregiao => {
        const yearData = mesorregiaoData[mesorregiao];
        return Object.values(yearData).reduce((sum, val) => sum + val, 0);
    });
    
    if (charts.mesorregiao) {
        charts.mesorregiao.destroy();
    }
    
    const colors = [
        '#667eea', '#764ba2', '#f093fb', '#4facfe',
        '#43e97b', '#fa709a', '#fee140'
    ];
    
    charts.mesorregiao = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: mesorregioes,
            datasets: [{
                label: 'Total de CVLI por Mesorregião',
                data: totals,
                backgroundColor: colors.slice(0, mesorregioes.length),
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

function createCrimeTypeChart() {
    const ctx = document.getElementById('crime-type-chart');
    if (!ctx) return;
    
    const crimeTypes = chartsData.crime_type_totals || {};
    const labels = Object.keys(crimeTypes);
    const values = Object.values(crimeTypes);
    
    if (charts.crimeType) {
        charts.crimeType.destroy();
    }
    
    charts.crimeType = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: [
                    '#667eea', '#764ba2', '#f093fb', '#4facfe',
                    '#43e97b', '#fa709a', '#fee140', '#30cfd0'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right'
                }
            }
        }
    });
}

function createGenderChart() {
    const ctx = document.getElementById('gender-chart');
    if (!ctx) return;
    
    const genderData = chartsData.demographic_data?.genero || {};
    const labels = Object.keys(genderData);
    const values = Object.values(genderData);
    
    if (charts.gender) {
        charts.gender.destroy();
    }
    
    charts.gender = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: ['#667eea', '#f093fb', '#43e97b']
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

function createRaceChart() {
    const ctx = document.getElementById('race-chart');
    if (!ctx) return;
    
    const raceData = chartsData.demographic_data?.raca || {};
    const labels = Object.keys(raceData);
    const values = Object.values(raceData);
    
    if (charts.race) {
        charts.race.destroy();
    }
    
    charts.race = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Distribuição por Raça',
                data: values,
                backgroundColor: '#764ba2'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true
                }
            }
        }
    });
}

function createWeaponChart() {
    const ctx = document.getElementById('weapon-chart');
    if (!ctx) return;
    
    const weaponData = chartsData.demographic_data?.meio_empregado || {};
    const labels = Object.keys(weaponData);
    const values = Object.values(weaponData);
    
    if (charts.weapon) {
        charts.weapon.destroy();
    }
    
    charts.weapon = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Meio Empregado',
                data: values,
                backgroundColor: '#667eea'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    beginAtZero: true
                }
            }
        }
    });
}
