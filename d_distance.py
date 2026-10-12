# This file is used to calculate the two types of distances: Linear distance and Root distance.
# This file is also in charge of sentence length.
# The root word (head = 0) is excluded from both distances.
# Its head is the artificial ROOT node, which is not a word, so there is
# no word-to-word arc to measure. (RD would technically be 1 for this word,
# but we drop the whole row so that LD and RD are always compared on
# exactly the same words.)

# Sentence length
def sentence_length(sentence):
    return len(sentence)

# Linear distance: the separation btw each word and its head
def linear_distance(token):
    return abs(token["id"] - token["head"])

# Root distance: the depth of each dependent
def root_distance(token, by_id):
    steps = 0
    current = token
    while True:
        steps += 1
        if current["head"] == 0: # We are at the ROOT node
            return steps
        current = by_id[current["head"]]

# Put all three values together in a dictionary
def features_distance(tokens):
    by_id = {tok["id"]: tok for tok in tokens}
    length = sentence_length(tokens)
    features = []
    for tok in tokens:
        if tok["head"] == 0:  #The invented ROOT does not have any of these values
            continue
        features[tok["id"]] = {
            "linear_distance": linear_distance(tok),
            "distance_to_root": root_distance(tok, by_id),
            "sentence_length": length,
        }
    return features



