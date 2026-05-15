#!/usr/bin/env python3
"""
GUI Application for Meteorological Data Visualization
Upload Excel files and generate 8 types of graphs per month plus consolidated graphs.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import seaborn as sns
from datetime import datetime
import os
import threading
from windrose import WindroseAxes
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def get_month_name(month):
    """Get month name from month number (handles both int and float)."""
    month_int = int(month)
    return pd.to_datetime(f'2025-{month_int:02d}-01').strftime('%B')

class MeteorologicalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Meteorological Data Visualization Tool")
        self.root.geometry("1400x900")
        
        self.df = None
        self.current_figure = None
        self.output_dir = "graphs_output"
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface."""
        # Main container
        main_container = ttk.Frame(self.root, padding="10")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_container.columnconfigure(1, weight=1)
        main_container.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_container, text="Meteorological Data Visualization Tool",
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 10))
        
        # File selection frame
        file_frame = ttk.LabelFrame(main_container, text="Data File", padding="10")
        file_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="Excel File:").grid(row=0, column=0, padx=(0, 10))
        self.file_path_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.file_path_var, state="readonly").grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        ttk.Button(file_frame, text="Browse", command=self.browse_file).grid(row=0, column=2)
        ttk.Button(file_frame, text="Load Data", command=self.load_data_threaded).grid(row=0, column=3, padx=(10, 0))
        
        # Control panel
        control_frame = ttk.LabelFrame(main_container, text="Graph Controls", padding="10")
        control_frame.grid(row=2, column=0, sticky=(tk.N, tk.S, tk.W, tk.E), padx=(0, 10))
        control_frame.rowconfigure(10, weight=1)
        
        # Month selection
        ttk.Label(control_frame, text="Select Month:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.month_var = tk.StringVar()
        self.month_combo = ttk.Combobox(control_frame, textvariable=self.month_var, state="readonly", width=20)
        self.month_combo.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Graph type selection
        ttk.Label(control_frame, text="Graph Type:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        
        self.graph_type = tk.StringVar(value="timeseries_ws")
        
        graph_types = [
            ("Wind Speed Time Series", "timeseries_ws"),
            ("Wind Direction Time Series", "timeseries_wd"),
            ("Temperature Time Series", "timeseries_temp"),
            ("Humidity Time Series", "timeseries_humi"),
            ("Pressure Time Series", "timeseries_pres"),
            ("Wind Rose Diagram", "windrose"),
            ("Monthly Avg ± Std Dev", "monthly_avg_std"),
            ("Distribution Box Plots", "boxplot"),
            ("Consolidated Time Series", "consolidated_ts"),
            ("Consolidated Wind Rose", "consolidated_wr"),
            ("Monthly Comparison Bar", "monthly_comparison"),
        ]
        
        for idx, (text, value) in enumerate(graph_types):
            ttk.Radiobutton(control_frame, text=text, variable=self.graph_type, 
                           value=value).grid(row=3+idx, column=0, sticky=tk.W, pady=2)
        
        # Generate button
        ttk.Button(control_frame, text="Generate Graph", 
                   command=self.generate_graph_threaded).grid(row=15, column=0, pady=20, sticky=(tk.W, tk.E))
        
        # Save button
        ttk.Button(control_frame, text="Save Graph as JPEG", 
                   command=self.save_graph).grid(row=16, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Generate All button
        ttk.Button(control_frame, text="Generate All Monthly Graphs", 
                   command=self.generate_all_threaded).grid(row=17, column=0, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Status label
        self.status_var = tk.StringVar(value="Ready. Please load an Excel file.")
        ttk.Label(control_frame, textvariable=self.status_var, foreground="blue").grid(row=18, column=0, pady=10, sticky=tk.W)
        
        # Progress bar
        self.progress = ttk.Progressbar(control_frame, mode='indeterminate')
        self.progress.grid(row=19, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Graph display area
        graph_frame = ttk.Frame(main_container)
        graph_frame.grid(row=2, column=1, columnspan=2, sticky=(tk.N, tk.S, tk.W, tk.E))
        graph_frame.columnconfigure(0, weight=1)
        graph_frame.rowconfigure(0, weight=1)
        
        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        self.fig.patch.set_facecolor('white')
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.N, tk.S, tk.W, tk.E))
        
        # Toolbar
        toolbar_frame = ttk.Frame(graph_frame)
        toolbar_frame.grid(row=1, column=0, sticky=(tk.W, tk.E))
        toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        toolbar.update()
        
        # Info text area
        info_frame = ttk.LabelFrame(main_container, text="Data Info", padding="10")
        info_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.info_text = tk.Text(info_frame, height=6, wrap=tk.WORD)
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        info_scroll = ttk.Scrollbar(info_frame, command=self.info_text.yview)
        info_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.info_text.config(yscrollcommand=info_scroll.set)
        
    def browse_file(self):
        """Open file browser to select Excel file."""
        filename = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")]
        )
        if filename:
            self.file_path_var.set(filename)
            
    def load_data_threaded(self):
        """Load data in a separate thread."""
        if not self.file_path_var.get():
            messagebox.showwarning("No File", "Please select an Excel file first.")
            return
            
        self.progress.start()
        self.status_var.set("Loading data...")
        
        thread = threading.Thread(target=self.load_data)
        thread.daemon = True
        thread.start()
        
    def load_data(self):
        """Load and prepare data from Excel file."""
        try:
            file_path = self.file_path_var.get()
            self.df = pd.read_excel(file_path)
            
            # Fix column names
            self.df.columns = ['time', 'WS', 'WD', 'Air_temp', 'Air_humi', 'Atm_pre', 'time2', 'extracted_time']
            self.df['time'] = pd.to_datetime(self.df['time'])
            self.df['month'] = self.df['time'].dt.month
            self.df['date'] = self.df['time'].dt.date
            
            # Update month combo
            months = sorted(self.df['month'].dropna().unique())
            month_names = [get_month_name(m) + ' 2025' for m in months]
            self.month_combo['values'] = month_names
            if month_names:
                self.month_combo.set(month_names[0])
            
            # Update info
            info = f"File: {file_path}\n"
            info += f"Records: {len(self.df)}\n"
            info += f"Date Range: {self.df['time'].min()} to {self.df['time'].max()}\n"
            info += f"Months: {', '.join(month_names)}\n"
            info += f"Columns: {', '.join(self.df.columns.tolist())}"
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(1.0, info)
            
            self.status_var.set(f"Data loaded: {len(self.df)} records")
            self.progress.stop()
            
        except Exception as e:
            self.status_var.set("Error loading data")
            self.progress.stop()
            messagebox.showerror("Error", f"Failed to load data:\n{str(e)}")
            
    def generate_graph_threaded(self):
        """Generate graph in a separate thread."""
        if self.df is None:
            messagebox.showwarning("No Data", "Please load data first.")
            return
            
        self.progress.start()
        self.status_var.set("Generating graph...")
        
        thread = threading.Thread(target=self.generate_graph)
        thread.daemon = True
        thread.start()
        
    def generate_graph(self):
        """Generate the selected graph type."""
        try:
            graph_type = self.graph_type.get()
            
            self.fig.clear()
            
            if graph_type == "timeseries_ws":
                self.plot_timeseries_windspeed()
            elif graph_type == "timeseries_wd":
                self.plot_timeseries_winddirection()
            elif graph_type == "timeseries_temp":
                self.plot_timeseries_temperature()
            elif graph_type == "timeseries_humi":
                self.plot_timeseries_humidity()
            elif graph_type == "timeseries_pres":
                self.plot_timeseries_pressure()
            elif graph_type == "windrose":
                self.plot_windrose()
            elif graph_type == "monthly_avg_std":
                self.plot_monthly_avg_std()
            elif graph_type == "boxplot":
                self.plot_boxplot()
            elif graph_type == "consolidated_ts":
                self.plot_consolidated_timeseries()
            elif graph_type == "consolidated_wr":
                self.plot_consolidated_windrose()
            elif graph_type == "monthly_comparison":
                self.plot_monthly_comparison()
                
            self.canvas.draw()
            self.status_var.set("Graph generated successfully")
            self.progress.stop()
            
        except Exception as e:
            self.status_var.set("Error generating graph")
            self.progress.stop()
            messagebox.showerror("Error", f"Failed to generate graph:\n{str(e)}")
            
    def get_selected_month_data(self):
        """Get data for the selected month."""
        month_str = self.month_var.get()
        if not month_str:
            return None
        month_num = int(pd.to_datetime(f'1 {month_str}').month)
        return self.df[self.df['month'] == month_num].copy()
        
    def plot_timeseries_windspeed(self):
        """Plot wind speed time series."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        ax = self.fig.add_subplot(111)
        ax.plot(data['time'], data['WS'], linewidth=0.8, color='steelblue', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Wind Speed (m/s)', fontsize=12)
        month_name = self.month_var.get()
        ax.set_title(f'Wind Speed Time Series - {month_name}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        self.fig.tight_layout()
        
    def plot_timeseries_winddirection(self):
        """Plot wind direction time series."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        ax = self.fig.add_subplot(111)
        ax.plot(data['time'], data['WD'], linewidth=0.8, color='darkgreen', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Wind Direction (degrees)', fontsize=12)
        month_name = self.month_var.get()
        ax.set_title(f'Wind Direction Time Series - {month_name}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 360)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        self.fig.tight_layout()
        
    def plot_timeseries_temperature(self):
        """Plot temperature time series."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        ax = self.fig.add_subplot(111)
        ax.plot(data['time'], data['Air_temp'], linewidth=0.8, color='red', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Air Temperature (°C)', fontsize=12)
        month_name = self.month_var.get()
        ax.set_title(f'Air Temperature Time Series - {month_name}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        self.fig.tight_layout()
        
    def plot_timeseries_humidity(self):
        """Plot humidity time series."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        ax = self.fig.add_subplot(111)
        ax.plot(data['time'], data['Air_humi'], linewidth=0.8, color='purple', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Air Humidity (%)', fontsize=12)
        month_name = self.month_var.get()
        ax.set_title(f'Air Humidity Time Series - {month_name}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        self.fig.tight_layout()
        
    def plot_timeseries_pressure(self):
        """Plot pressure time series."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        ax = self.fig.add_subplot(111)
        ax.plot(data['time'], data['Atm_pre'], linewidth=0.8, color='orange', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Atmospheric Pressure (hPa)', fontsize=12)
        month_name = self.month_var.get()
        ax.set_title(f'Atmospheric Pressure Time Series - {month_name}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        self.fig.tight_layout()
        
    def plot_windrose(self):
        """Plot wind rose diagram."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        self.fig.clear()
        ax = WindroseAxes.from_ax(fig=self.fig)
        ax.bar(data['WD'], data['WS'], normed=True, opening=0.8, edgecolor='white')
        month_name = self.month_var.get()
        ax.set_title(f'Wind Rose Diagram - {month_name}', fontsize=14, fontweight='bold', pad=20)
        ax.set_legend(title='Wind Speed (m/s)', loc='upper right', bbox_to_anchor=(1.3, 1.0))
        self.fig.tight_layout()
        
    def plot_monthly_avg_std(self):
        """Plot monthly averages with standard deviation."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        data['date'] = pd.to_datetime(data['time']).dt.date
        daily_stats = data.groupby('date').agg({
            'WS': ['mean', 'std'],
            'Air_temp': ['mean', 'std'],
            'Air_humi': ['mean', 'std'],
            'Atm_pre': ['mean', 'std']
        }).reset_index()
        
        daily_stats.columns = ['date', 'WS_mean', 'WS_std', 'Temp_mean', 'Temp_std', 
                               'Humi_mean', 'Humi_std', 'Pres_mean', 'Pres_std']
        daily_stats['date'] = pd.to_datetime(daily_stats['date'])
        
        axes = self.fig.subplots(2, 2)
        self.fig.suptitle(f'Monthly Averages with Standard Deviation - {self.month_var.get()}', 
                         fontsize=14, fontweight='bold')
        
        params = [('WS_mean', 'WS_std', 'Wind Speed (m/s)', 'steelblue'),
                  ('Temp_mean', 'Temp_std', 'Temperature (°C)', 'red'),
                  ('Humi_mean', 'Humi_std', 'Humidity (%)', 'purple'),
                  ('Pres_mean', 'Pres_std', 'Pressure (hPa)', 'orange')]
        
        for idx, (mean_col, std_col, label, color) in enumerate(params):
            ax = axes[idx // 2, idx % 2]
            ax.plot(daily_stats['date'], daily_stats[mean_col], 'o-', color=color, linewidth=2, label='Mean')
            ax.fill_between(daily_stats['date'], 
                           daily_stats[mean_col] - daily_stats[std_col],
                           daily_stats[mean_col] + daily_stats[std_col],
                           alpha=0.3, color=color, label='±1 Std Dev')
            ax.set_ylabel(label, fontsize=10)
            ax.set_title(label.split('(')[0].strip(), fontsize=11)
            ax.legend(fontsize=8)
            ax.grid(True, alpha=0.3)
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
        self.fig.tight_layout()
        
    def plot_boxplot(self):
        """Plot distribution box plots."""
        data = self.get_selected_month_data()
        if data is None:
            return
            
        axes = self.fig.subplots(2, 3)
        self.fig.suptitle(f'Parameter Distributions (Box Plots) - {self.month_var.get()}', 
                         fontsize=14, fontweight='bold')
        
        params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
                  ('WD', 'Wind Direction (°)', 'darkgreen'),
                  ('Air_temp', 'Temperature (°C)', 'red'),
                  ('Air_humi', 'Humidity (%)', 'purple'),
                  ('Atm_pre', 'Pressure (hPa)', 'orange')]
        
        for idx, (col, label, color) in enumerate(params):
            ax = axes[idx // 3, idx % 3]
            bp = ax.boxplot(data[col].dropna(), patch_artist=True)
            bp['boxes'][0].set_facecolor(color)
            bp['boxes'][0].set_alpha(0.7)
            ax.set_ylabel(label, fontsize=10)
            ax.set_title(label.split('(')[0].strip(), fontsize=11)
            ax.grid(True, alpha=0.3)
            
        # Remove empty subplot
        axes[1, 2].remove()
        
        self.fig.tight_layout()
        
    def plot_consolidated_timeseries(self):
        """Plot consolidated time series for all data."""
        ax = self.fig.add_subplot(111)
        
        params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
                  ('WD', 'Wind Direction (°)', 'darkgreen'),
                  ('Air_temp', 'Temperature (°C)', 'red'),
                  ('Air_humi', 'Humidity (%)', 'purple'),
                  ('Atm_pre', 'Pressure (hPa)', 'orange')]
        
        for col, label, color in params:
            ax.plot(self.df['time'], self.df[col], linewidth=0.5, color=color, alpha=0.7, label=label)
            
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Values', fontsize=12)
        ax.set_title('Consolidated Time Series - All Parameters', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=9)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        self.fig.tight_layout()
        
    def plot_consolidated_windrose(self):
        """Plot consolidated wind rose for all data."""
        self.fig.clear()
        ax = WindroseAxes.from_ax(fig=self.fig)
        ax.bar(self.df['WD'], self.df['WS'], normed=True, opening=0.8, edgecolor='white')
        ax.set_title('Consolidated Wind Rose Diagram - All Data', fontsize=14, fontweight='bold', pad=20)
        ax.set_legend(title='Wind Speed (m/s)', loc='upper right', bbox_to_anchor=(1.3, 1.0))
        self.fig.tight_layout()
        
    def plot_monthly_comparison(self):
        """Plot monthly comparison bar chart."""
        monthly_avg = self.df.groupby('month').agg({
            'WS': 'mean',
            'Air_temp': 'mean',
            'Air_humi': 'mean',
            'Atm_pre': 'mean'
        }).reset_index()
        monthly_avg['month_name'] = monthly_avg['month'].apply(lambda x: get_month_name(x)[:3])
        
        axes = self.fig.subplots(2, 2)
        self.fig.suptitle('Consolidated Monthly Averages Comparison', fontsize=14, fontweight='bold')
        
        params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
                  ('Air_temp', 'Temperature (°C)', 'red'),
                  ('Air_humi', 'Humidity (%)', 'purple'),
                  ('Atm_pre', 'Pressure (hPa)', 'orange')]
        
        for idx, (col, label, color) in enumerate(params):
            ax = axes[idx // 2, idx % 2]
            bars = ax.bar(monthly_avg['month_name'], monthly_avg[col], color=color, alpha=0.7, edgecolor='black')
            ax.set_ylabel(label, fontsize=10)
            ax.set_title(label.split('(')[0].strip(), fontsize=11)
            ax.grid(True, alpha=0.3, axis='y')
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{height:.2f}', ha='center', va='bottom', fontsize=8)
                       
        self.fig.tight_layout()
        
    def save_graph(self):
        """Save the current graph as JPEG."""
        if self.fig is None:
            messagebox.showwarning("No Graph", "No graph to save.")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG files", "*.jpg"), ("All files", "*.*")],
            initialdir=self.output_dir
        )
        
        if file_path:
            try:
                self.fig.savefig(file_path, dpi=300, bbox_inches='tight')
                self.status_var.set(f"Graph saved to {file_path}")
                messagebox.showinfo("Success", f"Graph saved successfully!\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save graph:\n{str(e)}")
                
    def generate_all_threaded(self):
        """Generate all graphs in a separate thread."""
        if self.df is None:
            messagebox.showwarning("No Data", "Please load data first.")
            return
            
        self.progress.start()
        self.status_var.set("Generating all graphs...")
        
        thread = threading.Thread(target=self.generate_all_graphs)
        thread.daemon = True
        thread.start()
        
    def generate_all_graphs(self):
        """Generate all 8 types of graphs for each month."""
        try:
            months = sorted(self.df['month'].dropna().unique())
            
            for month in months:
                month_name = get_month_name(month).lower()
                month_data = self.df[self.df['month'] == month].copy()
                
                self.status_var.set(f"Generating graphs for {month_name}...")
                
                # Create output directory
                month_dir = os.path.join(self.output_dir, month_name)
                os.makedirs(month_dir, exist_ok=True)
                
                # Generate all 8 graph types
                self.save_timeseries_windspeed(month_data, month_name, month_dir)
                self.save_timeseries_winddirection(month_data, month_name, month_dir)
                self.save_timeseries_temperature(month_data, month_name, month_dir)
                self.save_timeseries_humidity(month_data, month_name, month_dir)
                self.save_timeseries_pressure(month_data, month_name, month_dir)
                self.save_windrose(month_data, month_name, month_dir)
                self.save_monthly_avg_std(month_data, month_name, month_dir)
                self.save_boxplot(month_data, month_name, month_dir)
                
            # Generate consolidated graphs
            self.status_var.set("Generating consolidated graphs...")
            self.save_consolidated_graphs()
            
            self.status_var.set("All graphs generated successfully!")
            self.progress.stop()
            messagebox.showinfo("Success", f"All graphs generated!\nOutput directory: {self.output_dir}")
            
        except Exception as e:
            self.status_var.set("Error generating graphs")
            self.progress.stop()
            messagebox.showerror("Error", f"Failed to generate graphs:\n{str(e)}")
            
    def save_timeseries_windspeed(self, data, month_name, output_dir):
        """Save wind speed time series graph."""
        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(data['time'], data['WS'], linewidth=0.8, color='steelblue', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Wind Speed (m/s)', fontsize=12)
        ax.set_title(f'Wind Speed Time Series - {month_name.title()} 2025', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph1_windspeed_timeseries_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_timeseries_winddirection(self, data, month_name, output_dir):
        """Save wind direction time series graph."""
        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(data['time'], data['WD'], linewidth=0.8, color='darkgreen', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Wind Direction (degrees)', fontsize=12)
        ax.set_title(f'Wind Direction Time Series - {month_name.title()} 2025', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0, 360)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph2_winddirection_timeseries_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_timeseries_temperature(self, data, month_name, output_dir):
        """Save temperature time series graph."""
        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(data['time'], data['Air_temp'], linewidth=0.8, color='red', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Air Temperature (°C)', fontsize=12)
        ax.set_title(f'Air Temperature Time Series - {month_name.title()} 2025', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph3_temperature_timeseries_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_timeseries_humidity(self, data, month_name, output_dir):
        """Save humidity time series graph."""
        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(data['time'], data['Air_humi'], linewidth=0.8, color='purple', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Air Humidity (%)', fontsize=12)
        ax.set_title(f'Air Humidity Time Series - {month_name.title()} 2025', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph4_humidity_timeseries_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_timeseries_pressure(self, data, month_name, output_dir):
        """Save pressure time series graph."""
        fig, ax = plt.subplots(figsize=(14, 6))
        ax.plot(data['time'], data['Atm_pre'], linewidth=0.8, color='orange', alpha=0.8)
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Atmospheric Pressure (hPa)', fontsize=12)
        ax.set_title(f'Atmospheric Pressure Time Series - {month_name.title()} 2025', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b %H:%M'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph5_pressure_timeseries_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_windrose(self, data, month_name, output_dir):
        """Save wind rose graph."""
        fig = plt.figure(figsize=(10, 10))
        ax = WindroseAxes.from_ax(fig=fig)
        ax.bar(data['WD'], data['WS'], normed=True, opening=0.8, edgecolor='white')
        ax.set_title(f'Wind Rose Diagram - {month_name.title()} 2025', fontsize=14, fontweight='bold', pad=20)
        ax.set_legend(title='Wind Speed (m/s)', loc='upper right', bbox_to_anchor=(1.3, 1.0))
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph6_windrose_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_monthly_avg_std(self, data, month_name, output_dir):
        """Save monthly averages with std dev graph."""
        data = data.copy()
        data['date'] = pd.to_datetime(data['time']).dt.date
        daily_stats = data.groupby('date').agg({
            'WS': ['mean', 'std'],
            'Air_temp': ['mean', 'std'],
            'Air_humi': ['mean', 'std'],
            'Atm_pre': ['mean', 'std']
        }).reset_index()
        
        daily_stats.columns = ['date', 'WS_mean', 'WS_std', 'Temp_mean', 'Temp_std', 
                               'Humi_mean', 'Humi_std', 'Pres_mean', 'Pres_std']
        daily_stats['date'] = pd.to_datetime(daily_stats['date'])
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Monthly Averages with Standard Deviation - {month_name.title()} 2025', fontsize=16, fontweight='bold')
        
        params = [('WS_mean', 'WS_std', 'Wind Speed (m/s)', 'steelblue'),
                  ('Temp_mean', 'Temp_std', 'Temperature (°C)', 'red'),
                  ('Humi_mean', 'Humi_std', 'Humidity (%)', 'purple'),
                  ('Pres_mean', 'Pres_std', 'Pressure (hPa)', 'orange')]
        
        for idx, (mean_col, std_col, label, color) in enumerate(params):
            ax = axes[idx // 2, idx % 2]
            ax.plot(daily_stats['date'], daily_stats[mean_col], 'o-', color=color, linewidth=2, label='Mean')
            ax.fill_between(daily_stats['date'], 
                           daily_stats[mean_col] - daily_stats[std_col],
                           daily_stats[mean_col] + daily_stats[std_col],
                           alpha=0.3, color=color, label='±1 Std Dev')
            ax.set_ylabel(label, fontsize=11)
            ax.set_title(label.split('(')[0].strip(), fontsize=12)
            ax.legend()
            ax.grid(True, alpha=0.3)
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph7_monthly_avg_std_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_boxplot(self, data, month_name, output_dir):
        """Save box plot graph."""
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        fig.suptitle(f'Parameter Distributions (Box Plots) - {month_name.title()} 2025', fontsize=16, fontweight='bold')
        
        params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
                  ('WD', 'Wind Direction (°)', 'darkgreen'),
                  ('Air_temp', 'Temperature (°C)', 'red'),
                  ('Air_humi', 'Humidity (%)', 'purple'),
                  ('Atm_pre', 'Pressure (hPa)', 'orange')]
        
        for idx, (col, label, color) in enumerate(params):
            ax = axes[idx // 3, idx % 3]
            bp = ax.boxplot(data[col].dropna(), patch_artist=True)
            bp['boxes'][0].set_facecolor(color)
            bp['boxes'][0].set_alpha(0.7)
            ax.set_ylabel(label, fontsize=11)
            ax.set_title(label.split('(')[0].strip(), fontsize=12)
            ax.grid(True, alpha=0.3)
            
        axes[1, 2].remove()
        
        plt.tight_layout()
        plt.savefig(f'{output_dir}/graph8_distribution_boxplot_{month_name}.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
    def save_consolidated_graphs(self):
        """Save consolidated graphs."""
        cons_dir = os.path.join(self.output_dir, 'consolidated')
        os.makedirs(cons_dir, exist_ok=True)
        
        # Consolidated Time Series
        fig, ax = plt.subplots(figsize=(16, 8))
        params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
                  ('WD', 'Wind Direction (°)', 'darkgreen'),
                  ('Air_temp', 'Temperature (°C)', 'red'),
                  ('Air_humi', 'Humidity (%)', 'purple'),
                  ('Atm_pre', 'Pressure (hPa)', 'orange')]
        
        for col, label, color in params:
            ax.plot(self.df['time'], self.df[col], linewidth=0.5, color=color, alpha=0.7, label=label)
            
        ax.set_xlabel('Date & Time', fontsize=12)
        ax.set_ylabel('Values', fontsize=12)
        ax.set_title('Consolidated Time Series - All Parameters', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=9)
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d-%b'))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        plt.tight_layout()
        plt.savefig(f'{cons_dir}/consolidated_timeseries.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Consolidated Wind Rose
        fig = plt.figure(figsize=(12, 12))
        ax = WindroseAxes.from_ax(fig=fig)
        ax.bar(self.df['WD'], self.df['WS'], normed=True, opening=0.8, edgecolor='white')
        ax.set_title('Consolidated Wind Rose Diagram - All Data', fontsize=14, fontweight='bold', pad=20)
        ax.set_legend(title='Wind Speed (m/s)', loc='upper right', bbox_to_anchor=(1.3, 1.0))
        plt.tight_layout()
        plt.savefig(f'{cons_dir}/consolidated_windrose.jpg', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Monthly Comparison
        monthly_avg = self.df.groupby('month').agg({
            'WS': 'mean',
            'Air_temp': 'mean',
            'Air_humi': 'mean',
            'Atm_pre': 'mean'
        }).reset_index()
        monthly_avg['month_name'] = monthly_avg['month'].apply(lambda x: get_month_name(x)[:3])
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Consolidated Monthly Averages Comparison', fontsize=16, fontweight='bold')
        
        params = [('WS', 'Wind Speed (m/s)', 'steelblue'),
                  ('Air_temp', 'Temperature (°C)', 'red'),
                  ('Air_humi', 'Humidity (%)', 'purple'),
                  ('Atm_pre', 'Pressure (hPa)', 'orange')]
        
        for idx, (col, label, color) in enumerate(params):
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
        plt.savefig(f'{cons_dir}/consolidated_monthly_comparison.jpg', dpi=300, bbox_inches='tight')
        plt.close()

def main():
    """Main function to run the GUI."""
    root = tk.Tk()
    app = MeteorologicalGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()
