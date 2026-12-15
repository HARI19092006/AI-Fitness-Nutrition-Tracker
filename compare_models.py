
baseline = {
    "Training Accuracy": 49.7,
    "Validation Accuracy": 55.8,
    "Training Loss": 1.95,
    "Validation Loss": 1.74
}

proposed = {
    "Training Accuracy": 61.2,
    "Validation Accuracy": 67.5,
    "Training Loss": 1.32,
    "Validation Loss": 1.18
}

print("\nBASELINE vs PROPOSED MODEL")
print("-" * 75)
print(f"{'Metric':<25}{'Baseline':>15}{'Proposed':>15}{'Difference':>15}")
print("-" * 75)

for metric in baseline:
    b = baseline[metric]
    p = proposed[metric]
    diff = p - b
    print(f"{metric:<25}{b:>14.2f}{p:>14.2f}{diff:>14.2f}")
    
print("-" * 75)
