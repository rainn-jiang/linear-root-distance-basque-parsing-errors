# This file is implemented as a CoNLL-U file reader and writer.

# encapsulating all information that belongs to a sentence.
class Sentence:
    def __init__(self, tokens, mwt_lines, empty_lines, meta_lines):
        self.tokens = tokens            # tokens that gets involved in dependency relationships
        self.mwt_lines = mwt_lines      # multi-word token lines, which only has surface record but not dependency properties
        self.empty_lines = empty_lines  # empty lines
        self.meta_lines = meta_lines    # meta-data

# sent_id: to find the id of "sent_id"
    def sent_id(self):
        for line in self.meta_lines:
            if line.startswith('# sent_id'):
                return line.split('=', 1)[1].strip()
        return None

# _parse_feats: parse feature information into a python dictionary
# for example, Case=Erg|Number=Sing ==> {'Case': 'Erg', 'Number': 'Sing'}
def _parse_feats(feats_str):
    if feats_str == '_' or not feats_str:
        return {}
    to_return = {}
    for pair in feats_str.split('|'):
        if '=' in pair:
            f, v = pair.split('=', 1)
            to_return[f] = v
    return to_return

# read_conllu: read the CoNLL-U file
def read_conllu(path_or_text, from_string=False):
    if from_string:
        text = path_or_text
    else:
        text = open(path_or_text, encoding='utf-8').read()
    sentences = []
    tokens, mwt_lines, empty_lines, meta_lines = [], {}, {}, [] #Reference to class Sentence

    def finish_sentence():
        if tokens or meta_lines:
            sentences.append(Sentence(tokens[:], dict(mwt_lines), dict(empty_lines), meta_lines[:]))
        tokens.clear(); mwt_lines.clear(); empty_lines.clear(); meta_lines.clear()

    for raw_line in text.split('\n'):
        line = raw_line.rstrip('\r')
        if line == '':
            finish_sentence()
            continue
        if line.startswith('#'):
            meta_lines.append(line)
            continue
        cols = line.split('\t')
        if len(cols) != 10: # if anything wrong with the format, the line will be skippe
            continue
        token_id = cols[0]
        if '-' in token_id:
            anchor = int(token_id.split('-')[0]) - 1
            mwt_lines[anchor] = line
            continue
        if '.' in token_id:
            anchor = int(float(token_id))
            empty_lines.setdefault(anchor, []).append(line)
            continue
        form, lemma, upos, xpos, feats_str, head, deprel = (
            cols[1], cols[2], cols[3], cols[4], cols[5], cols[6], cols[7]
        )
        tokens.append({
            'id': int(token_id),
            'form': form,
            'lemma': lemma,
            'upos': upos,
            'xpos': xpos,
            'feats': _parse_feats(feats_str),
            'feats_str': feats_str,
            'head': int(head) if head != '_' else None,
            'deprel': deprel,
            'misc': cols[9],
        })
    finish_sentence()
    return sentences

# write_conllu: write the CoNLL-U file
def write_conllu(sentences):
    out_lines = []
    for sent in sentences:
        out_lines.extend(sent.meta_lines)
        for tok in sent.tokens:
            anchor = tok['id'] - 1
            if anchor in sent.empty_lines:
                out_lines.extend(sent.empty_lines[anchor])
            if anchor in sent.mwt_lines:
                out_lines.append(sent.mwt_lines[anchor])
            head_str = str(tok['head']) if tok['head'] is not None else '_'
            out_lines.append('\t'.join([
                str(tok['id']), tok['form'], tok['lemma'], tok['upos'], tok['xpos'],
                tok['feats_str'], head_str, tok['deprel'], '_', tok['misc'],
            ]))
        out_lines.append('')
    return '\n'.join(out_lines) + '\n'
