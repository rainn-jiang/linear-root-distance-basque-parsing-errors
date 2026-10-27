# This file is looking at error rates by dependency types,
# and there is visualisation included


import pandas as pd
from a_conllu_file import read_conllu
import b_configuration as config
import matplotlib
import matplotlib.pyplot as plt


def plot_error_rates(result, out_file):
    data = result.sort_values("share_of_overall_errors")      # smallest first, so the largest ends up on top
    columns = ["share_of_head_errors", "share_of_label_errors", "share_of_overall_errors"]
    titles = ["Head errors", "Label errors", "Overall (head + label)"]

    fig, axes = plt.subplots(1, 3, figsize=(12, 8), sharex=True, sharey=True)
    for ax, column, title in zip(axes, columns, titles):
        ax.barh(data.index, data[column] * 100, color="black")
        # white diamond = how much of ALL arcs this relation makes up (the same in every panel)
        ax.plot(data["share_of_arcs"] * 100, data.index, linestyle="", marker="D", markersize=6,
                markerfacecolor="white", markeredgecolor="black", zorder=3, label="Share of all arcs")
        ax.set_title(title)
        ax.set_xlabel("Share of all errors of this kind (%)")
        ax.xaxis.grid(True, color="#dddddd")
        ax.set_axisbelow(True)
    axes[2].legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(out_file, dpi=200)
    plt.close(fig)

def main():
    gold =  read_conllu(config.gold_path())
    predictions = read_conllu(config.pred_path())

    rows = []
    for gold_sentence, predicted_sentence in zip(gold, predictions):
        if gold_sentence.sent_id() != predicted_sentence.sent_id():
            raise ValueError("not the same sentence")

        for gold_token, predicted_token in zip(gold_sentence.tokens, predicted_sentence.tokens):
            if gold_token["head"] == 0 or gold_token["upos"] == "PUNCT":
                continue

            head_error = int(gold_token["head"] != predicted_token["head"])
            label_error = int(head_error == 0 and gold_token["deprel"] != predicted_token["deprel"])

            rows.append({
                "deprel": gold_token["deprel"].split(":")[0],
                "head_error": head_error,
                "label_error": label_error,
            })

    table = pd.DataFrame(rows)
    result = table.groupby("deprel").agg(
        arcs=("head_error", "size"),
        head_errors=("head_error", "sum"),
        label_errors=("label_error", "sum"),
    )
    result["head_error_rate"] = result["head_errors"] / result["arcs"]
    result["label_error_rate"] = result["label_errors"] / result["arcs"]
    result["share_of_arcs"] = result["arcs"] / result["arcs"].sum()
    result["share_of_head_errors"] = result["head_errors"] / result["head_errors"].sum()
    result["share_of_label_errors"] = result["label_errors"] / result["label_errors"].sum()
    result["overall_errors"] = result["head_errors"] + result["label_errors"]
    result["share_of_overall_errors"] = result["overall_errors"] / result["overall_errors"].sum()
    result = result.sort_values("head_errors", ascending=False)

    config.OUT_DIR.mkdir(parents=True, exist_ok=True)
    result.to_csv(config.OUT_DIR / f"error_by_type{config.SPLIT}.csv")
    plot_error_rates(result, config.OUT_DIR /  f"deprel_errors_{config.SPLIT}.png")

if __name__ == "__main__":
    main()


