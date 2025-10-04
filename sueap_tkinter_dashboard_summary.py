import tkinter as tk
from tkinter import ttk
import random
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation

# Initialize data
data = pd.DataFrame(columns=["Timestamp", "Dustbin (%)", "Traffic Waiting", "Air Quality (ADC)"])
running = False  # simulation flag

# Air quality interpretation
def get_air_quality_status(value):
    if value <= 1000:
        return "GOOD", "green"
    elif value <= 2000:
        return "MODERATE", "yellow"
    elif value <= 3000:
        return "UNHEALTHY", "orange"
    else:
        return "HAZARDOUS", "red"

# Simulate sensor data
def generate_data():
    timestamp = pd.Timestamp.now().strftime("%H:%M:%S")
    dustbin = random.randint(30, 100)
    traffic = random.randint(0, 5)
    air_quality = random.randint(500, 3500)
    return timestamp, dustbin, traffic, air_quality

# Update chart function
def update(frame):
    global data
    if not running:
        return
    timestamp, dustbin, traffic, air_quality = generate_data()
    new_row = {"Timestamp": timestamp, "Dustbin (%)": dustbin,
               "Traffic Waiting": traffic, "Air Quality (ADC)": air_quality}
    data = pd.concat([data, pd.DataFrame([new_row])], ignore_index=True)
    data = data.tail(30)

    # Clear axes
    for ax in axes:
        ax.clear()

    # Plot 1: Dustbin
    axes[0].plot(data["Timestamp"], data["Dustbin (%)"], marker="o", color="green")
    axes[0].set_title("Dustbin Fill Level (%)")
    axes[0].set_ylim(0, 100)
    axes[0].tick_params(axis='x', rotation=45)

    # Plot 2: Traffic
    axes[1].plot(data["Timestamp"], data["Traffic Waiting"], marker="o", color="orange")
    axes[1].set_title("Traffic Waiting (Vehicles)")
    axes[1].set_ylim(0, 5)
    axes[1].tick_params(axis='x', rotation=45)

    # Plot 3: Air Quality
    axes[2].plot(data["Timestamp"], data["Air Quality (ADC)"], marker="o", color="red")
    axes[2].set_title("Air Quality (ADC Values)")
    axes[2].set_ylim(0, 4000)
    axes[2].tick_params(axis='x', rotation=45)

    # Air Quality Status
    status, color = get_air_quality_status(air_quality)
    axes[3].axis("off")
    axes[3].set_title("Air Quality Status", fontsize=12, fontweight="bold")
    axes[3].text(0.5, 0.5, f"Current Status: {status}",
                 color="white", fontsize=18, fontweight="bold",
                 ha='center', va='center', bbox=dict(facecolor=color, boxstyle="round,pad=1.0"))

    plt.tight_layout()
    plt.subplots_adjust(top=0.9)
    canvas.draw()

    # Update summary dashboard
    update_summary(status)

# Update summary panel
def update_summary(aqi_status):
    if len(data) == 0:
        return

    avg_dustbin = round(data["Dustbin (%)"].mean(), 1)
    max_traffic = data["Traffic Waiting"].max()
    current_air = data["Air Quality (ADC)"].iloc[-1]

    summary_dustbin.set(f"{avg_dustbin} %")
    summary_traffic.set(f"{max_traffic} vehicles")
    summary_air_quality.set(aqi_status)

# Start and Stop controls
def start_simulation():
    global running
    running = True

def stop_simulation():
    global running
    running = False

# Create main Tkinter window
root = tk.Tk()
root.title("Smart Urban Efficiency Analytics Platform (SUEAP)")
root.geometry("1150x900")

# Title label
ttk.Label(root, text="Smart Urban Efficiency Analytics Platform (SUEAP)",
          font=("Segoe UI", 16, "bold")).pack(pady=10)

# Summary Dashboard Frame
summary_frame = ttk.LabelFrame(root, text="City Summary Dashboard", padding=10)
summary_frame.pack(fill=tk.X, padx=10, pady=5)

summary_dustbin = tk.StringVar()
summary_traffic = tk.StringVar()
summary_air_quality = tk.StringVar()

ttk.Label(summary_frame, text="Average Dustbin Fill Level: ", font=("Segoe UI", 12)).grid(row=0, column=0, padx=10, pady=5, sticky="w")
ttk.Label(summary_frame, textvariable=summary_dustbin, font=("Segoe UI", 12, "bold"), foreground="green").grid(row=0, column=1, padx=10, pady=5, sticky="w")

ttk.Label(summary_frame, text="Peak Traffic Detected: ", font=("Segoe UI", 12)).grid(row=1, column=0, padx=10, pady=5, sticky="w")
ttk.Label(summary_frame, textvariable=summary_traffic, font=("Segoe UI", 12, "bold"), foreground="orange").grid(row=1, column=1, padx=10, pady=5, sticky="w")

ttk.Label(summary_frame, text="Current Air Quality: ", font=("Segoe UI", 12)).grid(row=2, column=0, padx=10, pady=5, sticky="w")
ttk.Label(summary_frame, textvariable=summary_air_quality, font=("Segoe UI", 12, "bold")).grid(row=2, column=1, padx=10, pady=5, sticky="w")

# Create matplotlib figure
fig, axes = plt.subplots(4, 1, figsize=(8, 8))
fig.suptitle("Live City Metrics Dashboard", fontsize=13, fontweight='bold')

# Embed matplotlib figure in Tkinter
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Control Buttons
frame = ttk.Frame(root)
frame.pack(pady=10)
ttk.Button(frame, text="Start Simulation", command=start_simulation).grid(row=0, column=0, padx=10)
ttk.Button(frame, text="Stop Simulation", command=stop_simulation).grid(row=0, column=1, padx=10)
ttk.Button(frame, text="Exit", command=root.destroy).grid(row=0, column=2, padx=10)

# Matplotlib animation
ani = FuncAnimation(fig, update, interval=2000)

# Run GUI
root.mainloop()
