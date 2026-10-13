
# This file is implemented to build the per-arc table that all later analysis reads.
# One row = one arc: the word and its head, with:
# the distances (computed on the GOLD tree),
# and whether Stanza got this word's head (UAS) and head+label (LAS) right.

import csv
import b_configuration as config
from a_conllu_file import read_conllu
from d_distance import features_distance

COLUMNS = [ "sentence_id", "token_id", "linear_distance",
            "distance_to_root", "sentence_length",
            "UAS", "LAS",
            ]

# Make the word-by-word alignment btw the gold sentences and the predicted sentences
def build_row(gold, predictions, exclude_punctuation):
    # Even though this should be fine, still check 2 files have the same number of sentences
    if len(gold) != len(predictions):
        raise ValueError("Not the same number of sentences")

    rows = []
    for gold_sentence, predicted_sentence in zip(gold, predictions):
        # Ensure they are the same sentence and have the same
        # number of words
        if (gold_sentence.sent_id() != predicted_sentence.sent_id()
                or (len(gold_sentence.tokens) != len(predicted_sentence.tokens))):
            raise ValueError("Not the same sentences or they do not have the same number of tokens")


        # Calculate the distances here, and use the gold trees to avoid mistakes in finding distances
        distances = features_distance(gold_sentence.tokens)
        for gold_token, predicted_token in zip(gold_sentence.tokens, predicted_sentence.tokens):
            # Check word i are the same in both predicted and gold files
            if gold_token["id"] != predicted_token["id"]:
                raise ValueError("Not the same token")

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


