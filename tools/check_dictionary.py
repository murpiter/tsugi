"""Looks every course word up in JMdict (reading and spelling) and prints its first meanings and its frequency for proofreading.
Usage: pip install jamdict jamdict-data wordfreq; node tools/build_course.js dump | python3 tools/check_dictionary.py"""
import json, sys, jamdict, wordfreq
jam = jamdict.Jamdict(); freq = wordfreq.get_frequency_dict('ja')
kata = str.maketrans({chr(c): chr(c - 96) for c in range(0x30a1, 0x30f7)})
PARTICLE = {'こんにちわ': 'こんにちは', 'こんばんわ': 'こんばんは'}
missing = 0
for unit in json.load(sys.stdin):
    for w in unit['clips']:
        if '-s' in w['id']: continue
        kana = w['kana'].replace(' ', '').replace('^', '').replace('|', ''); kana = PARTICLE.get(kana, kana)
        forms = [w['jp'], kana]
        verb = kana.endswith('ます') and w['jp'] not in ('いただきます',)
        found = [e for f in forms for e in jam.lookup(f).entries if kana.translate(kata) in [k.text.translate(kata) for k in e.kana_forms]]
        if not found and verb:   # -masu verbs: the dictionary lists the plain form, named in the note
            found = None
        if found == []: missing += 1
        gloss = 'verb, see its note' if found is None else '; '.join(g.text for g in found[0].senses[0].gloss[:3]) if found else 'NOT FOUND'
        print(f"{w['ro']:20} {w['jp']:12} {freq.get(w['jp'], 0) * 1e6:8.0f}  {gloss}")
print('not found:', missing)
