import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import os

def clean_denue_bronze(input_path="data/bronze/denue_mexico_processed.parquet", output_path="data/silver/denue_silver.parquet"):
    """
    Silver Layer: Cleans DENUE business data and formats as GeoDataFrame.
    """
    print(f"Reading Bronze DENUE data from {input_path}...")
    if not os.path.exists(input_path):
        print("Bronze DENUE file not found.")
        return None
        
    df = pd.read_parquet(input_path)
    
    # 1. Clean missing coordinates
    df = df.dropna(subset=['latitud', 'longitud'])
    
    # 2. Standardize column names (lowercase, no spaces)
    df.columns = [str(c).lower().strip() for c in df.columns]
    
    # 3. Create Geospatial Geometry (Points)
    # GeoPandas expects (longitude, latitude)
    geometry = [Point(xy) for xy in zip(df['longitud'], df['latitud'])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
    
    print(f"Cleaned {len(gdf)} DENUE records. Saving to Silver layer...")
    gdf.to_parquet(output_path, index=False)
    print("DENUE Silver processing complete.")
    return output_path

def clean_ookla_bronze(input_path="data/bronze/ookla_mexico_q1_2024.parquet", output_path="data/silver/ookla_silver.parquet"):
    """
    Silver Layer: Cleans Ookla tile data.
    Note: It may already be clean from the extractor, but we ensure standardization.
    """
    print(f"Reading Bronze Ookla data from {input_path}...")
    if not os.path.exists(input_path):
        print("Bronze Ookla file not found.")
        return None
        
    # Read Parquet
    # Since Ookla might have 'tile' as WKT or be dropped, let's assume we read it
    df = pd.read_parquet(input_path)
    
    # 1. Standardize metric names
    # (They are usually ok, e.g., avg_d_kbps)
    # 2. Convert kbps to Mbps for easier reporting in Power BI
    if 'avg_d_kbps' in df.columns:
        df['avg_d_mbps'] = df['avg_d_kbps'] / 1000.0
        df['avg_u_mbps'] = df['avg_u_kbps'] / 1000.0
        df = df.drop(columns=['avg_d_kbps', 'avg_u_kbps'])
        
    print(f"Cleaned {len(df)} Ookla tiles. Saving to Silver layer...")
    df.to_parquet(output_path, index=False)
    print("Ookla Silver processing complete.")
    return output_path

def process_silver_layer():
    """
    Orchestrates the Silver Layer cleaning.
    """
    print("Starting Silver Layer Transformation...")
    clean_denue_bronze()
    clean_ookla_bronze()
    print("Silver Layer Transformation Finished.")

if __name__ == "__main__":
    process_silver_layer()
