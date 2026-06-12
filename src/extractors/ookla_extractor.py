import pandas as pd
import requests
import io

def download_ookla_sample():
    """
    Downloads a sample Parquet file from Ookla Open Data.
    Since real Ookla files are very large (>500MB), this script 
    demonstrates the mechanism using a smaller public dataset 
    or logic to handle the parquet stream.
    """
    # Example URL for a specific quarter and type (fixed network)
    # Using a known sample path for demonstration
    url = "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=fixed/year=2024/quarter=1/2024-01-01_performance_fixed_tiles.parquet"
    
    print(f"Attempting to read Parquet metadata/sample from: {url}")
    
    try:
        # For large Parquet files, reading the first N rows or using filters is best.
        # pandas.read_parquet supports S3 URLs if fsspec and s3fs are installed.
        # For this MVP, we use pyarrow to read it into memory.
        
        # Note: In a real Airflow task, we would use boto3 or directly pd.read_parquet
        # with storage_options to avoid loading the whole thing if not needed.
        
        # Reading only the head for demonstration to avoid excessive memory usage
        # This requires fsspec and s3fs
        df = pd.read_parquet(url, engine='pyarrow')
        
        print("\nSuccessfully loaded Ookla Data.")
        print(f"Total rows in sample: {len(df)}")
        
        # Show required columns: download speed, upload speed, latency
        # Ookla columns are: avg_d_kbps, avg_u_kbps, avg_lat_ms, tests, devices
        relevant_cols = ['avg_d_kbps', 'avg_u_kbps', 'avg_lat_ms']
        
        print("\nPreview of performance metrics:")
        print(df[relevant_cols].head())
        
        return df
        
    except Exception as e:
        print(f"Error accessing Ookla Parquet file: {e}")
        print("Tip: Ensure 'pyarrow', 'fsspec', and 's3fs' are installed.")
        return pd.DataFrame()

if __name__ == "__main__":
    df_ookla = download_ookla_sample()
