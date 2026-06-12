import requests
import pandas as pd

# Configuration
INEGI_TOKEN = 'bfd5ac19-ed03-4063-80e1-5746b0c6101e'  # Replace with actual token

def search_denue_businesses(lat, lon, radius_meters=5000, keyword='manufactura'):
    """
    Queries INEGI DENUE API for businesses near a specific coordinate.
    
    Endpoint: https://www.inegi.org.mx/app/api/denue/v1/consulta/buscar/{condicion}/{coordenadas}/{radio}/{token}
    """
    coords = f"{lat},{lon}"
    url = f"https://www.inegi.org.mx/app/api/denue/v1/consulta/buscar/{keyword}/{coords}/{radius_meters}/{INEGI_TOKEN}"
    
    try:
        response = requests.get(url)
        # Note: INEGI sometimes returns 200 even with invalid tokens, but with an error message in JSON
        response.raise_for_status()
        
        data = response.json()
        
        if isinstance(data, dict) and 'error' in data:
            print(f"API Error: {data['error']}")
            return pd.DataFrame()
            
        if not data:
            print("No businesses found in the specified area.")
            return pd.DataFrame()
            
        # Parse relevant fields
        # DENUE fields: Nombre, Latitud, Longitud, etc.
        df = pd.DataFrame(data)
        
        # Selecting and renaming columns for consistency
        cols_to_keep = ['Nombre', 'Latitud', 'Longitud', 'Clase_actividad']
        df_clean = df[cols_to_keep].copy()
        df_clean.columns = ['business_name', 'latitude', 'longitude', 'activity_class']
        
        return df_clean
        
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to INEGI API: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # Coordinates for Mérida, Yucatán (Center)
    MERIDA_LAT = 20.96737
    MERIDA_LON = -89.62375
    
    print("Searching for manufacturing/logistics businesses in Mérida (5km radius)...")
    # Using 'manufactura' as keyword. For logistics, could use 'transporte'
    df_businesses = search_denue_businesses(MERIDA_LAT, MERIDA_LON, keyword='todos')
    
    if not df_businesses.empty:
        print(f"Found {len(df_businesses)} businesses.")
        print(df_businesses.head())
    else:
        print("Note: Ensure you have a valid INEGI token to get results.")
