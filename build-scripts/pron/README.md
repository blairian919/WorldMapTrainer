Pronunciation guide (Dec 21, 2026)

1. fetch2.py / fetch3.py: lead wikitext (section 0) of every place, capital and food-card article from en.wikipedia.org. Capital articles come from each country's infobox `capital` link (capmap.json; 34 matched by hand).
2. extract.py / extract2.py: first paragraph only; first {{IPAc-en}} and {{respell}} (plus variants right next to them), first local {{IPA|xx|...}}, and the native name in a lang/langx template just before it. Refs are stripped first.
3. render2.py: renders those templates through Wikipedia's own parser (action=parse), so the text matches what Wikipedia shows.
4. audmeta.py / dl.py: audio= clips named in those templates; licence, author and the Commons mp3 transcode. Clips are re-encoded to mono 40 kbps mp3 (ffmpeg) into pron/<md5(file)[:12]>.mp3.
5. build.py: pron.json. WORD marks names where Wikipedia gives only one word (e.g. Cape Verde -> "Verde"). Food cards only get a pronunciation when the article is about that exact name, plus a hand-checked list (FOOD_OK).
Nothing is invented: places with no pronunciation in their Wikipedia article show none.
