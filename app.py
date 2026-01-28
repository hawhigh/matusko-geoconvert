import streamlit as st
import pandas as pd
from pyproj import Transformer
import simplekml
import io
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster

# 🎨 App Configuration & Custom Styling
st.set_page_config(
    page_title="GeoConvert Pro | S-JTSK to WGS84",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Language Dictionary ---
TRANSLATIONS = {
    "EN": {
        "hero_title": "Spatial Data Converter.<br>Simplified.",
        "hero_subtitle": "Instantly convert S-JTSK coordinates to WGS84. <br>Visualize on Google Maps/Earth with zero friction.",
        "upload_label": "Drop your files here",
        "feature_batch": "Batch Processing",
        "feature_batch_desc": "Upload multiple Excel or CSV files at once. We merge and process them instantly.",
        "feature_map": "Smart Mapping",
        "feature_map_desc": "Visualize your infrastructure on an interactive map immediately after conversion.",
        "feature_google": "Google Integration",
        "feature_google_desc": "Get direct links to Google Maps and KMZ exports for Google Earth Pro.",
        "workspace": "🛠️ Workspace",
        "toast_skipped": "Skipped",
        "error_no_files": "No valid files could be read.",
        "stats_files": "Files:",
        "stats_points": "Total Points:",
        "config_col": "⚙️ Column Configuration",
        "lbl_name": "Label/Name",
        "lbl_y": "Y Coordinate (S-JTSK)",
        "lbl_x": "X Coordinate (S-JTSK)",
        "btn_convert": "🚀 Convert to WGS84 & Visualise",
        "transforming": "Transforming coordinates and generating map...",
        "success": "✅ Successfully converted {n} points to WGS84!",
        "vis_header": "4. Visualization",
        "tab_map": "🗺️ Map View",
        "tab_table": "📋 Data Table (with Links)",
        "col_google": "Google Maps",
        "col_google_help": "Click to open this point in Google Maps",
        "col_google_text": "Open 🗺️",
        "dl_header": "5. Downloads & Integration",
        "btn_kmz": "🌍 Download KMZ (Google Earth)",
        "btn_csv": "📍 Download CSV (Google My Maps)",
        "copy_coords": "📋 Copy Coordinates (CSV for Excel)",
        "guide_expander": "📱 How to use with Google Maps Mobile/Web?",
        "guide_content": """
        ### Option A: Direct Links
        Go to the **Data Table** tab above. There is now a **Google Maps** column. Click "Open 🗺️" to navigate to any point immediately.

        ### Option B: Google "My Maps" (Best to see all points)
        1. Download the **CSV** file using the button above.
        2. Go to **[Google My Maps](https://www.google.com/maps/d/)**.
        3. Create a **New Map**.
        4. Click **Import** and upload the CSV file.
        5. Select the Latitude/Longitude columns when asked.
        6. You can now see all points on Google Maps mobile app (Saved > Maps).
        """,
        "error_transform": "Transformation Error: {e}. Please check your column selections.",
        "error_read": "Error reading file: {e}"
    },
    "SK": {
        "hero_title": "Konvertor Priestorových Dát.<br>Jednoducho.",
        "hero_subtitle": "Okamžitá konverzia S-JTSK súradníc na WGS84. <br>Vizualizácia na Google Maps/Earth bez zbytočných krokov.",
        "upload_label": "Sem presuňte vaše súbory",
        "feature_batch": "Hromadné spracovanie",
        "feature_batch_desc": "Nahrajte viacero Excel alebo CSV súborov naraz. Okamžite ich spojíme a spracujeme.",
        "feature_map": "Inteligentná mapa",
        "feature_map_desc": "Zobrazte vašu infraštruktúru na interaktívnej mape ihneď po konverzii.",
        "feature_google": "Google Integrácia",
        "feature_google_desc": "Získajte priame odkazy na Google Maps a KMZ exporty pre Google Earth Pro.",
        "workspace": "🛠️ Pracovný priestor",
        "toast_skipped": "Preskočené",
        "error_no_files": "Nepodarilo sa načítať žiadne platné súbory.",
        "stats_files": "Súbory:",
        "stats_points": "Celkový počet bodov:",
        "config_col": "⚙️ Konfigurácia stĺpcov",
        "lbl_name": "Názov/Označenie",
        "lbl_y": "Súradnica Y (S-JTSK)",
        "lbl_x": "Súradnica X (S-JTSK)",
        "btn_convert": "🚀 Konvertovať na WGS84 a Vizualizovať",
        "transforming": "Transformujem súradnice a generujem mapu...",
        "success": "✅ Úspešne skonvertovaných {n} bodov do WGS84!",
        "vis_header": "4. Vizualizácia",
        "tab_map": "🗺️ Mapa",
        "tab_table": "📋 Tabuľka údajov (s odkazmi)",
        "col_google": "Google Maps",
        "col_google_help": "Kliknite pre otvorenie bodu v Google Maps",
        "col_google_text": "Otvoriť 🗺️",
        "dl_header": "5. Stiahnutie a Integrácia",
        "btn_kmz": "🌍 Stiahnuť KMZ (Google Earth)",
        "btn_csv": "📍 Stiahnuť CSV (Google My Maps)",
        "copy_coords": "📋 Kopírovať súradnice (CSV pre Excel)",
        "guide_expander": "📱 Ako používať s Google Maps (Mobil/Web)?",
        "guide_content": """
        ### Možnosť A: Priame odkazy
        Prejdite na kartu **Tabuľka údajov** vyššie. Nájdete tam stĺpec **Google Maps**. Kliknite na "Otvoriť 🗺️" pre okamžitú navigáciu k bodu.

        ### Možnosť B: Google "My Maps" (Najlepšie pre zobrazenie všetkých bodov)
        1. Stiahnite si **CSV** súbor pomocou tlačidla vyššie.
        2. Prejdite na **[Google My Maps](https://www.google.com/maps/d/)**.
        3. Vytvorte **Novú mapu**.
        4. Kliknite na **Importovať** a nahrajte CSV súbor.
        5. Keď sa opýta, vyberte stĺpce pre Zemepisnú šírku/dĺžku (Latitude/Longitude).
        6. Teraz uvidíte všetky body v mobilnej aplikácii Google Maps (Uložené > Mapy).
        """,
        "error_transform": "Chyba transformácie: {e}. Prosím skontrolujte výber stĺpcov.",
        "error_read": "Chyba pri čítaní súboru: {e}"
    }
}


# --- Sidebar Language Selector ---
with st.sidebar:
    st.title("🌐 Language / Jazyk")
    lang_code = st.radio("Select Language", ["SK", "EN"], horizontal=True, label_visibility="collapsed")
    
    st.markdown("---")
    if lang_code == "EN":
        st.info("Upload Excel/CSV files to convert coordinates.")
    else:
        st.info("Nahrajte Excel/CSV súbory pre konverziu súradníc.")

# Get text based on selection
T = TRANSLATIONS[lang_code]

# Custom CSS for Corporate/Business Look
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Roboto', sans-serif;
        color: #1e293b;
    }
    
    /* Background */
    .stApp {
        background-color: #f1f5f9;
        background-image: linear-gradient(#e2e8f0 1px, transparent 1px), linear-gradient(90deg, #e2e8f0 1px, transparent 1px);
        background-size: 40px 40px;
    }

    /* Hero Section - Business Style */
    .hero-container {
        text-align: center;
        padding: 4rem 1rem 2rem 1rem;
        max-width: 1000px;
        margin: 0 auto;
        background: white;
        border-bottom: 1px solid #cbd5e1;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    
    .hero-title {
        font-size: 2.5rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        margin-bottom: 0.5rem;
        color: #0f172a;
    }
    
    .hero-subtitle {
        font-size: 1.1rem;
        color: #64748b;
        margin-bottom: 0;
        font-weight: 400;
    }

    /* Professional Uploader */
    [data-testid="stFileUploader"] {
        max-width: 800px;
        margin: 2rem auto;
        padding: 2rem;
        border-radius: 4px;
        background: #ffffff;
        border: 1px solid #94a3b8;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
    }
    
    /* Stats Bar (Dashboard Metric Style) */
    .stats-container {
        display: flex; 
        gap: 2rem; 
        background: #1e293b; 
        color: white; 
        padding: 1.5rem; 
        border-radius: 4px; 
        margin-bottom: 2rem;
    }
    
    /* Feature Cards - Grid */
    .features-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1.5rem;
        max-width: 1200px;
        margin: 3rem auto;
        padding: 0 2rem;
    }
    
    .feature-card {
        background: white;
        padding: 2rem;
        border-radius: 4px;
        border-top: 4px solid #3b82f6;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    }
    .feature-icon {
        font-size: 1.5rem;
        margin-bottom: 1rem;
        color: #3b82f6;
    }
    .feature-title {
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 0.5rem;
        color: #1e293b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .feature-text {
        color: #64748b;
        font-size: 0.9rem;
        line-height: 1.5;
    }
    
    /* Corporate Buttons */
    .stButton button {
        background-color: #0f172a; /* Navy Blue */
        color: white;
        border-radius: 4px; /* Sharp corners */
        border: 0;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.85rem;
        transition: background 0.2s;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
    .stButton button:hover {
        background-color: #334155;
        border-color: #334155;
    }
    
    /* Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #e2e8f0;
        border-radius: 4px;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: white;
        border-radius: 4px;
        border: 1px solid #e2e8f0;
        font-weight: 600;
        color: #0f172a;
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

uploaded_files = st.file_uploader(T['upload_label'], type=['csv', 'xlsx'], accept_multiple_files=True, label_visibility="visible")

if not uploaded_files:
    # 🏠 LANDING PAGE (Empty State)
    st.markdown(f"""
        <div class="hero-container">
            <div class="hero-title">{T['hero_title']}</div>
            <div class="hero-subtitle">{T['hero_subtitle']}</div>
        </div>
    """, unsafe_allow_html=True)
    
    # Feature Grid
    st.markdown(f"""
        <div class="features-grid">
            <div class="feature-card">
                <div class="feature-icon">🚀</div>
                <div class="feature-title">{T['feature_batch']}</div>
                <div class="feature-text">{T['feature_batch_desc']}</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🗺️</div>
                <div class="feature-title">{T['feature_map']}</div>
                <div class="feature-text">{T['feature_map_desc']}</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">📱</div>
                <div class="feature-title">{T['feature_google']}</div>
                <div class="feature-text">{T['feature_google_desc']}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

else:
    # 📱 DASHBOARD (App State)
    st.markdown(f"""
        <div class="app-header">
            <h2 style="margin:0; color:#1e293b;">{T['workspace']}</h2>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 3])
    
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
                st.toast(f"{T['toast_skipped']} {uploaded_file.name}: {e}", icon="⚠️")

        if not all_dfs:
            st.error(T['error_no_files'])
            st.stop()
            
        # Combine all files
        df = pd.concat(all_dfs, ignore_index=True)
            
        # Stats Bar (Corporate)
        st.markdown(f"""
            <div class="stats-container">
                <div><span style="display:block; font-size:0.75rem; text-transform:uppercase; opacity:0.7;">{T['stats_files']}</span> <span style="font-size:1.5rem; font-weight:700;">{len(uploaded_files)}</span></div>
                <div><span style="display:block; font-size:0.75rem; text-transform:uppercase; opacity:0.7;">{T['stats_points']}</span> <span style="font-size:1.5rem; font-weight:700;">{len(df)}</span></div>
            </div>
        """, unsafe_allow_html=True)

        # 🔧 Column Mapping Section
        with st.expander(T['config_col'], expanded=True):
            c1, c2, c3 = st.columns(3)
            cols = list(df.columns)
            
            with c1:
                label_col = st.selectbox(T['lbl_name'], cols, index=0)
            with c2:
                y_i = get_index(cols, ['y', 'east', 'west'])
                y_col = st.selectbox(T['lbl_y'], cols, index=y_i)
            with c3:
                x_i = get_index(cols, ['x', 'north', 'south'])
                if x_i == y_i and len(cols) > 1: x_i = (y_i + 1) % len(cols)
                x_col = st.selectbox(T['lbl_x'], cols, index=x_i)

        # 🔄 Conversion Action
        st.write("---")
        convert_btn = st.button(T['btn_convert'], use_container_width=True)

        if convert_btn:
            with st.spinner(T['transforming']):
                # EPSG:5514 is S-JTSK
                transformer = Transformer.from_crs("epsg:5514", "epsg:4326", always_xy=True)
                
                # Transform logic
                try:
                    lons, lats = transformer.transform(-df[y_col].values, -df[x_col].values)
                    
                    df['WGS84_Latitude'] = lats
                    df['WGS84_Longitude'] = lons
                    
                    df['Google_Maps_Link'] = df.apply(lambda row: f"https://www.google.com/maps/search/?api=1&query={row['WGS84_Latitude']},{row['WGS84_Longitude']}", axis=1)

                    # Success Message
                    st.success(T['success'].format(n=len(df)))
                    
                    # 🗺️ Visualization
                    st.subheader(T['vis_header'])
                    tab1, tab2 = st.tabs([T['tab_map'], T['tab_table']])
                    
                    with tab1:
                        # Advanced Folium Map
                        avg_lat = df['WGS84_Latitude'].mean()
                        avg_lon = df['WGS84_Longitude'].mean()
                        
                        m = folium.Map(location=[avg_lat, avg_lon], zoom_start=9)
                        
                        # Add Satellite Tile Layer
                        folium.TileLayer(
                            tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                            attr='Esri',
                            name='Esri Satellite',
                            overlay=False,
                            control=True
                        ).add_to(m)

                        # Marker Cluster for better mobile performance
                        marker_cluster = MarkerCluster().add_to(m)

                        for _, row in df.iterrows():
                            # Create popup content
                            popup_html = f"""
                                <div style="font-family: Inter, sans-serif; font-size: 12px; width: 150px;">
                                    <b>{row[label_col]}</b><br>
                                    Y: {row[y_col]}<br>
                                    X: {row[x_col]}<br>
                                    <a href="{row['Google_Maps_Link']}" target="_blank" style="color: #2563eb; text-decoration: none;">Open Maps 🗺️</a>
                                </div>
                            """
                            
                            folium.Marker(
                                location=[row['WGS84_Latitude'], row['WGS84_Longitude']],
                                popup=folium.Popup(popup_html, max_width=200),
                                icon=folium.Icon(color="blue", icon="info-sign"),
                                tooltip=str(row[label_col])
                            ).add_to(marker_cluster)

                        folium.LayerControl().add_to(m)
                        
                        # Display Map
                        st_folium(m, width="100%", height=500, use_container_width=True)
                    
                    with tab2:
                        # Add a "Copy Code" block for easy copying of all data
                        st.caption(T.get('copy_coords', "Copy Data"))
                        st.code(df[[label_col, 'WGS84_Latitude', 'WGS84_Longitude']].to_csv(index=False), language="csv")
                        
                        # Existing dataframe view
                        st.dataframe(
                            df[[label_col, y_col, x_col, 'WGS84_Latitude', 'WGS84_Longitude', 'Google_Maps_Link']], 
                            column_config={
                                "Google_Maps_Link": st.column_config.LinkColumn(
                                    T['col_google'],
                                    help=T['col_google_help'],
                                    validate="^https://www.google.com/maps",
                                    max_chars=100,
                                    display_text=T['col_google_text']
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
                    st.subheader(T['dl_header'])
                    
                    d_col1, d_col2 = st.columns([1, 1])
                    
                    with d_col1:
                        st.download_button(
                            label=T['btn_kmz'],
                            data=kmz_buffer.getvalue(),
                            file_name="Combined_Results.kmz" if len(uploaded_files) > 1 else f"{uploaded_files[0].name.split('.')[0]}_converted.kmz",
                            mime="application/vnd.google-earth.kmz",
                            use_container_width=True
                        )
                        
                    with d_col2:
                         # CSV for Google My Maps
                         csv_buffer = df[[label_col, 'WGS84_Latitude', 'WGS84_Longitude']].to_csv(index=False).encode('utf-8')
                         st.download_button(
                            label=T['btn_csv'],
                            data=csv_buffer,
                            file_name="google_maps_import.csv",
                            mime="text/csv",
                            use_container_width=True
                         )

                    # Google Maps Integration Guide
                    with st.expander(T['guide_expander'], expanded=False):
                        st.markdown(T['guide_content'])

                except Exception as e:
                     st.error(T['error_transform'].format(e=e))

    except Exception as e:
        st.error(T['error_read'].format(e=e))
