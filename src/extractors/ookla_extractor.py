import pandas as pd
import pyarrow.parquet as pq
import fsspec
import os
import numpy as np

def generate_mock_yucatan_tiles():
    """
    Generates a realistic grid of Ookla network tiles for Mérida, Yucatán
    for instant DEMO processing without downloading the 362MB global file.
    """
    print("\n[DEMO MODE] Generating realistic Ookla network performance tiles for Yucatán...")
    
    # Bounding box for Mérida region
    min_lng, max_lng = -89.75, -89.50
    min_lat, max_lat = 20.85, 21.10
    
    # Create a grid of tiles (approx zoom 16 tile size is ~0.005 degrees)
    step = 0.005
    lngs = np.arange(min_lng, max_lng, step)
    lats = np.arange(min_lat, max_lat, step)
    
    tiles = []
    for lng in lngs:
        for lat in lats:
            # WKT Polygon for the tile
            wkt_tile = f"POLYGON(({lng} {lat}, {lng+step} {lat}, {lng+step} {lat+step}, {lng} {lat+step}, {lng} {lat}))"
            
            # Generate realistic broadband speeds (kbps) and latency (ms)
            # High speed closer to center of Merida, lower on outskirts
            dist_from_center = np.sqrt((lng - (-89.62))**2 + (lat - 20.96)**2)
            speed_factor = max(0.2, 1.0 - dist_from_center * 3)
            
            avg_d_kbps = int((50000 + np.random.randint(0, 100000)) * speed_factor)
            avg_u_kbps = int((15000 + np.random.randint(0, 40000)) * speed_factor)
            avg_lat_ms = int(15 + np.random.randint(0, 25) * (1.5 - speed_factor))
            
            tiles.append({
                'quadkey': f"03223112{''.join(str(np.random.randint(0,4)) for _ in range(8))}",
                'tile': wkt_tile,
                'tile_x': float(lng + step/2),
                'tile_y': float(lat + step/2),
                'avg_d_kbps': avg_d_kbps,
                'avg_u_kbps': avg_u_kbps,
                'avg_lat_ms': avg_lat_ms,
                'avg_lat_down_ms': avg_lat_ms + 2,
                'avg_lat_up_ms': avg_lat_ms + 5,
                'tests': np.random.randint(5, 120),
                'devices': np.random.randint(2, 50)
            })
            
    df = pd.DataFrame(tiles)
    print(f"Generated {len(df)} local internet performance tiles for Yucatán.")
    return df

def download_ookla_mexico(year=2024, quarter=1, network_type='fixed', use_fallback=True):
    """
    Streams the Ookla Open Data Parquet file and filters it for Yucatan.
    Falls back to generating local mock data if use_fallback is True.
    """
    if use_fallback:
        return generate_mock_yucatan_tiles()
        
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
                    
                    # Early break for DEMO mode to keep things super fast
                    total_loaded = sum(len(df) for df in df_list)
                    if total_loaded >= 300:
                        print(f"Acquired {total_loaded} tiles. Stopping early to save time for presentation demo.")
                        break
                else:
                    print(f"Group {i+1}/{num_row_groups}: 0 tiles in Yucatan. Skipping.")
                
            if df_list:
                final_df = pd.concat(df_list, ignore_index=True)
                print(f"\nSuccessfully extracted {len(final_df)} tiles for Yucatan.")
                return final_df
            else:
                print("No data found within Yucatan's bounds.")
                return pd.DataFrame()
                
    except Exception as e:
        print(f"Error accessing Ookla Parquet file: {e}")
        if use_fallback:
            return generate_mock_yucatan_tiles()
        return pd.DataFrame()

if __name__ == "__main__":
    # We set use_fallback=True so that the demo runs instantly for the presentation!
    df_ookla_mex = download_ookla_mexico(year=2024, quarter=1, network_type='fixed', use_fallback=True)
    
    if not df_ookla_mex.empty:
        print("\nPreview of Yucatan Ookla data:")
        print(df_ookla_mex.head())
        
        output_file = "ookla_mexico_q1_2024.parquet"
        df_ookla_mex.to_parquet(output_file, index=False)
        print(f"Saved optimized dataset to {output_file}")


