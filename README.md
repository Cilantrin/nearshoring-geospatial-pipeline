# Geospatial Analysis: Economic Growth vs. Digital Connectivity (Mexico)

## Project Overview
This project aims to build an automated ETL/ELT pipeline to analyze the gap between economic growth (driven by nearshoring) and the capacity of local telecommunications infrastructure in Mexico, with a specific focus on the state of Yucatán.

By crossing macroeconomic data, business density, and network performance, we provide insights into where infrastructure investments are most critical to sustain economic expansion.

## Tech Stack
- **Language:** Python 3.9+ (requests, pandas, geopandas, pyarrow, fsspec, s3fs)
- **Orchestration:** Apache Airflow
- **Database:** PostgreSQL + PostGIS (Spatial Storage)
- **Visualization:** Power BI
- **Data Format:** Parquet (for high-volume spatial data)

## Data Sources
1. **World Bank API:** Macroeconomic indicators (GDP, Foreign Direct Investment).
2. **INEGI DENUE API:** Real-time business location and industry classification.
3. **Ookla Open Data:** Global fixed and mobile network performance (Tiles in Parquet format).

## Project Structure
```text
├── src/
│   ├── extractors/          # Data ingestion modules
│   │   ├── world_bank_extractor.py  # World Bank API client
│   │   ├── inegi_denue_extractor.py # INEGI DENUE API client
│   │   └── ookla_extractor.py       # Ookla S3 Parquet loader
│   ├── utils/               # Shared helper functions
│   └── transformation/      # (Upcoming) PostGIS/GeoPandas logic
├── requirements.txt         # Project dependencies
└── README.md                # Project documentation
```

## Getting Started

### 1. Prerequisites
Ensure you have Python installed. It is recommended to use a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Installation
Install the required libraries:
```bash
pip install -r requirements.txt
```

### 3. Configuration
For the INEGI extractor, you need an API token. 
1. Get your token at: [INEGI API Site](https://www.inegi.org.mx/servicios/api_denue.html).
2. Update the `INEGI_TOKEN` variable in `src/extractors/inegi_denue_extractor.py` or set it as an environment variable (recommended for production).

## Usage

### Run World Bank Extractor
```bash
python src/extractors/world_bank_extractor.py
```
*Outputs a DataFrame with Mexico's GDP and FDI for the last 5 years.*

### Run INEGI DENUE Extractor
```bash
python src/extractors/inegi_denue_extractor.py
```
*Queries businesses within a 5km radius of Mérida center.*

### Run Ookla Extractor
```bash
python src/extractors/ookla_extractor.py
```
*Reads a sample Parquet file from Ookla's public S3 bucket and displays network metrics (Latency/Speed).*

## Next Steps (Roadmap)
- [ ] **Data Lake Ingestion:** Save raw JSON/Parquet to an S3/Local storage layer (Bronze).
- [ ] **Spatial Transformation:** Use GeoPandas to map DENUE points to Ookla tiles.
- [ ] **Database Loading:** Upsert cleaned data into PostGIS tables.
- [ ] **Airflow DAG:** Orchestrate the full workflow with daily/monthly refreshes.

## Contribution Standards
- Follow **PEP 8** for Python code.
- Ensure all extractor functions are modular and return `pandas.DataFrame`.
- Use docstrings for all functions to maintain the documentation.
