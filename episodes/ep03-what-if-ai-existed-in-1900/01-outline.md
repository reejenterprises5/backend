# Outline: Can an AI that only knows the past discover something new? (15 min)

Target: 15:00, about 2,200 spoken words at 150 wpm. Third episode. Ep1 and Ep2
were about physical things (electricity, batteries); this one is about the
tool the viewer uses every day, AI chatbots. We explain it with the most
famous discovery in physics. Depth: a curious 14-year-old can follow it. Every
term (training, next-word prediction, ether, absolute time) is explained in
plain words the moment it appears.

**Owner brief:** "something like" Ryan McBeth's "What if AI existed in 1900?
The Relativity Test" (14:54), but not that video. We have not seen its
transcript and we do not copy its title or structure. That video audits one
experiment (GPT-1900). Ours is a **thought experiment told as a story**: we
build our own imaginary AI student in 1900, teach it the way a real language
model learns, and follow it to Einstein's door. GPT-1900 appears for about
30-40 seconds as "someone actually tried this", with modest claims.

**The gap we fill:** most "can AI be creative?" videos argue in the abstract.
We make it concrete. Here is exactly what the AI would have known, here is the
exact sentence it would have needed to say, and here is why its training
pushes it away from that sentence.

## Title options
1. **Could AI Have Beaten Einstein to Relativity?** (44 chars). Recommended.
   It is a clear yes/no question with a famous name and a real stake, and it
   doesn't copy the reference's "existed in 1900" framing. The video answers it
   honestly: "almost certainly not, and the reason will surprise you."
2. **Can AI Discover Something No Human Knows?** (41 chars). The broadest
   question and the best for search ("can AI discover"). It is less visual and
   less specific.
3. **An AI Frozen in 1900 vs. Einstein's Big Idea** (45 chars). Story-first,
   and it matches our "follow one thing" student. Its premise is closer to the
   reference video's.
4. **Why AI Finds It So Hard to Think Like Einstein** (47 chars). Leads with
   the twist. It risks sounding like an opinion piece rather than an explainer.

(vidIQ `vidiq_score_title` is not available in this session, so titles are
unscored. Score them at packaging if the tool becomes available.)

## Hook (first 10 s)
"You use AI chatbots almost every day, but have you ever wondered if one could
discover something brand new? Most people think AI is a giant search engine
that looks up answers, but the reality is completely different."

(37 words, the same length as the owner's own examples. At the channel's 150
wpm that is about 14 s, a little over the "~12 s" guide, so time the voice
preview. The three beats are the
familiar thing, the question, and the myth vs. reality. **The myth:** "AI
looks answers up." Many viewers really believe this. Chapter 2 disproves it
directly: a model stores no answers, it learned to predict the next word. The
payoff then answers the question: it *can* say things nobody wrote, but true
discovery needs the one thing its training discourages.)

Alternative myth if the owner prefers: "Most people think AI already knows so
much it could invent anything, but the reality is completely different." It
is equally believed but harder to disprove cleanly in chapter 2. The
search-engine myth is recommended.

## The one thing we follow
**"Nineteen", an AI student frozen in the year 1900.** This is the orange
spark: a stickman with a small orange glow at its head (its "next guess").
- Start (ch. 1-2): an empty stickman in a huge 1900 library. It learns by
  playing one game billions of times: cover the next word, guess it, check,
  adjust. The orange glow is its guess.
- Its world (ch. 3-4): it has read Newton, Maxwell, the ether, and the news of
  1899. It "knows" what every book agrees on, including that time ticks the
  same for everyone, everywhere.
- The test (ch. 5-6): we sit Nineteen at a desk with the 1900s' biggest
  puzzle, the speed of light that refuses to change. We watch it answer and
  watch the three traps catch it: a sneaky modern book on its shelf, a
  question that whispers the answer, and an answer that only *sounds* right.
- The twist (ch. 7): the young Einstein (a second, plain-ink stickman) walks
  into the same library and reads the same books. He does one thing Nineteen
  can't easily do. He crosses out a line every book agrees on.
- The ending (ch. 8-9): Nineteen gets what a discoverer needs: a lab bench (a
  way to test), and permission to be wrong. It stands at Einstein's door.

The viewer always tracks Nineteen. The beam of light is Nineteen's puzzle, not
a second hero.

## Twist
(Starts at about 9:45, which is 65% of the runtime.)

