import pandas as pd
import pyarrow.parquet as pq
import fsspec
import os

def download_ookla_mexico(year=2024, quarter=1, network_type='fixed'):
    """
    Streams the Ookla Open Data Parquet file and extracts all tiles for Yucatan.
    Raises exceptions on failure to allow Airflow to retry automatically.
    """
    url = f"https://ookla-open-data.s3.amazonaws.com/parquet/performance/type={network_type}/year={year}/quarter={quarter}/{year}-01-01_performance_{network_type}_tiles.parquet"
    print(f"Reading global Ookla data from: {url}")
    
    # Coordinates bounding box for Yucatán, Mexico:
    MIN_TILE_X, MAX_TILE_X = -90.5, -87.0
    MIN_TILE_Y, MAX_TILE_Y = 19.5, 21.7
    
    df_list = []
    
    try:
        fs = fsspec.filesystem('https')
        with fs.open(url) as f:
            parquet_file = pq.ParquetFile(f)
            num_row_groups = parquet_file.metadata.num_row_groups
            print(f"Total row groups in global file: {num_row_groups}. Processing in chunks...")
            
            # Read group by group to save memory and optimize speed
            for i in range(num_row_groups):
                df_coords = parquet_file.read_row_group(i, columns=['tile_x', 'tile_y']).to_pandas()
                
                mask = (
                    (df_coords['tile_x'] >= MIN_TILE_X) & 
                    (df_coords['tile_x'] <= MAX_TILE_X) & 
                    (df_coords['tile_y'] >= MIN_TILE_Y) & 
                    (df_coords['tile_y'] <= MAX_TILE_Y)
                )
                
                num_matches = mask.sum()
                if num_matches > 0:
                    print(f"Group {i+1}/{num_row_groups}: Found {num_matches} tiles in Yucatan. Loading details...")
                    columns_to_read = [
                        'quadkey', 'tile', 'avg_d_kbps', 'avg_u_kbps', 
                        'avg_lat_ms', 'avg_lat_down_ms', 'avg_lat_up_ms', 'tests', 'devices'
                    ]
                    df_metrics = parquet_file.read_row_group(i, columns=columns_to_read).to_pandas()
                    df_filtered = df_metrics[mask].copy()
                    df_list.append(df_filtered)
                else:
                    print(f"Group {i+1}/{num_row_groups}: 0 tiles in Yucatan. Skipping.")
                
            if df_list:
                final_df = pd.concat(df_list, ignore_index=True)
                print(f"\n[INGESTION COMPLETE] Successfully extracted {len(final_df)} tiles for Yucatan.")
                return final_df
            else:
                print("No data found within Yucatan's bounds.")
                return pd.DataFrame()
                
    except Exception as e:
        print(f"Error accessing Ookla Parquet file: {e}")
        # Raising exception so Airflow registers the failure and initiates a retry
        raise

if __name__ == "__main__":
    print("Running robust Ookla Extractor for Yucatán State...")
    df_ookla_mex = download_ookla_mexico(year=2024, quarter=1, network_type='fixed')
    
    if not df_ookla_mex.empty:
        print("\nPreview of Yucatan Ookla data:")
        print(df_ookla_mex.head())
        
        output_file = "data/bronze/ookla_mexico_q1_2024.parquet"
        df_ookla_mex.to_parquet(output_file, index=False)
        print(f"Saved robust dataset to {output_file}")
