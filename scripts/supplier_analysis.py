
import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"

# Load journey dataset
journeys = pd.read_csv(DATA_DIR / "da_journey_records.csv")

# Supplier-level analysis
supplier_analysis = journeys.groupby("supplier_id").agg(
    total_orders=("record_id", "count"),
    avg_lead_time=("lead_time_days", "mean"),
    avg_defect_rate=("defect_rate", "mean"),
    otif_rate=("otif", "mean")
).reset_index()

supplier_analysis["otif_rate"] *= 100

print("\nSUPPLIER PERFORMANCE ANALYSIS")
print("=" * 45)
print(supplier_analysis.round(2).to_string(index=False))


print("\nDEFECT RATE DATA CHECK")
print("Minimum:", journeys["defect_rate"].min())
print("Maximum:", journeys["defect_rate"].max())
print("Unique values:", sorted(journeys["defect_rate"].unique()))


# Supplier segmentation based on OTIF

def classify_supplier(otif):
    if otif >= 85:
        return "High Performer"
    elif otif >= 70:
        return "Medium Performer"
    else:
        return "Low Performer"

supplier_analysis["segment"] = supplier_analysis["otif_rate"].apply(
    classify_supplier
)

supplier_analysis["sample_warning"] = supplier_analysis[
    "total_orders"
].apply(
    lambda x: "Small Sample" if x < 10 else "Sufficient Sample"
)

print("\nSUPPLIER SEGMENTATION")
print("=" * 60)

print(
    supplier_analysis[
        ["supplier_id", "total_orders", "otif_rate", "segment", "sample_warning"]
    ].round(2).to_string(index=False)
)



# Save supplier segmentation results

OUTPUT_DIR = BASE_DIR / "outputs" / "reports"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

output_file = OUTPUT_DIR / "supplier_segmentation.csv"

supplier_analysis.to_csv(output_file, index=False)

print("\nSupplier segmentation saved to:")
print(output_file)


# Statistical test: Supplier vs OTIF performance

main_suppliers = ["S001", "S002", "S003", "S004", "S005"]

main_data = journeys[
    journeys["supplier_id"].isin(main_suppliers)
].copy()

# Create a table of OTIF success and failure counts
contingency_table = pd.crosstab(
    main_data["supplier_id"],
    main_data["otif"]
)

contingency_table = contingency_table.reindex(
    index=main_suppliers,
    columns=[0, 1],
    fill_value=0
)

# Perform Chi-square test
chi2, p_value, degrees_of_freedom, expected = chi2_contingency(
    contingency_table
)

print("\nCHI-SQUARE TEST: SUPPLIER vs OTIF")
print("=" * 45)
print("Observed counts:")
print(contingency_table)

print("\nChi-square statistic:", round(chi2, 4))
print("P-value:", round(p_value, 4))
print("Degrees of freedom:", degrees_of_freedom)
print("Minimum expected count:", round(expected.min(), 2))

if p_value < 0.05:
    print("\nResult: Statistically significant association.")
else:
    print("\nResult: No statistically significant association.")


# Calculate Cramer's V
sample_size = contingency_table.to_numpy().sum()

cramers_v = (
    chi2 / (sample_size * min(
        contingency_table.shape[0] - 1,
        contingency_table.shape[1] - 1
    ))
) ** 0.5

print("Cramer's V:", round(cramers_v, 4))


# Save statistical test results

stats_results = pd.DataFrame({
    "Metric": [
        "Chi-square statistic",
        "P-value",
        "Degrees of freedom",
        "Minimum expected count",
        "Cramer's V",
        "Significance level"
    ],
    "Value": [
        round(chi2, 4),
        round(p_value, 4),
        degrees_of_freedom,
        round(expected.min(), 2),
        round(cramers_v, 4),
        0.05
    ]
})

stats_file = OUTPUT_DIR / "supplier_statistical_analysis.csv"
stats_results.to_csv(stats_file, index=False)

print("\nStatistical results saved to:")
print(stats_file)
