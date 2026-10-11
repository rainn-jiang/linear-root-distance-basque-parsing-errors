# This file is implemented to run Stanza for predicted dependency arcs

import copy
import b_configuration as config
from a_conllu_file import read_conllu, write_conllu
import stanza
from stanza.models.common.doc import Document

# Convert the sentence into the form that Stanza can take
def sentence_for_stanza(sentence):
    words = []
    for tok in sentence.tokens:
        words.append({
            "id": tok["id"],
            "text": tok["form"],
            "lemma": tok["lemma"],
            "upos": tok["upos"],
            "xpos": tok["xpos"],
            "feats": tok["feats_str"]
        })
    return words

# Make Stanza a predictor to predict the head and dependent for each dependency arc, and make predict the arcs
def predict_with_stanza(sentences):
    nlp = stanza.Pipeline(lang = config.STANZA_LANGUAGE, processors = "depparse", depparse_pretagged = True)
    doc = nlp(Document(sentences))
    return [[(word.head, word.deprel) for word in sentence.words] for sentence in doc.sentences]


# Run the predictor and return sentences in the same form as gold sentences
# but this time, heads and dependents are replaced with one predicted by Stanza
def run(gold):
    sentences= [sentence_for_stanza(sentence) for sentence in gold]
    predictions = predict_with_stanza(sentences)

    predicted_sentences = []
    for gold_sent, prediction in zip(gold, predictions):
        # A deepcopy is necessary
        # so that the original gold sentences will not be covered by our outputs
        the_copy =copy.deepcopy(gold_sent)
        for tok, (head, deprel) in zip(the_copy.tokens, prediction):
            tok["head"] = int(head)
            tok["deprel"] = deprel
        predicted_sentences.append(the_copy)
    return predicted_sentences


def main():
    # Get the file ready
    gold_file = config.gold_path()
    gold = read_conllu(gold_file)
    print(f"read {len(gold)} sentences from {gold_file}")

    # Get the predictions
    predicted = run(gold)

    # Save the outputs
    out_file = config.pred_path()
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(write_conllu(predicted), encoding="utf-8")
    print(f"wrote {out_file}")


if __name__ == "__main__":
    main()
