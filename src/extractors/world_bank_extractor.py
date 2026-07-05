import requests
import pandas as pd
import time

def get_mexico_curated_indicators(last_n_years=10):
    """
    Fetches curated economic and infrastructure indicators for Mexico from the World Bank API.
    """
    # Curated indicators relevant to Nearshoring and Infrastructure
    indicators = {
        'NY.GDP.MKTP.CD': 'gdp_current_usd',
        'BX.KLT.DINV.CD.WD': 'fdi_net_inflows_usd',
        'NV.IND.MANF.ZS': 'manufacturing_value_added_pct_gdp',
        'NE.TRD.GNFS.ZS': 'trade_pct_gdp',
        'IT.NET.USER.ZS': 'internet_usage_pct_pop',
        'IT.CEL.SETS.P2': 'mobile_subscriptions_per_100',
        'SL.UEM.TOTL.ZS': 'unemployment_pct_labor_force'
    }
    
    all_data = []
    
    for indicator_code, column_name in indicators.items():
        print(f"Fetching {column_name} ({indicator_code})...")
        url = f"https://api.worldbank.org/v2/country/MEX/indicator/{indicator_code}"
        params = {
            'format': 'json',
            'per_page': 100,
            'source': 2 # World Development Indicators
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if len(data) >= 2 and data[1]:
                records = data[1]
                for rec in records:
                    if rec.get('value') is not None:
                        all_data.append({
                            'year': int(rec['date']),
                            'indicator': column_name,
                            'value': float(rec['value'])
                        })
            # Add a small delay to respect API limits
            time.sleep(0.5)
            
        except Exception as e:
            print(f"Error fetching {indicator_code}: {e}")
            
    if not all_data:
        print("No data retrieved from World Bank.")
        return pd.DataFrame()
        
    # Create DataFrame
    df = pd.DataFrame(all_data)
    
    # Pivot to have Years as index and Indicators as columns
    df_pivot = df.pivot(index='year', columns='indicator', values='value').reset_index()
    
    # Filter to the last_n_years based on available data
    max_year = df_pivot['year'].max()
    min_year_threshold = max_year - last_n_years
    df_pivot = df_pivot[df_pivot['year'] >= min_year_threshold].sort_values('year', ascending=False).reset_index(drop=True)
    
    return df_pivot

if __name__ == "__main__":
    print("Extracting World Bank Indicators for Mexico...")
    df_wb = get_mexico_curated_indicators(last_n_years=10)
    
    if not df_wb.empty:
        print("\nData Extraction Successful. Preview:")
        print(df_wb.head())
        
        # Save to raw layer (CSV)
        output_path = "data/bronze/world_bank_mexico_curated.csv"
        df_wb.to_csv(output_path, index=False)
        print(f"\nSaved curated indicators to {output_path}")