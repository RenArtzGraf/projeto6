# Crime Map Analytics - Ceará Public Safety Dashboard

## Overview

This is a Flask-based web application that visualizes crime data for municipalities in Ceará, Brazil. The system processes historical crime data (CVLI - Crimes Violentos Letais Intencionais) from 2009-2024, aggregates statistics by municipality and mesoregion, and presents the information through an interactive map and analytical dashboards.

The application reads Excel files containing crime records, geocodes municipalities, and provides both geographic visualization using Leaflet maps and statistical analysis through charts. Users can explore crime patterns at different geographic levels (municipality vs. mesoregion) through zoom-based map interactions.

## Recent Changes

**October 23, 2025**:
- Implemented progressive zoom functionality: mesoregion polygons display at zoom < 9, individual municipalities at zoom ≥ 9
- Added GeoManager module for IBGE API integration to download mesoregion GeoJSON boundaries
- Created MesorregionProcessor for regional data aggregation (7 mesoregions: Noroeste, Norte, Metropolitana de Fortaleza, Jaguaribe, Sertões, Centro-Sul, Sul Cearense)
- Upgraded DataCollector to process CVLI 2009-2024 dataset with new column structure (Município, AIS, Natureza, Data, Hora, Dia da Semana, Meio Empregado, Gênero, Idade, Escolaridade, Raça)
- Built tab-based interface (Mapa Interativo + Dashboard de Análises) with Chart.js visualizations
- Added new API endpoints: /api/mesorregioes-geojson, /api/historical-data, /api/charts-data, /api/download-geo-data
- Created interactive dashboard with 6 charts: temporal trends, mesoregion comparison, crime type breakdown, demographic analysis (gender, race, weapon type)

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture

**Framework**: Flask web application with CORS enabled for API access

**Data Processing Pipeline**:
- **DataCollector**: Reads crime data from Excel files (CVLI_2009-2024.xlsx or CVLI_2025.xlsx), processes historical crime records including demographic information (gender, race, weapon type), and geocodes municipalities using a CSV coordinate reference file
- **DataProcessor**: Transforms raw crime data into map-ready format, calculates crime rates and danger levels, and provides location-specific details through API endpoints
- **MesorregionProcessor**: Aggregates municipal data into 7 mesoregions of Ceará, computing regional statistics and demographic breakdowns
- **GeoManager**: Downloads GeoJSON boundary data from IBGE API for mesoregions and manages municipality-to-mesoregion mapping

**Data Flow**:
1. Crime data loaded from Excel files in `data/` directory
2. Coordinates mapped to municipalities via CSV lookup
3. Data aggregated by municipality and mesoregion
4. Results stored as JSON in `data/crime_data.json`
5. API endpoints serve processed data to frontend

**API Endpoints**:
- `GET /api/crime-data` - Returns processed crime data for map visualization
- `GET /api/location/<name>` - Retrieves details for specific municipality
- `POST /api/update-data` - Triggers manual data collection/refresh
- `GET /api/charts-data` - Provides aggregated statistics for dashboard charts
- `GET /api/mesorregioes-geojson` - Returns GeoJSON boundaries for mesoregions

### Frontend Architecture

**Mapping Technology**: Leaflet.js for interactive map rendering

**Multi-View Interface**:
- Tab-based navigation between Map and Dashboard views
- Map view shows municipalities as colored circle markers based on crime rates
- Zoom-based layer switching: mesoregion polygons at low zoom (<9), municipality markers at high zoom
- Sidebar displays search functionality, general statistics, and danger level legend

**Data Visualization**: Chart.js for statistical dashboards showing:
- Yearly crime trends (line chart)
- Crime distribution by mesoregion (bar chart)
- Crime type breakdowns (pie chart)
- Demographic analysis (gender, race, weapon type)

**State Management**:
- Crime data cached in memory after initial API fetch
- Charts lazy-loaded when dashboard tab activated
- Map resize handled on tab switches

### Data Storage

**File-based Storage**:
- Input: Excel files (`CVLI_2009-2024.xlsx`, `CVLI_2025.xlsx`) containing raw crime records
- Reference: `municipios_ce_coords.csv` with latitude/longitude for 184 Ceará municipalities
- Output: `crime_data.json` with processed municipality-level statistics
- GeoJSON: `mesorregioes_ce.json` and `municipios_ce.geojson` for geographic boundaries

**Data Schema** (crime_data.json):
```json
{
  "last_update": "timestamp",
  "source": "data source name",
  "municipalities": [
    {
      "name": "string",
      "lat": float,
      "lon": float,
      "crime_rate": int (0-100),
      "crimes": {
        "CVLI": count,
        "Homicídio": count,
        "Latrocínio": count
      }
    }
  ]
}
```

**Rationale**: File-based storage chosen for simplicity and portability. Excel files are the authoritative source from SSPDS/Supesp. JSON provides fast read access for API responses without database overhead. This approach works well for the dataset size (184 municipalities, 15+ years of data) and read-heavy access pattern.

### Authentication

**Current State**: No authentication implemented - application is publicly accessible

**Security Configuration**: 
- `SECRET_KEY` configured via environment variable with dev fallback
- CORS enabled for all origins (suitable for public data visualization)

**Design Decision**: Authentication omitted as application displays public crime statistics. If admin features (manual data updates) require protection in production, consider adding basic HTTP auth or API key validation for the `/api/update-data` endpoint.

## External Dependencies

### Third-Party APIs

**IBGE Malhas Territoriais API**:
- URL: `https://servicodados.ibge.gov.br/api/v3/malhas/`
- Purpose: Download official GeoJSON boundaries for Brazilian mesoregions
- Used by: `GeoManager.download_mesorregioes_geojson()`
- Format: GeoJSON via `formato=application/vnd.geo+json` parameter

### Python Libraries

**Core Framework**:
- `flask` - Web application framework
- `flask-cors` - Cross-origin resource sharing

**Data Processing**:
- `pandas` - Excel file reading and data manipulation
- `requests` - HTTP client for IBGE API
- `unidecode` - Text normalization for municipality name matching

**Scheduling** (configured but not actively used):
- `apscheduler` - BackgroundScheduler imported but not initialized (prepared for automated data updates)

### Frontend Libraries (CDN)

**Mapping**:
- Leaflet.js 1.9.4 - Interactive map rendering and marker management

**Charting**:
- Chart.js - Statistical visualizations for dashboard

**Base Map Tiles**:
- OpenStreetMap tile server - `https://{s}.tile.openstreetmap.org/`

### Data Sources

**SSPDS/Supesp - Ceará State Public Safety Department**:
- Excel files with crime records (CVLI dataset)
- Fields: Municipality, AIS, Crime Type, Date, Time, Day of Week, Weapon, Gender, Age, Education, Race
- Time range: 2009-2024

**Municipality Coordinates**:
- Custom CSV file mapping 184 Ceará municipalities to lat/lon coordinates
- Required for geocoding since IBGE API provides boundaries but not centroids