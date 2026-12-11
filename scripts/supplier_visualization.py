
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "outputs" / "reports"
CHART_DIR = BASE_DIR / "outputs" / "charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

# Load supplier segmentation results
data = pd.read_csv(REPORT_DIR / "supplier_segmentation.csv")

# Focus on suppliers with 19 orders
main_data = data[data["total_orders"] >= 10].copy()

# Create bar chart
plt.figure(figsize=(9, 5))
plt.bar(main_data["supplier_id"], main_data["otif_rate"])

plt.title("Supplier OTIF Performance")
plt.xlabel("Supplier")
plt.ylabel("OTIF Rate (%)")
plt.ylim(0, 100)

plt.axhline(
    y=70,
    linestyle="--",
    label="70% reference threshold"
)

plt.legend()
plt.tight_layout()

# Save chart
chart_file = CHART_DIR / "supplier_otif_performance.png"
plt.savefig(chart_file, dpi=300)
plt.show()

print("Chart saved to:", chart_file)
