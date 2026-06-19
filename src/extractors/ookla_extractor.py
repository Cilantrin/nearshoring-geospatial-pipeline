import pandas as pd
import pyarrow.parquet as pq
import fsspec
import geopandas as gpd
from shapely import wkt
from shapely.geometry import box

def download_ookla_mexico(year=2024, quarter=1, network_type='fixed'):
    """
    Streams the Ookla Open Data Parquet file and filters it for Mexico's bounding box.
    Extracts all useful performance columns.
    """
    # URL for Ookla Open Data
    url = f"https://ookla-open-data.s3.amazonaws.com/parquet/performance/type={network_type}/year={year}/quarter={quarter}/{year}-01-01_performance_{network_type}_tiles.parquet"
    
    print(f"Reading global Ookla data from: {url}")
    
    # Rough bounding box for Mexico
    # Min Lng, Min Lat, Max Lng, Max Lat
    MEXICO_BBOX = box(-118.4, 14.5, -86.7, 32.7)
    
    fs = fsspec.filesystem('https')
    
    df_list = []
    
    try:
        with fs.open(url) as f:
            parquet_file = pq.ParquetFile(f)
            
            num_row_groups = parquet_file.metadata.num_row_groups
            print(f"Total row groups in global file: {num_row_groups}. Processing in chunks...")
            
            # We want to keep all columns useful for the business dashboard
            columns_to_keep = [
                'quadkey', 'tile', 'avg_d_kbps', 'avg_u_kbps', 
                'avg_lat_ms', 'avg_lat_down_ms', 'avg_lat_up_ms', 'tests', 'devices'
            ]
            
            # Read group by group to save memory
            for i in range(num_row_groups):
                # Read row group
                df_chunk = parquet_file.read_row_group(i, columns=columns_to_keep).to_pandas()
                
                # Convert WKT string to Shapely geometry
                # Note: This can be slow for millions of rows, so we could do a fast regex or string search
                # But to be accurate, we'll parse WKT and use geopandas
                
                # Fast pre-filter: if WKT string indicates coordinates completely outside Mexico, drop it
                # (A rough string filter could be done, but WKT parsing is safer)
                df_chunk['geometry'] = df_chunk['tile'].apply(wkt.loads)
                gdf_chunk = gpd.GeoDataFrame(df_chunk, geometry='geometry', crs="EPSG:4326")
                
                # Spatial filter using the bounding box
                # Intersects is faster than within
                mask = gdf_chunk.intersects(MEXICO_BBOX)
                gdf_filtered = gdf_chunk[mask].copy()
                
                if not gdf_filtered.empty:
                    # Drop the heavy string 'tile' column to save space if needed, 
                    # but we can keep it if PowerBI prefers WKT. We'll keep 'tile' as WKT for PowerBI.
                    gdf_filtered = gdf_filtered.drop(columns=['geometry'])
                    df_list.append(pd.DataFrame(gdf_filtered))
                    
                print(f"Processed group {i+1}/{num_row_groups}. Found {len(gdf_filtered)} tiles in Mexico.")
                
            if df_list:
                final_df = pd.concat(df_list, ignore_index=True)
                print(f"\nSuccessfully extracted {len(final_df)} tiles for Mexico.")
                return final_df
            else:
                print("No data found within Mexico's bounds.")
                return pd.DataFrame()
                
    except Exception as e:
        print(f"Error accessing Ookla Parquet file: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    df_ookla_mex = download_ookla_mexico(year=2024, quarter=1, network_type='fixed')
    
    if not df_ookla_mex.empty:
        print("\nPreview of Mexico Ookla data:")
        print(df_ookla_mex.head())
        
        output_file = "ookla_mexico_q1_2024.parquet"
        df_ookla_mex.to_parquet(output_file, index=False)
        print(f"Saved optimized dataset to {output_file}")

