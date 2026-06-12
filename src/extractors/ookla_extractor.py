import pandas as pd
import pyarrow.parquet as pq
import fsspec

def download_ookla_sample():
    """
    Downloads a sample of Parquet data from Ookla Open Data.
    Uses fsspec and pyarrow to read only a portion of the file,
    avoiding downloading the entire dataset (which can be >300MB).
    """
    url = "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=fixed/year=2024/quarter=1/2024-01-01_performance_fixed_tiles.parquet"
    
    print(f"Attempting to read Parquet sample from: {url}")
    
    try:
        # Use fsspec to open the remote file
        fs = fsspec.filesystem('https')
        with fs.open(url) as f:
            # Open the Parquet file with pyarrow to access metadata and row groups
            parquet_file = pq.ParquetFile(f)
            
            print(f"File metadata: {parquet_file.metadata.num_rows} total rows, {parquet_file.metadata.num_row_groups} row groups.")
            print("Reading the first row group as a sample...")
            
            # Read only the first row group to avoid a massive download
            # We also specify the columns we care about
            relevant_cols = ['avg_d_kbps', 'avg_u_kbps', 'avg_lat_ms']
            df = parquet_file.read_row_group(0, columns=relevant_cols).to_pandas()
        
        print("\nSuccessfully loaded Ookla Data sample.")
        print(f"Rows in sample row group: {len(df)}")
        
        print("\nPreview of performance metrics:")
        print(df.head())
        
        return df
        
    except Exception as e:
        print(f"Error accessing Ookla Parquet file: {e}")
        print("Tip: Ensure 'pyarrow', 'fsspec', and 's3fs' are installed.")
        return pd.DataFrame()

if __name__ == "__main__":
    df_ookla = download_ookla_sample()
