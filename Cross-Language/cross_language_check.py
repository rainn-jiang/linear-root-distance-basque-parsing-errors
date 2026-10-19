# This file is implemented to compare how linear distance (LD) and distance to root (RD)
# relate to each other in different languages.
# It uses only the GOLD trees of treebanks.
# For every language it reports the Spearman correlation for the two distances


import pandas as pd
import b_configuration as config
from a_conllu_file import read_conllu
from d_distance import features_distance
from pathlib import Path

# Set the path to find the files
TREEBANK_DIR = Path(__file__).parent
TREEBANKS = {
    "Basque": "eu_bdt-ud-train.conllu",
    "English": "en_ewt-ud-train.conllu",
    "Spanish": "es_gsd-ud-train.conllu",
    "German": "de_gsd-ud-train.conllu",
    "Russian": "ru_gsd-ud-train.conllu",
    "Finnish": "fi_tdt-ud-train.conllu",
    "Hungarian": "hu_szeged-ud-train.conllu",
    "Japanese": "ja_gsd-ud-train.conllu",
    "Chinese": "zh_gsd-ud-train.conllu",
    "Hindi": "hi_hdtb-ud-train.conllu",
    "Turkish": "tr_imst-ud-train.conllu",
}


# arc_table: one row for every arc of the treebank, with its LD and RD.
# The same rules as in d_distance.py
# The root word is not considered.
def arc_table(sentences, exclude_punctuation):
    rows = []
    for sentence in sentences:
        features = features_distance(sentence.tokens)
        for tok in sentence.tokens:
            if tok["id"] not in features:
                continue
            if exclude_punctuation and tok["upos"] == "PUNCT":
                continue
            rows.append(features[tok["id"]])
    return pd.DataFrame(rows)

def main():
    results = []
    for language, relative_path in TREEBANKS.items():
        path = TREEBANK_DIR / relative_path
        sentences = read_conllu(path)
        table = arc_table(sentences, config.EXCLUDE_PUNCTUATION)
        # We are building the final output here
        results.append({
            "language": language,
            # Number of sentences in the file
            "sentences": len(sentences),
            # Number of arcs
            "arcs": len(table),
            # We are calculating the Spearman Correlation btw the LD and RD here.
            "spearman_rho": table["linear_distance"].corr(table["distance_to_root"], method="spearman"),
        })
    # We have the table here
    results = pd.DataFrame(results)

    # Outputs
    out_file = config.OUT_DIR / "cross_language_ld_rd.csv"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(out_file, index=False)

    print(results.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(f"\nwrote {out_file}")

if __name__ == "__main__":
    main()