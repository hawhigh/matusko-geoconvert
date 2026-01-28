import pandas as pd
from pyproj import Transformer
import simplekml
import sys
import os

def convert_sjtsk_to_kmz(input_file, output_file, name_col, y_col, x_col):
    print(f"Reading {input_file}...")
    try:
        if input_file.endswith('.csv'):
            df = pd.read_csv(input_file)
        else:
            df = pd.read_excel(input_file)
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    # Check columns
    for col in [name_col, y_col, x_col]:
        if col not in df.columns:
            print(f"Error: Column '{col}' not found in file. Available columns: {list(df.columns)}")
            return

    print("Converting coordinates...")
    # EPSG:5514 is S-JTSK
    transformer = Transformer.from_crs("epsg:5514", "epsg:4326", always_xy=True)
    
    # Transform (negating inputs as standard for S-JTSK logic in pyproj)
    lons, lats = transformer.transform(-df[y_col].values, -df[x_col].values)
    
    df['WGS84_Latitude'] = lats
    df['WGS84_Longitude'] = lons

    print("Generating KMZ...")
    kml = simplekml.Kml()
    for _, row in df.iterrows():
        pnt = kml.newpoint(
            name=str(row[name_col]),
            coords=[(row['WGS84_Longitude'], row['WGS84_Latitude'])]
        )
        pnt.description = f"Original Y: {row[y_col]}\nOriginal X: {row[x_col]}"

    print(f"Saving to {output_file}...")
    kml.savekmz(output_file)
    print("Done!")

if __name__ == "__main__":
    # You can edit these variables directly if you don't want to use command line args
    FILE_PATH = "coordinates1.xlsx"
    NAME_COLUMN = "Číslo stožáru"
    Y_COLUMN = "Y"
    X_COLUMN = "X"
    OUTPUT_FILE = "converted_coordinates.kmz"

    if len(sys.argv) > 1:
        # Simple argument handling: python cli.py input.xlsx output.kmz
        if len(sys.argv) >= 3:
            FILE_PATH = sys.argv[1]
            OUTPUT_FILE = sys.argv[2]
            # If using CLI args, we assume standard column names or you can modify the script
            # For a more robust CLI, we'd use argparse, but let's keep it simple for now.
        else:
            print("Usage: python cli_convert.py <input_file> <output_file>")
            sys.exit(1)

    convert_sjtsk_to_kmz(FILE_PATH, OUTPUT_FILE, NAME_COLUMN, Y_COLUMN, X_COLUMN)
