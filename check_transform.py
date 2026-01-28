import pandas as pd
from pyproj import Transformer
import numpy as np

def check():
    file_path = 'coordinates1.xlsx'
    print(f"Loading {file_path}...")
    df = pd.read_excel(file_path)
    
    print("Columns:", df.columns.tolist())
    
    # Check data types
    print("\nData Types:")
    print(df.dtypes)
    
    # Use the columns we know exist
    y_col = 'Y'
    x_col = 'X'
    
    # Sample data
    print("\nFirst 5 rows inputs:")
    print(df[[y_col, x_col]].head())
    
    # Transform
    transformer = Transformer.from_crs("epsg:5514", "epsg:4326", always_xy=True)
    
    # Ensure values are float
    y_vals = pd.to_numeric(df[y_col], errors='coerce').values
    x_vals = pd.to_numeric(df[x_col], errors='coerce').values
    
    # Logic from app
    input_y = -y_vals
    input_x = -x_vals
    
    print(f"\nTransforming {len(df)} points...")
    lons, lats = transformer.transform(input_y, input_x)
    
    # Check uniqueness
    print(f"\nUnique Longitudes: {len(np.unique(lons))}")
    print(f"Unique Latitudes: {len(np.unique(lats))}")
    
    print("\nFirst 5 rows outputs:")
    for i in range(5):
        print(f"Row {i}: In({y_vals[i]}, {x_vals[i]}) -> Out({lons[i]}, {lats[i]})")

if __name__ == "__main__":
    check()
