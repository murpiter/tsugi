# Tsugi

A quiet game for learning Japanese words from zero, with a Russian and an English interface. Everything Japanese is shown in romaji. The player walks down a cracked path of stepping stones through ink-painted places of Japan, matches words with meanings and with sound, and mends each stone with gold.

The name comes from *kintsugi*, mending broken pottery with gold, and also means "next".

Level 1, spring: 8 units, 24 lessons, 8 quizzes, 144 words, 45 phrases. Seven more levels are planned.

## Run

No build tools and no dependencies are needed to play: it is plain HTML, CSS and JavaScript in `site/`.

    npm start            # http://localhost:8124
    npm run build        # compiles the course, writes files.json and sw.js (offline play)

Every push to `main` checks the course and publishes `site/` to GitHub Pages (`.github/workflows/pages.yml`). Settings > Pages > Source has to be "GitHub Actions".

## Checks

    npm run check:content    # course format, look-alike answers, voice coverage, no kana or kanji anywhere on the site
    npm run check:play       # plays every lesson and quiz in a browser
    npm run check:touch      # real taps: a lesson, the Back button, offline play, moving progress
    npm run check:phones     # every screen on five phone sizes, writes contact sheets to shots/

The last three need `npm install`, a running `npm start` and a finished `npm run build`. Set `UI=en` for the English interface.

## Course

`tools/course/level1.txt`, one line per word:

    @unit | picture | title ru / en | place ru / en
    tip | grammar in a few sentences, ru / en
    lore | about the place, ru / en
    - lesson title ru / en
      id | kana | kanji | ru | en | note ru | note en
    > kana | kanji | ru | en | form = ru = en ; form = ru = en

Romaji is made from the kana by `tools/build_course.js`: revised Hepburn with macrons (ō, ū), particles as they sound (wa, e, o). Kana and kanji exist only for the voice and for proofreading and never reach the site.

**Never rename or reuse a word id.** Saved progress refers to it. Words that read the same get a suffix: `ame-rain`, `hana-flower`.

`tools/check_dictionary.py` compares every word and reading with JMdict.

## Voice

Synthesized, not recorded: the Japanese voice `jf_alpha` of [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) by hexgrad.

- Licence of the model and its voices: Apache License 2.0. It allows use, changes and redistribution, commercial use included. The recordings in `site/audio` were made with it and may be redistributed with this project.
- The model card credits the Koniwa corpus (`tnc`, CC BY 3.0) among the Japanese training audio: https://github.com/koniwa/koniwa
- Pitch accent comes from the Open JTalk dictionary (modified BSD licence) through pyopenjtalk, with corrections in `tools/make_audio.py`, and is redrawn inside the model.

To render again:

    node tools/build_course.js dump | python3 tools/pick_audio.py MODEL_DIR     # picks the clearest take for new words
    node tools/build_course.js dump | python3 tools/make_audio.py MODEL_DIR site/audio

Known limit: no native speaker has checked the recordings. A speech recogniser understood 177 of the 189 finished clips; the doubtful ones are hon, ocha, heya, go, hyaku, toshi, pan, shio, ie, en, Nihonjin and "Hyaku en desu".

## Pictures

Drawn by code in `tools/sumi.py` (ink, paper, brush), `tools/scenes.py` (places) and `tools/sprites.py` (stones, bowls, badges). No existing artwork is used.

    python3 tools/scenes.py site/img && python3 tools/sprites.py site/img     # numpy, opencv-python

## Other credits

- Fonts: Spectral (Production Type) and Ysabeau Office (Christian Thalmann), SIL Open Font License 1.1.
- Words were proofread against [JMdict](https://www.edrdg.org/jmdict/j_jmdict.html), property of the Electronic Dictionary Research and Development Group, used under its licence (CC BY-SA 4.0). Frequency order was compared with wordfreq. Neither is included here.

Progress is kept in the browser's localStorage. Nothing is sent anywhere.
