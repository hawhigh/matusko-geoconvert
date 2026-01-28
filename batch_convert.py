import os
import glob
import pandas as pd
from pyproj import Transformer
import simplekml

def batch_convert():
    # 1. Find all input files that look like 'coordinate*.xlsx'
    files = glob.glob("coordinate*.xlsx")
    files.sort()
    
    if not files:
        print("No 'coordinate*.xlsx' files found!")
        return

    print(f"Found {len(files)} files to process: {files}")

    # Setup the transformer
    transformer = Transformer.from_crs("epsg:5514", "epsg:4326", always_xy=True)

    for file_path in files:
        print(f"\nProcessing {file_path}...")
        
        try:
            df = pd.read_excel(file_path)
            
            # Verify columns
            required_cols = ["Číslo stožáru", "Y", "X"]
            if not all(col in df.columns for col in required_cols):
                print(f"  ❌ Skipping {file_path}: Missing one of {required_cols}")
                continue

            # Convert
            # Note: Negating values for S-JTSK Krovak projection
            lons, lats = transformer.transform(-df["Y"].values, -df["X"].values)
            
            df['WGS84_Latitude'] = lats
            df['WGS84_Longitude'] = lons
            
            # Generate KMZ
            kml = simplekml.Kml()
            for _, row in df.iterrows():
                pnt = kml.newpoint(
                    name=str(row["Číslo stožáru"]),
                    coords=[(row['WGS84_Longitude'], row['WGS84_Latitude'])]
                )
                pnt.description = f"Original Y: {row['Y']}\nOriginal X: {row['X']}"

            # Save
            output_name = file_path.replace(".xlsx", ".kmz")
            kml.savekmz(output_name)
            print(f"  ✅ Saved: {output_name}")
            
        except Exception as e:
            print(f"  ❌ Error processing {file_path}: {e}")

    print("\nBatch conversion complete! 🚀")

if __name__ == "__main__":
    batch_convert()
