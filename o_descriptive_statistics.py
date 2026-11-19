# This file is to describe the three variables of the arc table:
# the smallest, the median and the largest value of LD, RD and SL

import pandas as pd
import b_configuration as config

table = pd.read_csv(config.arcs_path())

VARIABLES = {
    "LD": "linear_distance",
    "RD": "root_distance",
    "SL": "sentence_length",
}

rows = []
for name, column in VARIABLES.items():
    rows.append({
        "variable": name,
        "min": table[column].min(),
        "median": table[column].median(),
        "max": table[column].max(),
    })
result = pd.DataFrame(rows)

out_file = config.OUT_DIR / f"descriptive_statistics_{config.SPLIT}.csv"
result.to_csv(out_file, index=False)

print(result.to_string(index=False))
print(f"wrote {out_file}")
