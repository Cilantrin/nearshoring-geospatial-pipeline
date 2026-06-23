import requests
import pandas as pd
import os

# Configuration
INEGI_TOKEN = 'bfd5ac19-ed03-4063-80e1-5746b0c6101e'

def search_denue_businesses(lat, lon, radius_meters=5000, keyword='todos'):
    """
    Queries INEGI DENUE API for businesses near a specific coordinate.
    """
    coords = f"{lat},{lon}"
    url = f"https://www.inegi.org.mx/app/api/denue/v1/consulta/buscar/{keyword}/{coords}/{radius_meters}/{INEGI_TOKEN}"

    print(f"Querying DENUE API for '{keyword}' within {radius_meters}m of {coords}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()

        if isinstance(data, dict) and 'error' in data:
            print(f"API Error for '{keyword}': {data['error']}")
            return pd.DataFrame()

        if not data:
            print(f"No businesses found for '{keyword}'.")
            return pd.DataFrame()

        df = pd.DataFrame(data)
        
        # Standardize column names to lowercase for downstream layers
        df.columns = [str(c).lower().strip() for c in df.columns]
        
        # Ensure lat/lon are floats
        if 'longitud' in df.columns and 'latitud' in df.columns:
            df['longitud'] = pd.to_numeric(df['longitud'], errors='coerce')
            df['latitud'] = pd.to_numeric(df['latitud'], errors='coerce')
            
        return df

    except Exception as e:
        print(f"Error connecting to INEGI API: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Coordinates for Mérida, Yucatán (Center)
    MERIDA_LAT = 20.96737
    MERIDA_LON = -89.62375

    print("Running INEGI Extractor (API Mode) for Mérida, Yucatán...")
    
    # We query for manufacturing, logistics/transport, and warehousing to get rich data
    keywords = ['manufactura', 'transporte', 'almacenamiento']
    dfs = []
    
    for kw in keywords:
        df_kw = search_denue_businesses(MERIDA_LAT, MERIDA_LON, radius_meters=5000, keyword=kw)
        if not df_kw.empty:
            dfs.append(df_kw)
            
    if dfs:
        df_final = pd.concat(dfs, ignore_index=True)
        # Deduplicate by business ID 'id'
        if 'id' in df_final.columns:
            df_final = df_final.drop_duplicates(subset=['id'])
            
        print(f"Found {len(df_final)} unique businesses.")
        print(df_final.head())
        
        # Save as Parquet for downstream processing (Bronze)
        output_path = "denue_mexico_processed.parquet"
        print(f"Saving optimized dataset to {output_path}...")
        df_final.to_parquet(output_path, index=False)
        print("Done!")
    else:
        print("No business data retrieved.")


