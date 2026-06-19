import requests
import pandas as pd
import os

def get_all_world_bank_indicators():
    """
    Fetches all available indicators from the World Bank API and returns a DataFrame.
    """
    print("Fetching indicators from World Bank API... (this might take a few seconds)")
    url = "https://api.worldbank.org/v2/indicator"
    # The API contains ~16,000+ indicators. We fetch a large amount per page.
    params = {
        'format': 'json',
        'per_page': 20000 
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if len(data) >= 2:
            indicators_list = data[1]
            # Normalize nested JSON fields (source, topics) into columns
            df = pd.json_normalize(indicators_list)
            return df
        else:
            print("Unexpected API response format.")
            return pd.DataFrame()
    except Exception as e:
        print(f"Error fetching indicators: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    df = get_all_world_bank_indicators()
    if not df.empty:
        # Keep relevant columns for browsing
        # 'id' is the indicator code used in API calls
        cols_to_keep = ['id', 'name', 'sourceNote', 'sourceOrganization', 'source.value']
        # Ensure columns exist before filtering
        available_cols = [c for c in cols_to_keep if c in df.columns]
        df_filtered = df[available_cols]
        
        output_file = "world_bank_indicators.csv"
        df_filtered.to_csv(output_file, index=False)
        print(f"Successfully saved {len(df_filtered)} indicators to {output_file}")
    else:
        print("Failed to retrieve indicators.")
