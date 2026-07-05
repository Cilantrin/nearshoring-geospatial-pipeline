import requests
import pandas as pd
import time
import os

# Configuration
INEGI_TOKEN = 'bfd5ac19-ed03-4063-80e1-5746b0c6101e'
YUCATAN_STATE_CODE = '31'

def search_denue_by_state(keyword, state_code, start=1, end=1000, max_retries=10):
    """
    Queries INEGI DENUE API for businesses in a specific state using pagination and internal retries.
    """
    url = f"https://www.inegi.org.mx/app/api/denue/v1/consulta/BuscarEntidad/{keyword}/{state_code}/{start}/{end}/{INEGI_TOKEN}"

    print(f"Querying DENUE API for '{keyword}' in State {state_code} (Records {start}-{end})...")
    
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            # The API may return an empty list or string if no more records
            if not response.text.strip():
                return pd.DataFrame()
                
            data = response.json()

            if isinstance(data, dict) and 'error' in data:
                print(f"API Error for '{keyword}': {data['error']}")
                return pd.DataFrame()

            if not data:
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
            print(f"Attempt {attempt + 1}/{max_retries} failed for records {start}-{end}: {e}")
            if attempt < max_retries - 1:
                print("Retrying in 10 seconds to allow DNS/Network to recover...")
                time.sleep(10)
            else:
                print(f"Completely failed to fetch records {start}-{end} after {max_retries} attempts.")
                raise

if __name__ == "__main__":
    print("Running INEGI Extractor (State-Based Pagination Ingestion) for Yucatán State...")
    
    dfs = []
    kw = 'todos'
    print(f"\n--- Extracting all '{kw}' businesses in Yucatán ---")
    start = 1
    end = 1000
    chunk_size = 1000
    
    while True:
        df_chunk = search_denue_by_state(kw, YUCATAN_STATE_CODE, start, end)
        
        if df_chunk.empty:
            print(f"Finished extracting '{kw}'. No more records found.")
            break
            
        dfs.append(df_chunk)
        print(f"Successfully retrieved {len(df_chunk)} records. (Total records retrieved: {sum(len(d) for d in dfs)})")
        
        # If the chunk has fewer records than requested, we've hit the end
        if len(df_chunk) < chunk_size:
            print(f"Reached the last chunk for '{kw}'.")
            break
            
        start += chunk_size
        end += chunk_size
        
        # Brief sleep to respect API rate limits
        time.sleep(2)
                
    if dfs:
        df_universe = pd.concat(dfs, ignore_index=True)
        # Deduplicate by business ID 'id' just in case of pagination overlap
        if 'id' in df_universe.columns:
            df_universe = df_universe.drop_duplicates(subset=['id'])
            
        print(f"\n[INGESTION COMPLETE] Successfully ingested {len(df_universe)} unique businesses across Yucatán.")
        print(df_universe.head())
        
        # Save as Parquet for downstream processing (Bronze)
        output_path = "data/bronze/denue_mexico_processed.parquet"
        print(f"Saving robust state dataset to {output_path}...")
        df_universe.to_parquet(output_path, index=False)
        print("Done!")
    else:
        print("No business data retrieved for the state.")
