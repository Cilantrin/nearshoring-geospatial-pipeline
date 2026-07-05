import pandas as pd
import geopandas as gpd
from shapely import wkt
from sqlalchemy import create_engine
import os

def create_nearshoring_gold_view(denue_silver="data/silver/denue_silver.parquet", ookla_silver="data/silver/ookla_silver.parquet"):
    """
    Gold Layer: Performs the heavy Point-in-Polygon spatial join to merge
    Business data (INEGI) with local Internet Performance (Ookla).
    """
    print("Initializing Gold Layer Aggregations...")
    
    if not os.path.exists(denue_silver) or not os.path.exists(ookla_silver):
        print("Silver layer datasets missing. Cannot build Gold layer.")
        return None
        
    print("Loading Silver Data...")
    df_denue = pd.read_parquet(denue_silver)
    df_ookla = pd.read_parquet(ookla_silver)
    
    print("Converting to GeoDataFrames...")
    # Convert Denue coordinates back to geometry (Parquet may store them as WKB or WKT)
    if 'geometry' in df_denue.columns:
        # If it was saved using geopandas to_parquet, it reads back as a GeoDataFrame 
        # But if saved using standard pandas, we parse it.
        # Geopandas to_parquet handles the geometry column natively!
        gdf_denue = gpd.read_parquet(denue_silver)
    else:
        # Fallback
        gdf_denue = gpd.GeoDataFrame(df_denue, geometry=gpd.points_from_xy(df_denue['longitud'], df_denue['latitud']), crs="EPSG:4326")
        
    # Ookla: Parse the WKT tile boundaries
    if 'geometry' not in df_ookla.columns and 'tile' in df_ookla.columns:
        print("Parsing Ookla WKT geometries...")
        df_ookla['geometry'] = df_ookla['tile'].apply(wkt.loads)
        
    gdf_ookla = gpd.GeoDataFrame(df_ookla, geometry='geometry', crs="EPSG:4326")
    
    # 1. Spatial Join: Which Ookla tile does each business fall into?
    print(f"Executing Spatial Join for {len(gdf_denue)} businesses and {len(gdf_ookla)} network tiles...")
    # This matches the points (businesses) to the polygons (internet performance tiles)
    gold_gdf = gpd.sjoin(gdf_denue, gdf_ookla, how="inner", predicate="intersects")
    
    print(f"Spatial join complete! Resulting rows: {len(gold_gdf)}")
    
    # 2. Add derived business logic / aggregation
    # e.g., Filter for high-speed ready nearshoring zones (e.g., > 100 Mbps)
    # This is useful for PowerBI slicing.
    if 'avg_d_mbps' in gold_gdf.columns:
        gold_gdf['infrastructure_readiness'] = gold_gdf['avg_d_mbps'].apply(
            lambda x: 'High' if x > 100 else ('Medium' if x > 50 else 'Low')
        )
        
    # Save the finalized Gold dataset
    output_path = "data/gold/nearshoring_gold.parquet"
    print(f"Saving final Gold dataset to {output_path}...")
    gold_gdf.to_parquet(output_path, index=False)
    
    return gold_gdf

def load_to_postgis(gold_gdf):
    """
    Loads the highly optimized Gold dataset into PostGIS for Power BI DirectQuery.
    """
    print("Connecting to PostGIS...")
    try:
        # Connection string matches the docker-compose setup
        engine = create_engine('postgresql+psycopg2://airflow:airflow@localhost:5432/airflow')
        
        print("Writing to PostGIS table 'business_infrastructure_gold'...")
        # Note: to_postgis is a GeoPandas method that handles spatial types
        gold_gdf.to_postgis("business_infrastructure_gold", engine, if_exists='replace', index=False)
        print("Successfully loaded to database.")
    except Exception as e:
        print(f"Could not write to PostGIS (ensure Docker container is running): {e}")

if __name__ == "__main__":
    final_gdf = create_nearshoring_gold_view()
    if final_gdf is not None:
        print(final_gdf.head())
        # load_to_postgis(final_gdf)
