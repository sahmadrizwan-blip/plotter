# Meteorological Data Visualization Tool

## Description
This project generates 8 types of meteorological graphs from Excel data containing weather measurements. It also includes a GUI application for interactive data visualization.

## Features
- **8 Graph Types per Month:**
  1. Wind Speed Time Series
  2. Wind Direction Time Series
  3. Air Temperature Time Series
  4. Air Humidity Time Series
  5. Atmospheric Pressure Time Series
  6. Wind Rose Diagram
  7. Monthly Averages with Standard Deviation (shaded area)
  8. Distribution Box Plots

- **Consolidated Graphs:**
  - All-parameter time series
  - Consolidated Wind Rose
  - Monthly comparison bar charts

- **GUI Application:**
  - Upload Excel files
  - Interactive graph generation
  - Save graphs as JPEG
  - Generate all graphs with one click

## Installation

```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install pandas numpy matplotlib seaborn openpyxl windrose scipy matplotlib-venn
```

## Usage

### Command Line - Generate All Graphs
```bash
python3 generate_graphs.py
```
This will generate all graphs from `merged_a_b.xlsx` and save them in the `graphs/` directory.

### GUI Application
```bash
python3 gui_app.py
```
This opens an interactive GUI where you can:
1. Upload an Excel file
2. Select month and graph type
3. Generate and view graphs
4. Save graphs as JPEG files
5. Generate all graphs for all months with one click

## Input Data Format
The Excel file should have the following columns:
- `time`: DateTime of measurement
- `WS`: Wind Speed (m/s)
- `WD`: Wind Direction (degrees)
- `Air_temp`: Air Temperature (°C)
- `Air_humi`: Air Humidity (%)
- `Atm_pre`: Atmospheric Pressure (hPa)

## Output
- `graphs/monthly/`: Monthly graphs (8 types per month)
- `graphs/consolidated/`: Consolidated graphs
- `graphs/windrose/`: Wind rose diagrams
- `graphs/averages/`: Monthly averages with std dev

## Notes
- The current data covers November-December 2025
- For data with more months (November-April), all months will be processed automatically
- All graphs are saved as high-resolution JPEG files (300 DPI)
