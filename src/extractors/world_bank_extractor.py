import requests
import pandas as pd
from datetime import datetime

def get_mexico_economic_data(indicator='NY.GDP.MKTP.CD', last_n_years=5):
    """
    Fetches Mexico's economic indicators from the World Bank API.
    
    Default indicator is GDP (Current US$): NY.GDP.MKTP.CD
    FDI indicator (Net inflows): BX.KLT.DINV.CD.WD
    """
    current_year = datetime.now().year
    start_year = current_year - last_n_years
    date_range = f"{start_year}:{current_year}"
    
    url = f"https://api.worldbank.org/v2/country/MEX/indicator/{indicator}"
    params = {
        'format': 'json',
        'date': date_range,
        'per_page': 100
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # World Bank API returns a list where [0] is metadata and [1] is the actual data
        if len(data) < 2 or not data[1]:
            print("No data found for the specified parameters.")
            return pd.DataFrame()
            
        records = data[1]
        
        # Extract date and value
        df = pd.DataFrame(records)[['date', 'value']]
        df['date'] = pd.to_numeric(df['date'])
        df['value'] = pd.to_numeric(df['value'])
        
        # Sort by date for time-series analysis
        df = df.sort_values('date').reset_index(drop=True)
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to World Bank API: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    print("Fetching GDP data for Mexico (last 5 years)...")
    df_gdp = get_mexico_economic_data()
    print(df_gdp)
    
    print("\nFetching FDI data for Mexico (last 5 years)...")
    df_fdi = get_mexico_economic_data(indicator='BX.KLT.DINV.CD.WD')
    print(df_fdi)
