# This file is implemented to show how the arcs are spread over the distances,

import pandas as pd
import b_configuration as config

def main():
    table = pd.read_csv(config.arcs_path())
    config.OUT_DIR.mkdir(parents=True, exist_ok=True)

    for name, column in [("LD", "linear_distance"), ("RD", "root_distance")]:
        # Count frequency that each distances occur
        counts = table[column].value_counts().sort_index()
        result = pd.DataFrame({
            "distance": counts.index,
            "arcs": counts.values,
            "percentage": counts.values / counts.sum() * 100,
        })
        result.to_csv(config.OUT_DIR / f"distribution_{name}_{config.SPLIT}.csv", index=False)

        print(f"\n{name}: {len(result)} different values, from {counts.index.min()} to {counts.index.max()}")
        print(result.to_string(index=False))

if __name__ == "__main__":
    main()