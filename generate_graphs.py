#!/usr/bin/env python3
"""
Generate 8 types of meteorological graphs for each month from Excel data.
Also generates consolidated graphs and includes wind rose and monthly averages with std dev.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle
import seaborn as sns
from datetime import datetime
import os
from windrose import WindroseAxes
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def load_data(file_path):
    """Load and prepare data from Excel file."""
    df = pd.read_excel(file_path)
    # Fix column names
    df.columns = ['time', 'WS', 'WD', 'Air_temp', 'Air_humi', 'Atm_pre', 'time2', 'extracted_time']
    df['time'] = pd.to_datetime(df['time'])
    df['month'] = df['time'].dt.month
    df['date'] = df['time'].dt.date
    df['hour'] = df['time'].dt.hour
    return df

def get_month_name(month):
    """Get month name from month number (handles both int and float)."""
    month_int = int(month)
    return pd.to_datetime(f'2025-{month_int:02d}-01').strftime('%B')

def create_output_dirs():
    """Create output directories for graphs."""
    dirs = ['graphs/monthly', 'graphs/consolidated', 'graphs/windrose', 'graphs/averages']
    for d in dirs:
        os.makedirs(d, exist_ok=True)
    return dirs

def graph1_timeseries_windspeed(df, month, output_dir):
    """Graph 1: Wind Speed Time Series."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(month_data['time'], month_data['WS'], linewidth=0.8, color='steelblue', alpha=0.8)
    ax.set_xlabel('Date & Time', fontsize=12)
    ax.set_ylabel('Wind Speed (m/s)', fontsize=12)
    ax.set_title(f'Wind Speed Time Series - {month_name} 2025', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b %H:%M'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph1_windspeed_timeseries_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph2_timeseries_winddirection(df, month, output_dir):
    """Graph 2: Wind Direction Time Series."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(month_data['time'], month_data['WD'], linewidth=0.8, color='darkgreen', alpha=0.8)
    ax.set_xlabel('Date & Time', fontsize=12)
    ax.set_ylabel('Wind Direction (degrees)', fontsize=12)
    ax.set_title(f'Wind Direction Time Series - {month_name} 2025', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0, 360)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b %H:%M'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph2_winddirection_timeseries_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph3_timeseries_temperature(df, month, output_dir):
    """Graph 3: Air Temperature Time Series."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(month_data['time'], month_data['Air_temp'], linewidth=0.8, color='red', alpha=0.8)
    ax.set_xlabel('Date & Time', fontsize=12)
    ax.set_ylabel('Air Temperature (°C)', fontsize=12)
    ax.set_title(f'Air Temperature Time Series - {month_name} 2025', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b %H:%M'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph3_temperature_timeseries_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph4_timeseries_humidity(df, month, output_dir):
    """Graph 4: Air Humidity Time Series."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(month_data['time'], month_data['Air_humi'], linewidth=0.8, color='purple', alpha=0.8)
    ax.set_xlabel('Date & Time', fontsize=12)
    ax.set_ylabel('Air Humidity (%)', fontsize=12)
    ax.set_title(f'Air Humidity Time Series - {month_name} 2025', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b %H:%M'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph4_humidity_timeseries_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph5_timeseries_pressure(df, month, output_dir):
    """Graph 5: Atmospheric Pressure Time Series."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(month_data['time'], month_data['Atm_pre'], linewidth=0.8, color='orange', alpha=0.8)
    ax.set_xlabel('Date & Time', fontsize=12)
    ax.set_ylabel('Atmospheric Pressure (hPa)', fontsize=12)
    ax.set_title(f'Atmospheric Pressure Time Series - {month_name} 2025', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b %H:%M'))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=2))
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph5_pressure_timeseries_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph6_windrose(df, month, output_dir):
    """Graph 6: Wind Rose Diagram."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig = plt.figure(figsize=(10, 10))
    ax = WindroseAxes.from_ax(fig=fig)
    ax.bar(month_data['WD'], month_data['WS'], normed=True, opening=0.8, edgecolor='white')
    ax.set_title(f'Wind Rose Diagram - {month_name} 2025', fontsize=14, fontweight='bold', pad=20)
    ax.set_legend(title='Wind Speed (m/s)', loc='upper right', bbox_to_anchor=(1.3, 1.0))
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph6_windrose_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph7_monthly_avg_std(df, month, output_dir):
    """Graph 7: Monthly Averages with Standard Deviation (shaded area)."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    # Calculate daily averages and std
    daily_stats = month_data.groupby('date').agg({
        'WS': ['mean', 'std'],
        'Air_temp': ['mean', 'std'],
        'Air_humi': ['mean', 'std'],
        'Atm_pre': ['mean', 'std']
    }).reset_index()
    
    daily_stats.columns = ['date', 'WS_mean', 'WS_std', 'Temp_mean', 'Temp_std', 
                           'Humi_mean', 'Humi_std', 'Pres_mean', 'Pres_std']
    daily_stats['date'] = pd.to_datetime(daily_stats['date'])
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle(f'Monthly Averages with Standard Deviation - {month_name} 2025', fontsize=16, fontweight='bold')
    
    # Wind Speed
    ax = axes[0, 0]
    ax.plot(daily_stats['date'], daily_stats['WS_mean'], 'o-', color='steelblue', linewidth=2, label='Mean')
    ax.fill_between(daily_stats['date'], 
                     daily_stats['WS_mean'] - daily_stats['WS_std'],
                     daily_stats['WS_mean'] + daily_stats['WS_std'],
                     alpha=0.3, color='steelblue', label='±1 Std Dev')
    ax.set_ylabel('Wind Speed (m/s)', fontsize=11)
    ax.set_title('Wind Speed', fontsize=12)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Temperature
    ax = axes[0, 1]
    ax.plot(daily_stats['date'], daily_stats['Temp_mean'], 'o-', color='red', linewidth=2, label='Mean')
    ax.fill_between(daily_stats['date'], 
                     daily_stats['Temp_mean'] - daily_stats['Temp_std'],
                     daily_stats['Temp_mean'] + daily_stats['Temp_std'],
                     alpha=0.3, color='red', label='±1 Std Dev')
    ax.set_ylabel('Temperature (°C)', fontsize=11)
    ax.set_title('Air Temperature', fontsize=12)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Humidity
    ax = axes[1, 0]
    ax.plot(daily_stats['date'], daily_stats['Humi_mean'], 'o-', color='purple', linewidth=2, label='Mean')
    ax.fill_between(daily_stats['date'], 
                     daily_stats['Humi_mean'] - daily_stats['Humi_std'],
                     daily_stats['Humi_mean'] + daily_stats['Humi_std'],
                     alpha=0.3, color='purple', label='±1 Std Dev')
    ax.set_ylabel('Humidity (%)', fontsize=11)
    ax.set_title('Air Humidity', fontsize=12)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Pressure
    ax = axes[1, 1]
    ax.plot(daily_stats['date'], daily_stats['Pres_mean'], 'o-', color='orange', linewidth=2, label='Mean')
    ax.fill_between(daily_stats['date'], 
                     daily_stats['Pres_mean'] - daily_stats['Pres_std'],
                     daily_stats['Pres_mean'] + daily_stats['Pres_std'],
                     alpha=0.3, color='orange', label='±1 Std Dev')
    ax.set_ylabel('Pressure (hPa)', fontsize=11)
    ax.set_title('Atmospheric Pressure', fontsize=12)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    for ax in axes.flat:
        ax.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph7_monthly_avg_std_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def graph8_distribution_boxplot(df, month, output_dir):
    """Graph 8: Distribution Box Plots for all parameters."""
    month_data = df[df['month'] == month].copy()
    month_name = get_month_name(month)
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 10))
    fig.suptitle(f'Parameter Distributions (Box Plots) - {month_name} 2025', fontsize=16, fontweight='bold')
    
    params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
              ('WD', 'Wind Direction (°)', 'darkgreen'),
              ('Air_temp', 'Temperature (°C)', 'red'),
              ('Air_humi', 'Humidity (%)', 'purple'),
              ('Atm_pre', 'Pressure (hPa)', 'orange')]
    
    for idx, (col, label, color) in enumerate(params):
        ax = axes[idx // 3, idx % 3]
        bp = ax.boxplot(month_data[col].dropna(), patch_artist=True)
        bp['boxes'][0].set_facecolor(color)
        bp['boxes'][0].set_alpha(0.7)
        ax.set_ylabel(label, fontsize=11)
        ax.set_title(f'{label.split("(")[0].strip()}', fontsize=12)
        ax.grid(True, alpha=0.3)
    
    # Remove empty subplot
    axes[1, 2].remove()
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/graph8_distribution_boxplot_{month_name.lower()}.jpg', dpi=300, bbox_inches='tight')
    plt.close()

def generate_monthly_graphs(df, output_dir):
    """Generate all 8 types of graphs for each month."""
    months = sorted(df['month'].dropna().unique())
    
    for month in months:
        month_name = get_month_name(month)
        print(f'  Generating graphs for {month_name}...')
        
        graph1_timeseries_windspeed(df, month, output_dir)
        graph2_timeseries_winddirection(df, month, output_dir)
        graph3_timeseries_temperature(df, month, output_dir)
        graph4_timeseries_humidity(df, month, output_dir)
        graph5_timeseries_pressure(df, month, output_dir)
        graph6_windrose(df, month, output_dir)
        graph7_monthly_avg_std(df, month, output_dir)
        graph8_distribution_boxplot(df, month, output_dir)
        
        print(f'  ✓ Completed {month_name}')

def generate_consolidated_graphs(df, output_dir):
    """Generate consolidated graphs for all months combined."""
    print('  Generating consolidated graphs...')
    
    # Consolidated Time Series - All parameters
    fig, axes = plt.subplots(5, 1, figsize=(16, 20))
    fig.suptitle('Consolidated Time Series - All Parameters', fontsize=16, fontweight='bold')
    
    params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
              ('WD', 'Wind Direction (°)', 'darkgreen'),
              ('Air_temp', 'Temperature (°C)', 'red'),
              ('Air_humi', 'Humidity (%)', 'purple'),
              ('Atm_pre', 'Pressure (hPa)', 'orange')]
    
    for idx, (col, label, color) in enumerate(params):
        ax = axes[idx]
        ax.plot(df['time'], df[col], linewidth=0.5, color=color, alpha=0.7)
        ax.set_ylabel(label, fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d-%b'))
        ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
    
    axes[-1].set_xlabel('Date', fontsize=11)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f'{output_dir}/consolidated_timeseries.jpg', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Consolidated Wind Rose
    fig = plt.figure(figsize=(12, 12))
    ax = WindroseAxes.from_ax(fig=fig)
    ax.bar(df['WD'], df['WS'], normed=True, opening=0.8, edgecolor='white')
    ax.set_title('Consolidated Wind Rose Diagram - All Data', fontsize=14, fontweight='bold', pad=20)
    ax.set_legend(title='Wind Speed (m/s)', loc='upper right', bbox_to_anchor=(1.3, 1.0))
    plt.tight_layout()
    plt.savefig(f'{output_dir}/consolidated_windrose.jpg', dpi=300, bbox_inches='tight')
    plt.close()
    
    # Consolidated Monthly Comparison
    monthly_avg = df.groupby('month').agg({
        'WS': 'mean',
        'Air_temp': 'mean',
        'Air_humi': 'mean',
        'Atm_pre': 'mean'
    }).reset_index()
    monthly_avg['month_name'] = monthly_avg['month'].apply(lambda x: get_month_name(x)[:3])
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Consolidated Monthly Averages Comparison', fontsize=16, fontweight='bold')
    
    for idx, (col, label, color) in enumerate([
        ('WS', 'Wind Speed (m/s)', 'steelblue'),
        ('Air_temp', 'Temperature (°C)', 'red'),
        ('Air_humi', 'Humidity (%)', 'purple'),
        ('Atm_pre', 'Pressure (hPa)', 'orange')
    ]):
        ax = axes[idx // 2, idx % 2]
        bars = ax.bar(monthly_avg['month_name'], monthly_avg[col], color=color, alpha=0.7, edgecolor='black')
        ax.set_ylabel(label, fontsize=11)
        ax.set_title(label.split('(')[0].strip(), fontsize=12)
        ax.grid(True, alpha=0.3, axis='y')
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}', ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(f'{output_dir}/consolidated_monthly_comparison.jpg', dpi=300, bbox_inches='tight')
    plt.close()
    
    print('  ✓ Completed consolidated graphs')

def main():
    """Main function to generate all graphs."""
    print('='*60)
    print('Meteorological Graph Generator')
    print('='*60)
    
    # Create output directories
    output_dirs = create_output_dirs()
    print('\nOutput directories created.')
    
    # Load data
    print('\nLoading data from merged_a_b.xlsx...')
    df = load_data('merged_a_b.xlsx')
    print(f'Data loaded: {len(df)} records')
    print(f'Date range: {df["time"].min()} to {df["time"].max()}')
    print(f'Months: {sorted(df["month"].dropna().unique())}')
    
    # Generate monthly graphs
    print('\nGenerating monthly graphs (8 types per month)...')
    generate_monthly_graphs(df, 'graphs/monthly')
    
    # Generate consolidated graphs
    print('\nGenerating consolidated graphs...')
    generate_consolidated_graphs(df, 'graphs/consolidated')
    
    print('\n' + '='*60)
    print('All graphs generated successfully!')
    print(f'Monthly graphs: graphs/monthly/')
    print(f'Consolidated graphs: graphs/consolidated/')
    print('='*60)

if __name__ == '__main__':
    main()
