
import psutil
import time
import csv
from datetime import datetime

INTERVAL = 1

with open("system_metrics.csv", "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "Timestamp",
        "CPU_Percent",
        "RAM_Percent",
        "RAM_Used_MB",
        "RAM_Available_MB"
    ])

    print("Monitoring started... Press CTRL+C to stop.")

    try:
        while True:

            cpu = psutil.cpu_percent(interval=None)

            memory = psutil.virtual_memory()

            timestamp = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            writer.writerow([
                timestamp,
                cpu,
                memory.percent,
                round(memory.used / (1024**2), 2),
                round(memory.available / (1024**2), 2)
            ])

            file.flush()

            print(
                f"CPU: {cpu}% | "
                f"RAM: {memory.percent}% | "
                f"Used: {memory.used / (1024**3):.2f} GB"
            )

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
