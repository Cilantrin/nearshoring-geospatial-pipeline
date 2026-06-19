import pandas as pd
import requests
import zipfile
import io
import os

# Configuration for nationwide DENUE download
# This is the typical structure for the national bulk download from INEGI
DENUE_NATIONWIDE_URL = "https://www.inegi.org.mx/contenidos/masiva/denue/denue_00_csv.zip"

def download_and_extract_denue(url=DENUE_NATIONWIDE_URL, extract_dir="denue_data"):
    """
    Downloads the nationwide DENUE bulk zip file and extracts it.
    Warning: This is a large file (~500MB+ zip, ~1.5GB+ extracted CSV).
    """
    if not os.path.exists(extract_dir):
        os.makedirs(extract_dir)
        
    print(f"Downloading DENUE nationwide data from {url}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        print("Extracting ZIP file...")
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            z.extractall(extract_dir)
            # Find the actual CSV file inside the extracted directory
            # Usually inside a 'conjunto_de_datos' folder
            for root, dirs, files in os.walk(extract_dir):
                for file in files:
                    if file.endswith('.csv') and 'denue' in file.lower():
                        csv_path = os.path.join(root, file)
                        print(f"Found dataset: {csv_path}")
                        return csv_path
    except Exception as e:
        print(f"Error downloading/extracting DENUE: {e}")
        return None

def process_denue_data(csv_path):
    """
    Reads the massive DENUE CSV and extracts the useful columns for the dashboard.
    """
    print(f"Loading {csv_path} (This may take a while...)")
    
    # We define the columns we want to keep to reduce memory footprint
    cols_to_keep = [
        'clee', 'id', 'nom_estab', 'raz_social', 'nombre_act', 'per_ocu', 
        'tipo_vial', 'nom_vial', 'numero_ext', 'numero_int', 'nomb_asent',
        'cp', 'cve_ent', 'cve_mun', 'cve_loc', 'latitud', 'longitud', 'tipocencom'
    ]
    
    # INEGI sometimes has different capitalizations, so we read headers first
    # Or we can just read the whole thing if RAM allows it (usually ~1.5GB, easily fits in modern RAM)
    # But using chunking is safer
    
    chunk_size = 500000
    df_list = []
    
    # Read the first row to get actual column names
    try:
        sample_df = pd.read_csv(csv_path, nrows=1, encoding='latin1') # INEGI files are usually latin1/ISO-8859-1
        actual_cols = sample_df.columns.tolist()
        
        # Map our desired columns to whatever case they appear in the CSV
        actual_cols_lower = [c.lower() for c in actual_cols]
        usecols = [c for c, c_lower in zip(actual_cols, actual_cols_lower) if c_lower in cols_to_keep or any(keyword in c_lower for keyword in ['clee', 'id', 'nombre', 'razon_social', 'clase_actividad', 'estrato', 'cp', 'colonia', 'latitud', 'longitud', 'tipo'])]
        
        print(f"Selected {len(usecols)} columns based on mapping.")
        
        for chunk in pd.read_csv(csv_path, usecols=usecols, encoding='latin1', chunksize=chunk_size, low_memory=False):
            # Optional: Filter for specific industries if needed, or keep all
            # For nearshoring, we might keep manufacturing, logistics, tech.
            # Example: chunk = chunk[chunk['nombre_act'].str.contains('manufactur|transporte', case=False, na=False)]
            df_list.append(chunk)
            print(f"Processed {len(df_list) * chunk_size} rows...")
            
        final_df = pd.concat(df_list, ignore_index=True)
        print(f"\nSuccessfully loaded {len(final_df)} businesses.")
        
        return final_df
        
    except Exception as e:
        print(f"Error parsing CSV: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    # 1. Download data (Uncomment to execute real download)
    # csv_file = download_and_extract_denue()
    
    # For now, we simulate finding the local CSV if already downloaded
    csv_file = "denue_data/conjunto_de_datos/denue_inegi_00_.csv"
    
    if not os.path.exists(csv_file):
        print(f"Local file {csv_file} not found. Please uncomment the download function or place the bulk CSV in this path.")
    else:
        df_denue = process_denue_data(csv_file)
        if not df_denue.empty:
            print("Preview of processed DENUE data:")
            print(df_denue.head())
            
            # Save as Parquet for high performance in PowerBI
            output_path = "denue_mexico_processed.parquet"
            print(f"Saving optimized dataset to {output_path}...")
            df_denue.to_parquet(output_path, index=False)
            print("Done!")

