"""Test label parsing for all actual class names in class_names.json"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))

with open("models/classifier/class_names.json") as f:
    class_names = json.load(f)

# Import the current parser
from services.prediction import _parse_class_label

print(f"{'Label':<40} {'Crop':<20} {'Leaf Name':<25} {'Disease':<30} Healthy")
print("-" * 115)
for label in class_names:
    crop, disease, is_healthy, leaf_name = _parse_class_label(label)
    ok = "OK" if crop != "Unknown" else "!! UNKNOWN !!"
    print(f"{label:<40} {crop:<20} {leaf_name:<25} {disease:<30} {is_healthy}  {ok}")

# Write to log
results = []
for label in class_names:
    crop, disease, is_healthy, leaf_name = _parse_class_label(label)
    results.append({"label": label, "crop": crop, "leaf_name": leaf_name, "disease": disease, "is_healthy": is_healthy})

with open("test_parsing.log", "w") as f:
    json.dump(results, f, indent=2)
print("\nResults saved to test_parsing.log")
