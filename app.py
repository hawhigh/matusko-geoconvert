import streamlit as st
import pandas as pd
from pyproj import Transformer
import simplekml
import io

# 🎨 App Configuration & Custom Styling
st.set_page_config(
    page_title="GeoConvert Pro",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Premium Look
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide default header decor */
    header {visibility: hidden;}
    
    /* Hero Section */
    .hero-container {
        text-align: center;
        padding: 4rem 1rem 2rem 1rem;
        max-width: 900px;
        margin: 0 auto;
    }
    
    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #1e293b 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.2;
    }
    
    .hero-subtitle {
        font-size: 1.25rem;
        color: #64748b;
        margin-bottom: 2.5rem;
        font-weight: 400;
        line-height: 1.6;
    }

    /* Uploader Customization */
    [data-testid="stFileUploader"] {
        max-width: 700px;
        margin: 0 auto;
        padding: 2rem;
        border-radius: 16px;
        background: #f8fafc;
        border: 2px dashed #cbd5e1;
    }
    
    /* Feature Cards */
    .features-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 2rem;
        margin-top: 4rem;
        padding: 0 1rem;
    }
    
    .feature-card {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s;
        text-align: left;
        border: 1px solid #f1f5f9;
    }
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05);
    }
    .feature-icon {
        font-size: 2rem;
        margin-bottom: 1rem;
        display: inline-block;
        padding: 10px;
        background: #eff6ff;
        border-radius: 12px;
    }
    .feature-title {
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.5rem;
        font-size: 1.1rem;
    }
    .feature-text {
        color: #64748b;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    
    /* Application UI */
    .app-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding-bottom: 2rem;
        border-bottom: 1px solid #e2e8f0;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Helper function
def get_index(options, key_fragments):
    for i, opt in enumerate(options):
        for key in key_fragments:
            if key.lower() == opt.lower() or key.lower() in opt.lower().split():
                return i
    return 0

# 📤 View Logic
if 'uploaded_files' not in st.session_state:
    st.session_state.uploaded_files = None

uploaded_files = st.file_uploader("Drop your files here", type=['csv', 'xlsx'], accept_multiple_files=True, label_visibility="collapsed")

if not uploaded_files:
    # 🏠 LANDING PAGE (Empty State)
    st.markdown("""
        <div class="hero-container">
            <div class="hero-title">Spatial Data Converter.<br>Simplified.</div>
            <div class="hero-subtitle">
                Instantly convert S-JTSK coordinates to WGS84. <br>
                Visualize on Google Maps/Earth with zero friction.
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Feature Grid
    st.markdown("""
        <div class="features-grid">
            <div class="feature-card">
                <div class="feature-icon">🚀</div>
                <div class="feature-title">Batch Processing</div>
                <div class="feature-text">Upload multiple Excel or CSV files at once. We merge and process them instantly.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🗺️</div>
                <div class="feature-title">Smart Mapping</div>
                <div class="feature-text">Visualize your infrastructure on an interactive map immediately after conversion.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">📱</div>
                <div class="feature-title">Google Integration</div>
                <div class="feature-text">Get direct links to Google Maps and KMZ exports for Google Earth Pro.</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

else:
    # 📱 DASHBOARD (App State)
    st.markdown("""
        <div class="app-header">
            <h2 style="margin:0; color:#1e293b;">🛠️ Workspace</h2>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 3])
    
    # ... logic continues below ...
    
    # Read and Merge Files
    try:
        all_dfs = []
        for uploaded_file in uploaded_files:
            try:
                if uploaded_file.name.endswith('.csv'):
                    temp_df = pd.read_csv(uploaded_file)
                else:
                    temp_df = pd.read_excel(uploaded_file)
                
                # Add source column
                temp_df['Source_File'] = uploaded_file.name
                all_dfs.append(temp_df)
                
            except Exception as e:
                st.toast(f"Skipped {uploaded_file.name}: {e}", icon="⚠️")

        if not all_dfs:
            st.error("No valid files could be read.")
            st.stop()
            
        # Combine all files
        df = pd.concat(all_dfs, ignore_index=True)
            
        # Stats Bar
        st.markdown(f"""
            <div style="background:#f8fafc; padding:1rem; border-radius:8px; border:1px solid #e2e8f0; margin-bottom:2rem; display:flex; gap:2rem;">
                <div><strong>Files:</strong> {len(uploaded_files)}</div>
                <div><strong>Total Points:</strong> {len(df)}</div>
            </div>
        """, unsafe_allow_html=True)

        # 🔧 Column Mapping Section
        with st.expander("⚙️  Column Configuration", expanded=True):
            c1, c2, c3 = st.columns(3)
            cols = list(df.columns)
            
            with c1:
                label_col = st.selectbox("Label/Name", cols, index=0)
            with c2:
                y_i = get_index(cols, ['y', 'east', 'west'])
                y_col = st.selectbox("Y Coordinate (S-JTSK)", cols, index=y_i)
            with c3:
                x_i = get_index(cols, ['x', 'north', 'south'])
                if x_i == y_i and len(cols) > 1: x_i = (y_i + 1) % len(cols)
                x_col = st.selectbox("X Coordinate (S-JTSK)", cols, index=x_i)

        # 🔄 Conversion Action
        st.write("---")
        convert_btn = st.button("🚀 Convert to WGS84 & Visualise", use_container_width=True)

        if convert_btn:
            with st.spinner("Transforming coordinates and generating map..."):
                # EPSG:5514 is S-JTSK
                transformer = Transformer.from_crs("epsg:5514", "epsg:4326", always_xy=True)
                
                # Transform logic
                try:
                    lons, lats = transformer.transform(-df[y_col].values, -df[x_col].values)
                    
                    df['WGS84_Latitude'] = lats
                    df['WGS84_Longitude'] = lons
                    
                    df['Google_Maps_Link'] = df.apply(lambda row: f"https://www.google.com/maps/search/?api=1&query={row['WGS84_Latitude']},{row['WGS84_Longitude']}", axis=1)

                    # Success Message
                    st.success(f"✅ Successfully converted {len(df)} points to WGS84!")
                    
                    # 🗺️ Visualization
                    st.subheader("4. Visualization")
                    tab1, tab2 = st.tabs(["🗺️ Map View", "📋 Data Table (with Links)"])
                    
                    with tab1:
                        st.map(df, latitude='WGS84_Latitude', longitude='WGS84_Longitude', use_container_width=True)
                    
                    with tab2:
                        # Configure column config for clickable links
                        st.dataframe(
                            df[[label_col, y_col, x_col, 'WGS84_Latitude', 'WGS84_Longitude', 'Google_Maps_Link']], 
                            column_config={
                                "Google_Maps_Link": st.column_config.LinkColumn(
                                    "Google Maps",
                                    help="Click to open this point in Google Maps",
                                    validate="^https://www.google.com/maps",
                                    max_chars=100,
                                    display_text="Open 🗺️"
                                )
                            },
                            use_container_width=True
                        )

                    # 💾 KMZ Generation
                    kml = simplekml.Kml()
                    for _, row in df.iterrows():
                        pnt = kml.newpoint(
                            name=str(row[label_col]),
                            coords=[(row['WGS84_Longitude'], row['WGS84_Latitude'])]
                        )
                        pnt.description = f"Original Y: {row[y_col]}\nOriginal X: {row[x_col]}"

                    kmz_buffer = io.BytesIO()
                    kml.savekmz(kmz_buffer)
                    
                    # Download Section
                    st.write("---")
                    st.subheader("5. Downloads & Integration")
                    
                    d_col1, d_col2 = st.columns([1, 1])
                    
                    with d_col1:
                        st.download_button(
                            label="🌍 Download KMZ (Google Earth)",
                            data=kmz_buffer.getvalue(),
                            file_name="Combined_Results.kmz" if len(uploaded_files) > 1 else f"{uploaded_files[0].name.split('.')[0]}_converted.kmz",
                            mime="application/vnd.google-earth.kmz",
                            use_container_width=True
                        )
                        
                    with d_col2:
                         # CSV for Google My Maps
                         csv_buffer = df[[label_col, 'WGS84_Latitude', 'WGS84_Longitude']].to_csv(index=False).encode('utf-8')
                         st.download_button(
                            label="📍 Download CSV (Google My Maps)",
                            data=csv_buffer,
                            file_name="google_maps_import.csv",
                            mime="text/csv",
                            use_container_width=True
                         )

                    # Google Maps Integration Guide
                    with st.expander("📱 How to use with Google Maps Mobile/Web?", expanded=False):
                        st.markdown("""
                        ### Option A: Direct Links
                        Go to the **Data Table** tab above. There is now a **Google Maps** column. Click "Open 🗺️" to navigate to any point immediately.

                        ### Option B: Google "My Maps" (Best to see all points)
                        1. Download the **CSV** file using the button above.
                        2. Go to **[Google My Maps](https://www.google.com/maps/d/)**.
                        3. Create a **New Map**.
                        4. Click **Import** and upload the CSV file.
                        5. Select the Latitude/Longitude columns when asked.
                        6. You can now see all points on Google Maps mobile app (Saved > Maps).
                        """)

                except Exception as e:
                     st.error(f"Transformation Error: {e}. Please check your column selections.")

    except Exception as e:
        st.error(f"Error reading file: {e}")



