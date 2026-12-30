# Hand-off: Episode 25 - What Roblox creators really earn (written 2026-12-30)

Plan only. Nothing is approved, recorded or drawn yet. The owner asked for "a plan to
make the video in a separate session"; the planning session took "the video" to mean
an episode about its Roblox money research. **The owner has not confirmed the topic or
the format. Confirm both at the outline gate.**

## 1. Start here
1. Use the cloud environment "backend (voice cloning)" (it allows create.roblox.com).
2. Branch from the newest episode branch, not from the default branch, which stops at Ep 2:
   ```bash
   git fetch origin claude/ep24 claude/fervent-goldberg-25jwnf
   git checkout -b claude/ep25 origin/claude/ep24
   git checkout origin/claude/fervent-goldberg-25jwnf -- channel/handoff-ep25.md
   ```
   If the session's own instructions name another branch to push to, use that name.
   Ep 24 was still in progress when this was written. If a newer branch exists, start there.
   If number 25 is taken, use the next free number.
3. Read CLAUDE.md, `.claude/agents/yt-channel-manager.md`, `channel/lessons.md` (Ep 21 on),
   `channel/hook-examples.md`, `channel/style-guide.md` (Shorts look), and the
   episode-pipeline, idea-outline and script-writing skills. Use Ep 23 as the model.
4. Create the episode:
   ```bash
   python3 pipeline/new_episode.py "how much do Roblox creators really earn" --format short_vertical --number 25
   ```

## 2. Proposed setup (owner confirms at the outline gate)
- Format: vertical Short, about 55 s. Aim for a script estimate of 51-52 s (Ep 21 lesson).
- Look: usual Shorts cartoon look, beanie kid, dark subtitles with a light outline, no 3D.
- Voice: ElevenLabs "Adam - Dominant, Firm", one take per line, about 1 credit per character.
- CTA: "If that surprised you, like, comment, and subscribe for more."
- Alternative: a 10-min stickman episode (Kokoro af_heart) if the owner wants more detail.
- Note: recent episodes are mostly space and science, so this topic is a test for the audience.

## 3. Story
**Titles**
1. How Much Do Roblox Creators Really Make? (recommended: plain question)
2. Where Your 100 Robux Actually Go
3. Can You Get Rich Making Roblox Games?

**Follow one thing:** an orange pile of 100 Robux, from the player to the creator's pocket.
**Myth:** making a Roblox game is easy money.
**Twist:** the typical paid creator earns little, while a tiny top group earns millions.
**Payoff:** "So Roblox can make you rich. It just usually doesn't."

**Draft lines** (starting point for the scriptwriter, not an approved script)

| # | Line | What moves |
|---|---|---|
| 1 Hook | You've seen Roblox everywhere, but have you ever wondered what its creators earn? Many think it's easy money, but the reality is completely different. | Kid at a game screen; "EASY MONEY?" sign gets crossed out |
| 2 | Follow one hundred Robux, spent inside a game. | Orange coins leave the kid's hand and slide into the screen |
| 3 | About thirty go to fees. The creator gets seventy. | The pile splits, 30 / 70 |
| 4 | Turned into real money, those seventy are worth about twenty-seven cents. | 70 coins shrink into a few small coins; "27 CENTS" |
| 5 | And you can't cash out until you've earned thirty thousand. | Locked door, a meter filling very slowly |
| 6 | In 2025, the typical creator in the cash-out program got about fifteen hundred dollars. | Calendar flips; a small stack beside the kid |
| 7 Twist | But the top thousand averaged more than a million each. | Camera tilts up a huge tower next to the small stack |
| 8 Payoff | So Roblox can make you rich. It just usually doesn't. | Kid looks from the tower to his stack and shrugs |
| 9 CTA | If that surprised you, like, comment, and subscribe for more. | Kid waves, three buttons |

## 4. Facts
"Read" = official page opened on 2026-12-30. "Search" = seen only in a search summary.

| Claim | Status | Source |
|---|---|---|
| Creators generally get 70% of Robux spent in their game | Read | https://create.roblox.com/docs/en-us/monetize |
| Standard rate is $0.0038 per earned Robux, so 70 = $0.266 | Read + calculated | https://create.roblox.com/docs/en-us/production/monetization/developer-exchange |
| Minimum cash-out is 30,000 earned Robux ($114) | Read | same page |
| Over 35,000 creators in the program; median $1,550 in 2025 | Read | https://create.roblox.com/docs/en-us/monetize (footnote) |
| Top 1,000 averaged about $1.3M (2025) or $1.4M (Jul 2025 - Jun 2026) | **Search only: must verify** | https://www.panstag.com/2026/09/roblox-creator-economy-earnings.html; look for a Roblox newsroom or SEC source |

**Wording limits**
- "Typical" means the median of people **in the cash-out program**, not of all creators. Most
  creators are not in it, so never say "the average Roblox developer earns $1,500".
- 27 cents is the standard rate. Spending by verified US adults in eligible games pays $0.0054
  (about 38 cents). Put this in the description.
- The 30% covers the marketplace and platform costs. Do not call it theft or a scam.
- Do not say what the player paid for 100 Robux unless a current price is sourced.
- If the top-1,000 figure can't be verified, replace line 7. Do not soften it and keep it.
- No earnings promises or advice. Many viewers may be under 18.
- Date the figures "2025", and re-check the rate on the day the script is approved.

## 5. Visual limits
- No Roblox logo, screenshots, real games or Roblox-style avatars. Draw a generic block game
  and plain orange coins. The word "Roblox" may appear as normal text.
- NASA photos do not fit. Use drawn backgrounds, or free-licence photos with a credit pill.
  Ask the owner which, with one side-by-side picture.
- Orange is only for the Robux and the SUBSCRIBE button. Keep y 1400-1540 clear for subtitles.

## 6. Steps and gates
| Step | Who | Owner gate |
|---|---|---|
| 1 Outline | idea-strategist | **outline** (topic, format, title, look, voice) |
| 2 Script, then fact-check | scriptwriter, fact-checker | **script** (also states the credit cost) |
| 3 Voice | manager, via ElevenLabs | - |
| 4 Voice check | voice-qa-inspector | **voice_preview** (send the full voice) |
| 5 Visuals | visual-artist | - |
| 6 Assembly | video-assembler | - |
| 7 Final check | final-qa-inspector, delivery-manager | **final_watch** |
| After | packaging on request, retrospective, then cleanup | - |

- Read the ElevenLabs balance before the script gate. It is shared with Ep 24: 2,784 of 10,000
  were used before Ep 24's voice (about 670 more). Wait until Ep 24's voice is finished.
- If ElevenLabs is "busy", re-run the same unrun node after 5, 10, 20, then 60 min. Never
  create a second one, because that can charge again.
- After editing a scene, re-render with `--force`. Compare every still with the script first.
- Claude cannot hear audio, so the owner's two listening checks are the real ones.
- Commit and push after every step. No posting and no paid credits without the owner's OK.

## 7. Prompt to paste into the new session
> Make Episode 25 from the plan in `channel/handoff-ep25.md` on the branch
> `claude/fervent-goldberg-25jwnf`. Read the plan first and follow its "Start here" section.
> Start with the outline and stop for my approval.