**Einstein didn't have any secret information. Everything he needed was
already on Nineteen's shelf.** The Michelson-Morley result (1887), Maxwell's
equations, and even Lorentz's "shrinking" fix and Poincaré's doubts about
"at the same time" were all there. The data wasn't missing. The leap was
*deleting* something: absolute time, a belief so obvious that nobody even wrote
it down as an assumption. And a model trained to predict the most likely next
word is, by design, a machine for agreeing with what most of its books say. The
better it learns 1899, the more firmly it "knows" the thing Einstein had to
throw away. This reframes the hook. The problem isn't that the AI can't make
new sentences (it does that constantly). It's that discovery means saying the
sentence the whole library would call wrong.

## Payoff
"An AI doesn't look things up. It's an echo of everything it ever read. An echo
can say things nobody ever wrote, but discovery means saying the one thing all
of them would call wrong, and then proving it."

## Chapters
| # | Chapter | Covers | Min |
|---|---------|--------|-----|
| 1 | Intro | The hook. Meet Nineteen: "Imagine we build an AI, but we only let it read things written before 1900. No internet, no Einstein, no phones." The promise: we'll walk it to the door of the most famous idea in physics and see if it can step through. That shows what today's AI can and can't do. | 0.75 |
| 2 | It doesn't look anything up | How a language model learns, in plain words. The guess-the-next-word game: "The cat sat on the ___". Billions of rounds, and each wrong guess nudges billions of tiny dials (parameters). After training, the books are gone. There is no library inside, only the dials, which is why the "search engine" myth is wrong. To guess well it had to soak up patterns: grammar, facts, even how arguments flow. So it can write sentences nobody ever wrote. Seed for the twist: it learns what is *most likely*, the way most people would say it. | 2.25 |
| 3 | Building the 1900 student | What Nineteen's shelf holds: Newton (absolute space and time, one clock for the universe), Maxwell (light is a wave of electricity and magnetism, with one fixed speed), and the ether (the invisible "sea" light was thought to wave in). What it doesn't hold: Planck's quanta (December 1900), Einstein (1905), airplanes. Someone actually tried this. The researcher Michael Hla trained a model called GPT-1900 on books and newspapers from before 1900 (about 30-40 s, modest claims only). | 1.75 |
| 4 | The puzzle on the desk | The beam of light vs. the ether. If Earth moves through the ether, light should seem faster one way than the other, like swimming with or against a river. Michelson and Morley (1887) looked hard and found no difference. Physicists' patch: Lorentz and FitzGerald suggest moving things shrink just enough to hide it. The puzzle as Nineteen would see it, with everyone's answer: "keep the ether, add a fix." | 2.00 |
| 5 | Ask the machine, trap 1: the leaky library | We ask Nineteen: "Why can't we detect the ether?" A typical answer sounds like a confident 1899 professor. Then the first trap, **leakage**. Old scans are mislabelled, and modern words sneak into "old" books. After training, a model is usually taught to chat using Q&A examples, and if a modern AI wrote those, the future leaks in through the side door. Researchers have to filter hard (GPT-1900's data was filtered for words like "photon"), and it's never perfect. | 1.50 |
| 6 | Trap 2 and trap 3: the whisper and the costume | **Trap 2, the leading question.** "Could it be that time itself runs differently for moving observers?" The question has already done the hard part, and the AI just has to agree. A two-question demo shows open vs. leading. **Trap 3, sounding right vs. being right.** Language models are trained on how answers *sound*. Einstein's paper wasn't a nice paragraph, it was math that made testable predictions. Real check: does the answer predict something new that you can measure? Usually one lucky-sounding sentence in a pile of wrong ones. | 1.75 |
| 7 | Twist: everything was already on the shelf | Einstein in 1905: a patent clerk with *no new experiment*. He read the same shelf. What he did: he took two things everyone accepted (the laws of physics are the same for everyone moving smoothly, and light's speed is fixed) and said, "Then time can't be the same for everyone." He crossed out absolute time. Why that is the hardest sentence for Nineteen: its whole training rewards the most likely next word, and the most likely word in 1899 is "the ether exists, time is absolute." The better the student, the deeper the groove. Light callback: Lorentz had nearly the same equations but kept the old picture. | 2.25 |
| 8 | Could it ever step through? | Honest outlook, no hype. What a discoverer needs that a library can't give: (1) a lab bench, meaning a way to test ideas against the real world rather than against the books; (2) a reward for surprising ideas that *survive* testing, not for sounding like the books; (3) a lot of wrong guesses thrown away. Today's researchers try this with tools, checking, and many attempts (keep general, verify any example). Small 1900 models show "glimpses": GPT-1900 reportedly produced a line resembling Einstein's light-in-packets idea, but its builder says it is far from rediscovering it. The 1900 test is now a real benchmark idea for whether AI can discover things. | 1.75 |
| 9 | Payoff | Recap Nineteen's day in 3 beats: it learned everything (echo), it sounded right (traps), it couldn't cross out the line (twist). The payoff line, answering the hook. Final image. | 1.00 |
| | **Total** | | **15.00** |

Twist position: chapters 1-6 = 10.00 min, so the twist would begin at 10:00
(67%). The tightened word budget below starts it at about 9:45 (65%) by
running ch. 5 short. Both are inside the 60-70% window.

Word budget (150 wpm): ch1 110, ch2 340, ch3 260, ch4 300, ch5 220, ch6 260,
ch7 340, ch8 260, ch9 150, which is about 2,240 words.

Story check: every chapter moves Nineteen forward. It is built (1), learns
(2), gets a shelf (3), gets the puzzle (4), answers and gets caught (5-6),
meets the man who crossed out the line (7), gets a lab bench (8), and takes
the full journey (9).

## Visual ideas
- **The next-word game (ch. 2, reused in 5 and 9):** Nineteen in front of a
  giant open book with one blank. Three guesses float up and the orange one
  wins. Then the library fades away and only a box of tiny dials remains
  inside Nineteen's head: "no books inside."
- **The 1900 shelf (ch. 3, 7):** a single bookshelf with about 3 labelled
  spines (NEWTON, MAXWELL, ETHER), a calendar stuck at "1899", and a door
  marked "1905" with light under it. Nineteen stands at the shelf. In ch. 7 the
  Einstein stickman pulls the same books.
- **Light vs. the ether river (ch. 4):** two swimming stickmen in a river, one
  with the current and one across it, then the orange beam doing the same.
  Michelson-Morley as a cross-shaped table with two beams. The "expected:
  different" stopwatch shows "got: same".
- **The three traps (ch. 5-6):** (1) a book with "1890" on the spine and a
  smartphone falling out; (2) a teacher stickman whispering the answer behind
  their hand; (3) Nineteen in a professor's costume (top hat, monocle) giving a
  speech while a scale labelled "test" tips against it.
- **Crossing out the line (twist, signature shot):** a page that reads "Time is
  the same for everyone." Einstein's hand draws one orange line through it.
  Nineteen holds the same pen, and its hand trembles over the page. The orange
  "most likely word" glow points to the uncrossed version. Final frame (ch. 9):
  Nineteen at the 1905 door, holding a lab instrument, door ajar.

## Risks / facts to verify
For the fact-checker. Keep every GPT-1900 statement modest and attributed.
Several of the hosts below could not be fetched in this session.

1. **GPT-1900 basics (verified on the Hugging Face model and dataset cards).**
   - Base models were trained on "22B tokens of pre-1900 English text"
     ([HF: pre1900_d26](https://huggingface.co/mhla/pre1900_d26_22btok_2epoch)).
   - The corpus card says "every document in this corpus was published before
     the year 1900". Sources are HathiTrust/Internet Archive books, British
     Library books, and AmericanStories newspapers. It has a 3-tier anachronism
     filter: always reject terms like "photon, spacetime, transistor", reject
     documents with 5+ post-1900 year references, and reject documents with 3+
     co-occurring terms like "quantum, nuclear, radiation"
     ([HF: pre1900-corpus](https://huggingface.co/datasets/mhla/pre1900-corpus)).
   - There are several sizes. The d26 card says about 1.7B parameters and the
     d34 cards say 3.29B
     ([HF: physics CLM](https://huggingface.co/mhla/gpt1900-d34-physics-clm-pre1900)).
     The script should not give a size, or should say "a small model, far
     smaller than today's chatbots."
   - The pipeline is base, then physics continued pretraining (pre-1900 physics
     texts), then SFT (instruction tuning), then RL with "physics reasoning
     rewards" ([HF: contradiction RL v6](https://huggingface.co/mhla/gpt1900-d34-contradiction-rl-v6)).
     The physics CLM card notes a "standard" variant that "includes some
     post-1900 data". This supports the leakage point, but don't overstate it.
2. **UNVERIFIED, from secondary sources only:** that Hla generated
   instruction Q&A pairs with modern models (Claude Sonnet 4 / Claude 3 Haiku);
   that he said it is "far from rediscovering the photon" and "too small to do
   meaningful reasoning"; that answers depended heavily on human-prepared
   prompts; that it sometimes reasoned toward the equivalence principle; the
   project name "Machina Mirabilis"; and nanochat as the framework (the HF card
   does link nanochat). Sources:
   [KuCoin news summary](https://kucoin.com/news/flash/ai-model-gpt-1900-mimics-einstein-s-1905-insight-on-light-quanta),
   [36Kr](https://eu.36kr.com/en/p/3990930500221697). Hla's own blog
   (michaelhla.com/blog/machina-mirabilis.html) and officechai.com **could not
   be fetched** (blocked in this session's network). The fact-checker should
   read the primary blog before the script uses any of these. Until then,
   ch. 5 should say "if a modern AI wrote those Q&A examples..." as a general
   risk, not as a claim about GPT-1900.
3. **"Hassabis' test."** Coverage says the experiment tests a definition of
   AGI attributed to Demis Hassabis (train on pre-1900 knowledge, see if it
   finds relativity). We have not verified the wording or the source. Use it
   only if confirmed, and attributed.
4. **Physics history dates.** Michelson-Morley 1887. Maxwell's equations about
   1861-65. Lorentz-FitzGerald contraction 1889/1892. Lorentz transformations
   1899/1904 (the 1904 form is after the cutoff, so check what a pre-1900 shelf
   would really include). Poincaré on simultaneity, "La mesure du temps"
   (1898). Planck's quanta, 14 Dec 1900. Einstein's special relativity paper,
   June 1905. Einstein was a patent office clerk in Bern. Lenard's
   photoelectric measurements were 1902 (after the cutoff, so a 1900 AI
   couldn't know the data Einstein explained). Hertz observed the effect in
   1887.
5. **"No new experiment."** Historians debate how much Michelson-Morley
   influenced Einstein directly (he said it played a minor role). Word it as
   "the facts he needed were already published," not "he was inspired by
   Michelson-Morley."
6. **"Lorentz had nearly the same equations but kept the ether/absolute
   time."** This is broadly accepted ("local time" as a mathematical aid).
   Check the wording so we don't misstate Lorentz or Poincaré.
7. **How LLMs learn.** Next-token prediction (tokens, not exactly words: say
   "word or piece of a word" once). Weights are adjusted by gradient descent.
   Models don't store their training documents as a searchable library, but
   they *can* memorise and repeat some passages. Say "mostly no copies inside"
   rather than "nothing at all." Chat models add instruction tuning and
   feedback training after pretraining.
8. **"Trained to agree with the consensus."** This is an oversimplification:
   sampling can produce unlikely text, and RL can reward other things. Phrase
   it as "its training pulls it toward the most likely, most common answer."
9. **Modern AI discovery examples (ch. 8).** If we name any (e.g. systems that
   found new math or materials), verify each claim and date. The default is
   to keep it general.
10. **Don't copy the reference.** Our title, structure (story of one imaginary
    student plus three traps plus the crossing-out twist) and payoff are
    original. Avoid the phrase "The Relativity Test" and the reference's
    order (photoelectric, then elevator, then prompts, then training records).
    We mention the photoelectric line only once, in ch. 8, and the elevator
    not at all.

## Sources to check
- Hugging Face: [GPT-1900 base d26](https://huggingface.co/mhla/pre1900_d26_22btok_2epoch),
  [pre1900-corpus](https://huggingface.co/datasets/mhla/pre1900-corpus),
  [physics CLM d34](https://huggingface.co/mhla/gpt1900-d34-physics-clm-pre1900),
  [contradiction RL v6](https://huggingface.co/mhla/gpt1900-d34-contradiction-rl-v6),
  [gpt1905 d34](https://huggingface.co/mhla/gpt1905-d34)
- Michael Hla, "Machina Mirabilis" blog post (primary; not reachable in this
  session): https://michaelhla.com/blog/machina-mirabilis.html
- Secondary coverage: [KuCoin news](https://kucoin.com/news/flash/ai-model-gpt-1900-mimics-einstein-s-1905-insight-on-light-quanta),
  [36Kr](https://eu.36kr.com/en/p/3990930500221697), officechai.com article
  on Hassabis' definition (not reachable)
- Physics history: Einstein 1905 "On the Electrodynamics of Moving Bodies";
  Einstein Papers Project (einsteinpapers.press.princeton.edu); Stanford
  Encyclopedia / standard histories on Michelson-Morley, Lorentz, and
  Poincaré 1898
- Reference video (watch only, don't copy): Ryan McBeth, "What if AI existed
  in 1900? The Relativity Test"
