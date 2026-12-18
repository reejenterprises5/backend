# Voice QA - Episode 1 (the-city-that-forgets)
53 lines transcribed (faster-whisper small.en, int8); 2 reuse entries skipped. Lines with WER > 0.15: 5 (1.2, 3.3, 4.3, 4.11 and none else); 4 are name/spelling/number/harbour-harbor differences (Kurosaki, Hoshino->Hashino, Ren->Renkirasaki, 'forty-two' vs '42', 'harbour' vs 'harbor'), accepted.
Only 1.2-1-akari-vo ("this city" heard as "the city", WER 0.17) is a possible real slip. Re-recorded once with `--only 1.2`: output byte-identical (Kokoro is deterministic), still WER 0.17. Left as is, flagged for the listen.
Other lines with small diffs (WER <= 0.11) are names or homophones (Hashino/Hoshino, boi/boy, fashion statement punctuation). Full detail: qa.json.

## Preview (voice_preview.mp3, 0.4 s gaps, -16 LUFS)
1. AKARI (V.O.) [1.2-1-akari-vo.wav]: They say this city forgets people.
2. MIO [2.6-1-mio.wav]: Three minutes late, Hoshino. That's a new personal best.
3. AKARI [2.6-2-akari.wav]: Hey, I stopped to pet a cat. That's a valid reason.
4. REN [3.2-1-ren.wav]: Is this spot taken? You always eat up here alone.
5. TEACHER [4.9-1-teacher.wav]: Hoshino, sit down, please. You're interrupting the lesson for no reason.
6. AKARI (V.O.) [4.13-1-akari-vo.wav]: It's happening again, just like Yui. And nobody even noticed.
7. LANTERN [6.7-1-lantern.wav]: The boy, Ren, is not gone yet. The city chews slowly.
8. MIO [7.5-1-mio.wav]: Akari? Why do I know that name?

Claude cannot hear audio: a person must listen for tone and delivery.
