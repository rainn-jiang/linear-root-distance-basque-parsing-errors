
# This file is implemented to build the per-arc table that all later analysis reads.
# One row = one arc: the word and its head, with:
# the distances (computed on the GOLD tree),
# and whether Stanza got this word's head (UAS) and head+label (LAS) right.

import csv
import b_configuration as config
from a_conllu_file import read_conllu
from d_distance import features_distance

COLUMNS = [ "sentence_id", "token_id", "linear_distance",
            "root_distance", "sentence_length", "deprel",
            "UAS", "LAS",
            ]

# Make the word-by-word alignment btw the gold sentences and the predicted sentences
def build_row(gold, predictions, exclude_punctuation):
    rows = []
    for gold_sentence, predicted_sentence in zip(gold, predictions):
        # Calculate the distances here, and use the gold trees to avoid mistakes in finding distances
        distances = features_distance(gold_sentence.tokens)
        for gold_token, predicted_token in zip(gold_sentence.tokens, predicted_sentence.tokens):

            # Skip the root word and the punctuation
            if (gold_token["id"] not in distances
                    or exclude_punctuation and gold_token["upos"] == "PUNCT"):
                continue

            # UAS (true = 1, false = 0)
            uas = int(predicted_token["head"] == gold_token["head"])

            # LAS (true = 1, false = 0)
            las = int(uas == 1 and predicted_token["deprel"] == gold_token["deprel"])

            row = {"sentence_id": gold_sentence.sent_id(), "token_id": gold_token["id"]}
            row.update(distances[gold_token["id"]])
            row["LAS"] = las
            row["UAS"] = uas
            row["deprel"] = gold_token["deprel"].split(":")[0]
            rows.append(row)

    return rows

# Outputs
def write_rows(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    # Read the gold trees
    gold = read_conllu(config.gold_path())

    # Read the predictions
    predictions = read_conllu(config.pred_path())

    # Build the Arc Table
    rows = build_row(gold, predictions, config.EXCLUDE_PUNCTUATION)
    write_rows(rows, config.arcs_path())

    uas = sum(r["UAS"] for r in rows) / len(rows)
    las = sum(r["LAS"] for r in rows) / len(rows)
    print(f"{len(rows)} arcs from {len(gold)} sentences  (punctuation excluded: {config.EXCLUDE_PUNCTUATION})")
    print(f"UAS = {uas:.4f}   LAS = {las:.4f}")
    print(f"wrote {config.arcs_path()}")


if __name__ == "__main__":
    main()


