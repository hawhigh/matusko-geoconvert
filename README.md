# 🌍 GeoConvert Pro

A professional Streamlit application for converting S-JTSK (Krovák) coordinates to WGS84 and generating Google Earth (KMZ) files.

## ✨ Features
*   **Batch Processing**: Drag & drop multiple Excel/CSV files.
*   **Instant Visualization**: View your points on an interactive map.
*   **Google Integration**: Direct links to Google Maps and specific CSV exports for "My Maps".
*   **Secure**: Runs entirely in your browser/local machine (or cloud if deployed).

## 🚀 How to Run Locally

1.  **Install Prerequisites**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Start the App**:
    ```bash
    streamlit run app.py
    ```

## ☁️ How to Deploy (Free Hosting)

The easiest way to put this on the internet is using **Streamlit Community Cloud**.

### Step 1: Push to GitHub
1.  Create a new repository on [GitHub](https://github.com/new).
2.  Push this folder to that repository:
    ```bash
    git init
    git add .
    git commit -m "Initial commit"
    git branch -M main
    git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
    git push -u origin main
    ```

### Step 2: Deploy
1.  Go to [share.streamlit.io](https://share.streamlit.io/).
2.  Click **"New app"**.
3.  Select your GitHub repository (`GeoConvert-Pro`).
4.  Verification:
    *   **Main file path**: `app.py`
5.  Click **"Deploy!"**.

Your app will be live at `https://your-app-name.streamlit.app` in minutes!
