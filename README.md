# Scout Take-Rate Dashboard

A bilingual (English/German) Streamlit dashboard for analyzing and visualizing take-rate data from Scout manufacturing systems.

## Overview

The Scout Take-Rate Dashboard merges data from two Excel sources (TUL and COPP) and provides an interactive interface to filter, analyze, and visualize part take-rate information across different manufacturing scenarios.

## What It Does

### Core Functionality

- **Data Merging**: Combines TUL (Traveler) and COPP (configuration) Excel files to create a comprehensive dataset
- **Bilingual Interface**: Supports both English (🇺🇸) and German (🇩🇪) language modes
- **Interactive Filtering**: Filter data by:
  - Part Numbers (🔩)
  - PR Codes (🏷️)
  - PR Groups (🧩)
  - NFUAI values (🧪)
  - Trim Buckets (🎚️)
- **Multiple View Modes**: 
  - SM0 (Traveler) take rates
  - SM1 (Terra) take rates
  - Average take rates across both systems
- **Data Visualization**: 
  - Comprehensive results table with all relevant columns
  - Bar chart showing average take rate by PR Code
  - Key metrics display (distinct PR codes, average take rate, visible row count)

### Data Columns

The dashboard displays and filters across the following data points:
- Item, PL (Product Line), NFUAI
- Part number and description
- Point of use, Node name
- PR Group and PR Code (Token)
- Trim bucket classification
- Take rate calculations for PR and Trim across SM0/SM1
- Final ponderated (weighted) take rates

## How It Works

### Architecture

1. **Frontend**: Streamlit web application (`app.py`)
   - Bilingual UI with language selector
   - File upload interface for manual Excel uploads
   - Dynamic filter controls
   - Interactive data table and charts

2. **Data Processing**: Merge engine (`merge_engine.py`)
   - Parses PR (Product Release) expressions with OR/AND group notation (e.g., `+3LF/3LH+K8G`)
   - Expands grouped PR tokens into individual rows
   - Calculates take rates based on PR and trim mix percentages
   - Validates and cleans incoming data

### Data Flow

```
Excel Files (TUL.xlsx, COPP.xlsx)
    ↓
[Manual Upload or ./data folder]
    ↓
merge_engine.py (parse, expand, calculate)
    ↓
Filtered DataFrame (apply user filters)
    ↓
Display in Dashboard (table + chart)
```

### PR Token Parsing

PR expressions use a special notation:
- `+` separates PR groups
- `/` within a group indicates OR options
- Example: `+3LF/3LH+K8G+QQ9` expands to 4 rows:
  - `3LF/3LH` (either 3LF or 3LH)
  - `K8G` (required)
  - `QQ9` (required)
  - `9VS` (required)

Each row is created as a combination of these options, allowing for flexible product variant tracking.

### Take Rate Calculation

The dashboard calculates take rates based on:
1. **PR Take Rate** (SM0/SM1): Part release adoption percentage
2. **Trim Mix** (SM0/SM1): Distribution percentage within trim buckets
3. **Final Take Rate**: Weighted calculation combining PR and trim mix factors

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip package manager

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/josephbrooks-scout/scout_change_volume_tool.git
   cd scout_change_volume_tool
   ```

2. **Create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the dashboard**:
   ```bash
   streamlit run app.py
   ```

5. **Access the application**:
   Open your browser to `http://localhost:8501`

### Docker

Run the app in a container with:

```bash
docker build -t scout-take-rate-dashboard .
docker run --rm -p 8501:8501 scout-take-rate-dashboard
```

If you want the app to read local Excel files from `./data`, mount that folder into the container:

```bash
docker run --rm -p 8501:8501 -v "%cd%\data:/app/data" scout-take-rate-dashboard
```

The app also supports uploading TUL/COPP files directly in the browser, so a mounted `data` folder is optional.

### Hosting Options

This is a good fit for any platform that runs a single web container and exposes port `8501`, such as:

- Render Web Service
- Fly.io
- Railway
- Azure Container Apps
- Google Cloud Run

For most platforms, use the same Dockerfile and set the container port to `8501`. If the platform supports persistent storage and you want default Excel inputs, mount a volume at `/app/data` and place `TUL.xlsx` and `COP.xlsx` there.

### Dependencies

- **pandas**: Data manipulation and analysis
- **openpyxl**: Excel file reading/writing
- **streamlit**: Web application framework
- **plotly**: Interactive charting and visualization

## Usage

### Data Input Methods

1. **File Upload** (sidebar):
   - Upload TUL and COPP Excel files via the UI
   - Files are merged immediately
   - Overrides data from the `./data` folder

2. **Local Folder** (default):
   - Place `TUL.xlsx` and `COPP.xlsx` in the `./data` folder
   - Automatically loaded on app start

### Filtering & Analysis

1. Select your preferred language (top of sidebar)
2. Optionally upload new Excel files
3. Choose view mode (SM0, SM1, or Average)
4. Apply filters using the sidebar controls
5. View results in the table and chart below

### Interpreting Results

- **Distinct PR Codes**: Number of unique part releases in filtered data
- **Average Take Rate**: Weighted average adoption percentage
- **Visible Rows**: Number of data records matching current filters
- **Chart**: Shows take rate distribution across different PR codes

## Project Structure

```
scout_change_volume_tool/
├── app.py                      # Main Streamlit application
├── merge_engine.py             # Data merging and processing logic
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── inspect_*.py               # Utility scripts for data inspection
└── data/                      # Default data folder (TUL.xlsx, COPP.xlsx)
```

## Utility Scripts

The project includes several inspection scripts for debugging and data analysis:
- `inspect_cop_sheets.py`: Examine COPP file structure
- `inspect_copp.py`, `inspect_copp2.py`: Parse COPP data details
- `inspect_sheet_names.py`: List available sheets in Excel files
- `inspect_tul_columns.py`: Analyze TUL column structure

## Troubleshooting

### No data appears
- Ensure both TUL.xlsx and COPP.xlsx are present in `./data` folder or uploaded
- Check file formats are correct (.xlsx)
- Review browser console for error messages

### Merge fails
- Verify Excel files have expected columns and structure
- Check for special characters or encoding issues in data
- Review error message in the dashboard for details

### Filters show no options
- Ensure data has been successfully merged
- Check that selected columns exist in source files
- Try uploading different files to verify the merge process

## License

Private repository - Scout internal use only

## Support

For issues or questions, please contact the development team.
