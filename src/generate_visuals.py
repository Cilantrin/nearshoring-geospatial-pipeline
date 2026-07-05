import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
import os

def generate_visuals():
    print("Generating Visualizations for the Document...")
    
    # Ensure output directory exists
    os.makedirs('visuals_for_document', exist_ok=True)
    
    # 1. Load Gold Data
    df_gold = pd.read_parquet('data/gold/nearshoring_gold.parquet')
    
    # Set a nice style for the charts
    plt.style.use('ggplot')
    
    # --- CHART 1: Readiness Distribution ---
    print("Creating Readiness Distribution Bar Chart...")
    plt.figure(figsize=(8, 6))
    readiness_counts = df_gold['infrastructure_readiness'].value_counts()
    
    # Reorder to High, Medium, Low if all exist
    order = ['High', 'Medium', 'Low']
    readiness_counts = readiness_counts.reindex([x for x in order if x in readiness_counts.index])
    
    colors = {'High': '#2ecc71', 'Medium': '#f1c40f', 'Low': '#e74c3c'}
    bars = plt.bar(readiness_counts.index, readiness_counts.values, color=[colors[x] for x in readiness_counts.index])
    
    plt.title('Infrastructure Readiness of Industrial Businesses in Mérida', fontsize=14, fontweight='bold')
    plt.xlabel('Readiness Status', fontsize=12)
    plt.ylabel('Number of Businesses', fontsize=12)
    
    # Add values on top of bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 1, int(yval), ha='center', va='bottom', fontsize=11)
        
    plt.tight_layout()
    plt.savefig('visuals_for_document/1_readiness_distribution.png', dpi=300)
    plt.close()
    
    # --- CHART 2: Geospatial Map ---
    print("Creating Geospatial Map...")
    # Convert to GeoDataFrame for easy plotting
    gdf = gpd.GeoDataFrame(df_gold, geometry=gpd.points_from_xy(df_gold.longitud, df_gold.latitud))
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Plot each category with its color
    for status, color in colors.items():
        subset = gdf[gdf['infrastructure_readiness'] == status]
        if not subset.empty:
            subset.plot(ax=ax, color=color, label=f'{status} Readiness', markersize=50, alpha=0.8, edgecolor='black', linewidth=0.5)
            
    plt.title('Geospatial Distribution of Business Infrastructure Readiness', fontsize=14, fontweight='bold')
    plt.xlabel('Longitude', fontsize=12)
    plt.ylabel('Latitude', fontsize=12)
    plt.legend(title="Status")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig('visuals_for_document/2_geospatial_map.png', dpi=300)
    plt.close()

    # --- CHART 3: Macroeconomic Trends (World Bank) ---
    print("Creating Macroeconomic Trend Chart...")
    wb_data_text = ""
    if os.path.exists('data/bronze/world_bank_mexico_curated.csv'):
        df_wb = pd.read_csv('data/bronze/world_bank_mexico_curated.csv')
        df_wb = df_wb.sort_values('year')
        
        fig, ax1 = plt.subplots(figsize=(10, 6))
        
        # Plot FDI on primary y-axis
        color1 = '#3498db'
        ax1.set_xlabel('Year', fontsize=12)
        ax1.set_ylabel('FDI Net Inflows (USD Billions)', color=color1, fontsize=12)
        # Convert to billions for readability
        ax1.plot(df_wb['year'], df_wb['fdi_net_inflows_usd'] / 1e9, color=color1, marker='o', linewidth=2)
        ax1.tick_params(axis='y', labelcolor=color1)
        
        # Plot GDP on secondary y-axis
        ax2 = ax1.twinx()
        color2 = '#e67e22'
        ax2.set_ylabel('GDP (USD Trillions)', color=color2, fontsize=12)
        # Convert to trillions for readability
        ax2.plot(df_wb['year'], df_wb['gdp_current_usd'] / 1e12, color=color2, marker='s', linewidth=2, linestyle='--')
        ax2.tick_params(axis='y', labelcolor=color2)
        
        plt.title('Mexico Macroeconomic Context: FDI and GDP Growth', fontsize=14, fontweight='bold')
        fig.tight_layout()
        plt.savefig('visuals_for_document/3_macro_trends.png', dpi=300)
        plt.close()
    
    print("All visualizations saved successfully in 'visuals_for_document/' directory!")

if __name__ == '__main__':
    generate_visuals()
