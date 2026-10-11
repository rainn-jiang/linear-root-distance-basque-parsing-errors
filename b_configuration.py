# This file is used for configuration setting.
# Other scripts do not import configurations but read the values from here.

from pathlib import Path

# Data
BDT_DIR = Path("/Basque Dependency Parsing/UD_Basque-BDT-master")

# Split
SPLIT = "test"

# Outputs
OUT_DIR = Path("/Basque Dependency Parsing/Outputs")

# Gold-standard treebank file for a split
def gold_path(split=None):
    return BDT_DIR / f"eu_bdt-ud-{split or SPLIT}.conllu"

# Stanza's predicted parse for a split
def pred_path(split=None, tag=""):
    return OUT_DIR / f"pred_{split or SPLIT}.conllu"

# Arc Table
def arcs_path(split=None):
    return OUT_DIR / f"arcs_{split or SPLIT}.csv"

#Stanza
STANZA_LANGUAGE = "eu"
METRIC = "uas"
EXCLUDE_PUNCTUATION = True
