# What?! — Results log & daily improvements (the "pipeline doc's Results log")

> **20 Dec 2026, 12:34 SAST: Claude Code is taking over the channel** (Owen's decision). The full handoff is in `HANDOFF.md` in the repo Owen-crypto-crtl/-What-Videos (also in this project as `claude/claude-code-handoff.md`). This claude.ai chat's daily build task has been turned off. From now on, Claude Code makes, posts and logs the videos; keep this log up to date in the repo at `docs/results-log.md`.


Owen, 13 Dec: "look at the results everyday and make the channel better each day."
Owen, 18 Dec: "we must persist but just make the videos go viral through research on how to." The research and **Format v2** (60–90 s, 7-beat story) are in `creative-playbook.md`.
Every daily run:
1. Log the numbers below.
2. Judge yesterday's test.
3. Log today's change.

**Key number:** Studio "Viewed vs swiped away", target 70%+. Ours was ~51–56% when last seen. Owen was asked on 18 Dec to screenshot it.

**Where numbers come from:**
- YouTube Studio via Chrome, when Owen's laptop is awake. It gives stayed % and subs.
- Otherwise Buffer metrics (`list_posts` with includeMetrics) give views, likes and comments. Buffer refreshes them about once a day and has no stayed % or subs.

## ⚠️ Posting limit: Buffer lets 1 YouTube post through per ROLLING 24 hours
- Found 20 Dec: Santa (due 19 Dec 18:00) failed with "daily posting limit reached" because Search Bar went out 23 h 53 min earlier (Buffer sent it 7 min late). Buffer sends posts 0–7 min after their due time.
- **Rule:** every post must be due at least 24 h 30 min after the previous one. Alternate times (17:30, 18:00, 18:30…) rather than the same time every day.
- **Two chats share this Buffer** (this project and Owen's growth chat / Claude Code session 016bUTnrAiswnmggjmcws87w, branch `claude/confident-gates-s5f2bo`). Run `list_posts` before booking any day.
- The real fix is connecting YouTube directly (Composio toolkit `youtube`, or the YouTube API).

**Queue (20 Dec):**
| Slot (SAST) | Video | Booked by | Buffer post |
|---|---|---|---|
| 20 Dec 17:30 | You Only Get 10,000 Words (Format v2 #2, 54.8 s) | this project (moved from 18:00 for spacing) | 6b26a60cc7a6e541bdd102be |
| 21 Dec 18:00 | Santa Screen Time v2 (46 s cold-open cut) | growth chat | 6b26f250cdca2b4c2a3b9e85 |
| 22 Dec 18:30 | Grandma (104) Got Banned From The Gym (Huss 3, 26 s) | growth chat (moved from 18:00 for spacing) | 6b276c23544619e160e687c4 |
| 23–24 Dec | probably More Friends = Taller and Naughty List (built by the growth chat, not booked yet) | growth chat | — |
| 25 Dec ~19:00 | Weekly compilation Vol. 1 (9:15, 16:9, regularVideo), built and pushed (`videos/InThisTown_Compilation_Vol1.mp4`), NOT scheduled yet | this project | — |
| (19 Dec) | Santa v1 (64.6 s) failed, never posted; replaced by Santa v2 | | 6b25aff6025ce1998cbd73e2 (error) |

## Results log
| Date posted | Video | Len | Views (when checked) | Likes | Notes |
|---|---|---|---|---|---|
| 10 Dec 18:00 | Battery | 68 s | 1,725 | 18 | 56% stayed |
| 11 Dec 23:08 | Patrick | 88 s | 1,057 | 15 | 60% stayed |
| 12 Dec 19:30 | Laugh Tax | 40 s | 1,052 | 12 | 55% stayed, 4 comments |
| 13 Dec 00:00 | Pay With Your Age | 37 s | 1,363 | 14 | 52% stayed |
| 13 Dec 22:07 | Huss: Except Me | 22 s | 1,441 | 12 | trend + phonk |
| 14 Dec 00:10 | Huss: Grandma | 28 s | 1,444 | 20 | best like rate |
| 14 Dec 22:15 | The Lie Inch | 28 s | 1,283 | 15 | end text |
| 15 Dec 00:20 | 3 A.M. Reflections | 31 s | 1,381 | 17 | horror, end text |
| 16 Dec 00:25 | Snow Only Falls on Good People | 28.6 s | 1,122 | 7 | flash-forward open: worse, dropped |
| 17 Dec 18:05 | Everyone Plays GTA 6 Except Me | 25.6 s | 1,181 (day 2) | 12 | trend title. youtube.com/shorts/wGJV0qvesfM |
| 18 Dec 18:06 | Your Last Search Floats Above You | 26 s | 1,005 (~13 h) | 9 | youtube.com/shorts/benu-WwNvbQ |
| 19 Dec 18:00 | Santa Checks Your Screen Time | 64.6 s | — | — | **FAILED to post** (rolling 24 h limit); replaced by the growth chat's 46 s v2 on 21 Dec |
| 20 Dec 17:30 | You Only Get 10,000 Words | 54.8 s | — | — | Format v2 #2 + character voices (Grandma bf_emma, Mia af_heart) |

**Pattern:** every video so far stalls at ~0.9–1.7k views. That is the seed-audience test. Not enough people choose to view or keep watching, so YouTube stops pushing.

## Daily improvements
| Day | Change tested | Result | Keep? |
|---|---|---|---|
| 12 Dec | Length cut to 37–41 s | ~41–42% viewed vs ~28% | ✅ |
| 13 Dec | Trend (Huss) + our phonk + 22–28 s | best views (~1.44k), best likes | ✅ trends + beats |
| 14 Dec | "NEW TOWN EVERY DAY" end text | views unchanged; subs not measured | ✅ (harmless) |
| 15 Dec | Flash-forward cold open + VHS rewind | Snow: 892 views/6 likes on day 1 (worst) | ❌ dropped |
| 15 Dec (Owen) | Livelier narrator (bm_fable 1.12×, +1.5 st) | no clear lift | keep until Chatterbox (needs huggingface.co allowed) |
| 16 Dec | Title = the exact trend phrase (GTA 6) | 1,181 by day 2, the normal range | neutral |
| 18 Dec | **Format v2:** 60–90 s mini-story. Rule spoken at 0 s → 3–5 funny townspeople → "but me" → the WANT → a 3-step plan with DAY labels → the whole town watching → flip ending. Based on the viral In This Town videos, which are 1–3 min stories (36.7M, 13.9M, 8M views) | judge on Santa (19 Dec): views at 24 h, likes, and Viewed vs swiped if Owen sends it | ? |
| 19 Dec | Other characters speak in their own voices (Grandma, Mia) instead of the narrator voicing everyone — to cut the "same AI voice" feel. Tool: `voices.json` in the workdir, read by `itt_voice.py` | judge on 10,000 Words (20 Dec) | ? |
| 20 Dec | No new Short built: queue full to 22 Dec (the growth chat has 2 more built). Built the weekly long-form compilation instead (tools/whatif/compilation.py). Weekly review is in creative-playbook.md | — | — |

## 20 Dec: Claude Code session takes over (one Claude runs the channel now)
- Merged the growth-chat branch into main. words_shots.py and assets/scripts/words were kept.
- Fixed queue spacing. Friends was due 23.5 h after Huss 3, so it would have failed. Moved it to 19:00 and Naughty List to 19:30.
- Booked compilation Vol. 1 (regularVideo) for 25 Dec at 20:00.
- Daily loop is now trig_01PK2UgV7xwUj84hq5oCVBie, 08:17 SAST. The old claude.ai daily task was already off.

| When (SAST) | Video | Buffer post |
|---|---|---|
| 20 Dec 17:30 | You Only Get 10,000 Words | 6b26a60cc7a6e541bdd102be |
| 21 Dec 18:00 | Santa Screen Time v2 (46 s) | 6b26f250cdca2b4c2a3b9e85 |
| 22 Dec 18:30 | Grandma Banned From The Gym (Huss 3) | 6b276c23544619e160e687c4 |
| 23 Dec 19:00 | More Friends = Taller | 6b279aaec7a6e541bd22e6b5 |
| 24 Dec 19:30 | Who Is Number One on Santa's Naughty List? | 6b27a65fba690c34a136bcde |
| 25 Dec 20:00 | Compilation Vol. 1 (9:15, long-form) | 6b27b016c7a6e541bd2a9397 |
| 26 Dec 20:30+ | free (Huss 4 "Grandma vs Santa", Boxing Day, script ready) | |

## 20 Dec: YouTube connected through Composio (youtube_trica-distal, channel UCW0-d8zNhJRzfAu1WaMgnKA)
- Daily stats come from YOUTUBE_QUERY_ANALYTICS: ids channel==MINE, dimensions video, sort -views, maxResults ≤200. Metrics: views, averageViewPercentage, subscribersGained, likes, comments.
- Composio can also list comments and upload directly. That removes Buffer's 1-post-a-day limit if needed.
- Subs gained per video (1–19 Dec): Battery 6, L75W1S3CgXw 5, Laugh Tax 3, the rest 0–2.
- 20 Dec 17:31: 10,000 Words posted OK.
- Booked: Huss 4 "Grandma vs Santa" on 26 Dec 20:30 (6b27d272c7a6e541bd387869); "Height = Bank Balance" (20 s, first video built to the retention rules) on 27 Dec 21:00 (6b282e80544619e160328940).

## Daily scoreboard (Owen, 20 Dec: "don't settle, shoot higher every day")
Rule: each day's target is above the best recent day. Analytics run about 3 days behind, so each row gets filled in when the data arrives.
Records to beat: **2,935 views in a day** (13 Dec), **6 subs in a day** (10 Dec), **117% average view percentage** (15 Dec; viewers rewatching).

| Day | Views | Subs | Avg view % | Likes | Target (views / subs) | Hit? |
|---|---|---|---|---|---|---|
| 8 Dec | 720 | 2 | 52 | 4 | — | — |
| 9 Dec | 1,232 | 5 | 48 | 14 | — | — |
| 10 Dec | 1,746 | 6 | 42 | 19 | — | — |
| 11 Dec | 920 | 2 | 44 | 12 | — | — |
| 12 Dec | 2,488 | 3 | 67 | 26 | — | — |
| 13 Dec | 2,935 | 2 | 61 | 31 | — | — |
| 14 Dec | 2,661 | 2 | 75 | 30 | — | — |
| 15 Dec | 923 | 2 | 118 | 12 | — | — |
| 16 Dec | 240 | 1 | 63 | 4 | — | — |
| 17 Dec | 1,209 | 2 | 78 | 11 | — | — |
| 18 Dec | 1,017 | 1 | 84 | 10 | — | — |
| 19 Dec | 20 | 0 | 29 | 0 | — | no post that day (Buffer limit) |
| 20 Dec | 925 | 1 | 63 | 10 | — | — |
| 21 Dec | 1,170 | 3 | 65 | 10 | 3,000 / 8 | no |
| 22 Dec | 1,149 | 2 | 62 | 9 | 3,000 / 8 | no |
| 23 Dec | 1,057 | 3 | 152 | 7 | 3,000 / 8 | no |
| 24 Dec | 1,251 | 0 | 89 | 0 | 3,000 / 8 | no |
| 25 Dec | 837 | 3 | 100 | 6 | 3,000 / 8 | no (data may still grow) |
| 26 Dec | 1,166 | 0 | 75 | 3 | 3,000 / 8 | no |
| 27 Dec | 922 | 1 | 89 | 9 | 3,000 / 8 | no |
| 28 Dec | 185 | 0 | 89 | 0 | 3,600 / 10 | no (last YouTube post was 28 Dec 01:03; data may still grow) |
| 29 Dec | 26 | 0 | 28 | 0 | 3,600 / 10 | no (no YouTube post: Buffer block) |
| 30 Dec | 6 | 0 | 19 | -1 | 3,600 / 10 | no (no YouTube post: Buffer block) |
| 31 Dec → | fill in when YouTube Analytics has it (~3 days late) | | | | 3,600 / 10 | |

Ladder: the target goes up about 20% each week we hit it. Week of 21 Dec: 3,000 views and 8 subs a day. Week of 28 Dec: 3,600 and 10. Then 4,300 and 12. A miss means writing down why, and the next video changes one thing.
Problem the numbers show: views come in spikes (2.9k), then drop to 240. The fix is posting every day with no gaps, and more series parts so people come back.

## 20 Dec: TikTok connected in Buffer (channel 6b283fed01be4a856c8e3dbf, @whatstories4u)
- TikTok goes out at 01:30 SAST (6:30 p.m. New York), when the US evening scroll peaks. Starting with our best YouTube videos:
  - 21 Dec: Huss: Grandma (6b2841fbf2c012c1b77f650a)
  - 22 Dec: Huss: Except Me (6b2841fe776224d708042e1c)
  - 23 Dec: Pay With Your Age (6b284201776224d708042e65)
- Buffer's free queue is now full (10 posts). Add one TikTok each time a post goes out.
- Instagram isn't connected yet; Owen is stuck on the login (the Instagram app hijacks the link). Try again from a computer.
- YouTube Data API through Composio hit its daily quota on 20 Dec (video details failed). Analytics still works. Keep Data API calls few (comments, uploads).

## 21 Dec: Instagram connected (Buffer channel 6b28bfab01be4a856c962fd6, @whatstories4u, business)
- The 10-post limit is per channel, not shared across channels.
- Instagram Reels go out at 19:00 SAST (noon New York, Instagram's US lunchtime peak):
  - 21 Dec: Huss Grandma
  - 22 Dec: Except Me
  - 23 Dec: Pay With Your Age
  - 24 Dec: 3 A.M. Reflections
- TikTok goes out at 01:30 SAST. 24 Dec: 3 A.M. Reflections (6b28bd7b544619e16062f9db). First TikTok sent 21 Dec 01:31: tiktok.com/@whatstories4u/video/7721532526661045510
- Daily loop: keep YouTube, TikTok and Instagram each 3+ days ahead. Every new YouTube Short also goes to TikTok and Instagram.

## 21 Dec: Owen steps away. Claude runs all 3 channels (orders now in docs/creative-playbook.md)
- Playbook rewritten into one current rule set. The old notes moved to docs/playbook-history.md ("No Part 2s" and "60–90 s" removed).
- **Posting-time lock removed.** Why: 12–14 Dec were best because they had 2 posts a day each, not because of the hour. Times get tested over 2+ weeks before any lock.
- YouTube queue re-spaced to 24 h 30 min gaps (SAST):
  | Date | Time | Video |
  |---|---|---|
  | 21 Dec | 22:00 | Santa |
  | 22 Dec | 22:30 | Huss 3 |
  | 23 Dec | 23:00 | Friends |
  | 24 Dec | 23:30 | Naughty |
  | 26 Dec | 00:00 | Compilation |
  | 27 Dec | 00:30 | Grandma vs Santa |
  | 28 Dec | 01:00 | Height |
  - These still land on the right US days: the compilation goes out on Christmas Day afternoon in the US, and Grandma vs Santa on Boxing Day.
- Error check: the only failed post is Santa v1 (19 Dec, "daily limit"). It was replaced by Santa v2, due tonight, so there's nothing to repost.

## 21 Dec: usage savers on
- Caveman mode is on for chat replies. Docs and commits stay in plain English.
- Context Mode plugin 2.2.23 is installed (user scope) and `doctor` passes. Node 24.24.0 is in /opt/node24, symlinked at /root/.local/bin/node, which comes before node22 on PATH. The environment setup script now does both. Its hooks load at the next session start or worker restart.

## 21 Dec daily run
- Errors: none new.
- YouTube data runs to 18 Dec: 1,017 views, 1 sub. All-time: 16,091 views, 28 subs gained, 8 lost (net ~20), 64 h watched.
- Queues:
  - YouTube is booked to 28 Dec.
  - TikTok and Instagram are now booked to 27 Dec, re-using existing videos: Santa v2 on 25 Dec, Grandma vs Santa on Boxing Day, Grandma Gym on 27 Dec.
- Pipeline: voice B is wired in. Set `"engine": "chatterbox"` in voice.json and add emo.json {key: calm|normal|hyped|shock}. tools/whatif/cbx_voice.py runs in the cbx venv; cast lines stay on Kokoro.
- Lesson: parallel Buffer calls die when the worker restarts. Make posts one at a time.
- Today's test: a new opening frame on the next build (Grandma mid-action in frame 1, plus a hook text question).
- Built "Grandma's New Year's Resolution Came True" (23.8 s). It's the first video on voice B with per-line emotion. Today's test is the new opening frame: Grandma rocketing through fireworks, with the hook text "GRANDMA'S RESOLUTION CAME TRUE".
  - Booked: YouTube 29 Dec 01:30 (6b28e46982eed0c95ffbf6b5), TikTok 28 Dec 01:30, Instagram 28 Dec 19:00.
  - Judge on stayed % vs the older openings.
- Queues now: YouTube to 29 Dec, TikTok and Instagram to 28 Dec.

### 21 Dec — usage fix
- Old daily run fired into the huge main chat (whole history re-sent each turn = "messages" usage). Disabled trig_01PK2UgV7xwUj84hq5oCVBie.
- New daily run trig_01NMgaHvrCrGVe3ZbuSzvmAs starts a fresh small session each day (08:17 SAST). Env setup script installs the pipeline.
- It needs the Buffer and Composio connectors added by Owen (the tool can't attach them).

### 22 Dec — trend note (from Owen)
- @acoctagon "What if a Taxi entered a Formula 1 championship": 539k views, 168k likes, 31k shares, 59 s, SA animated, #southafrica #festive.
- Lesson: local SA hooks (minibus taxi culture) plus the "What if X entered Y" format go viral. Shares are 6% of views (very high).
- Test idea (own story, not a copy): "Grandma drives a taxi" Huss episode or "In this town, taxis never stop". Short, Grandma in the first second, SA flavour.
- @oomsnor "Kry parkering by die mall" (Afrikaans, 29 s): 58.9k views, 2.2k shares. Second proof: everyday SA situations go viral.
- Owen wants Zulu / Afrikaans / Xhosa videos (each its own idea, compare later). Blocker: no free TTS voice for zu/xh/af (MMS models not public, Chatterbox has none). Plan: Owen or a friend who agrees records the lines; until then, English voice B with SA settings and slang (mall parking, taxi, load shedding, braai).

### 22 Dec: local SA language run (Owen: "make the Afrikaans, Zulu and Xhosa voices")
- Voice: Sema Afro TTS (travis-moore/sema-tts-afro, Apache-2.0, F5-TTS) clones voice B into isiZulu, isiXhosa and Afrikaans. Script: tools/whatif/f5_voice.py. Install: copy the cbx venv to /home/claude/f5/venv, then `pip install f5-tts==1.1.22`. Set voice.json {"engine":"f5"}. Ref transcript: assets/voices/narrator_ref.txt. Speed is about 3 min per line on CPU.
- English subtitles come from subs.json. Music: our own amapiano-style groove (music.amapiano).
- Three different ideas:
  - Zulu: Gogo's taxi, videos/InThisTown_GogoTaxi_Zulu.mp4
  - Xhosa: Makhulu glows in load shedding, InThisTown_LoadShedding_Xhosa.mp4
  - Afrikaans: Ouma braais everything, InThisTown_OumaBraai_Afrikaans.mp4
- Risk: the Zulu and Xhosa wording is AI-written. Watch the comments for corrections and fix the wording in the next ones.
- Plan: post across all 3 apps. Compare stayed %, views, shares and comments per language against English. Mix about 1 in 3 local videos until a formula shows.

### 22 Dec: dance-format note (from Owen)
- @studgang.tv "In this town, everyone dances to WASSUP" (AI, 17 s): 808k views, 112k likes, 16.7k shares, 2k comments. The account has 78.6k followers. The dance song looks like their own sound.
- The format: the AI voice states the rule, then the dance song cuts the voice off and the whole town dances. It's short (17 s), so it gets lots of rewatches.
- Our version, with no one else's audio: an original "Huss Huss Huss" dance drop (music.py) with the whole town dancing in sync, Grandma leading. If people reuse our sound, that's free growth.
- Searching TikTok for more examples needs a paid tool (GetAnyAPI, about $0.0006 per search), so waiting for Owen's OK.
- TikTok search (6 searches through GetAnyAPI, about $0.004, Owen approved). Top "In this town" and dance hits from the past 30 days:
  - vortexoxy "In this town you have to dance to save your butt": 758k views, 152k likes, 46k shares, 98 s.
  - gxku05 "if it doesn't like your dance, it eats you": 711k views, 8 s.
  - sanjistories5 "In this town everyone listens to Ariana Grande": 324k views, 18.5k shares.
  - studgang "everyone dances to WASSUP": 808k views, 17 s.
  - Roblox-style "In this town" stories of 100–130 s also reach 0.4–1.1M views.
  - SA: #amapianodancechallenge2026 is active.
- Lessons:
  - Dance plus STAKES ("dance or else") gets the most shares.
  - "Everyone listens to <famous artist>" rides fandoms, but uses their songs, so we skip it (copyright and reused-content risk).
  - Very short loops (8–17 s) and long stories (100 s) both work.
- Next videos, all with our own audio:
  1. "In this town, if you stop dancing, Grandma catches you." The rule is spoken, our own Huss drop cuts it off, and the whole town dances while Grandma hunts anyone who stops. 15–20 s.
  2. An 8–10 s ultra-short loop: "In this town, everyone dances when Grandma sneezes."
  3. Local SA: "In this town, the log drum controls your legs" (amapiano).

### 23 Dec: series note (from Owen)
- @maria.blockalupe "Part 4 | We on the run foo…" (Roblox-style animated "in my hood" story): 8.3M views, 1.3M likes, 85k shares, 13k comments, 120 s. The account has 531k followers.
- Lesson: ONE recurring main character in an ongoing story with numbered parts and a cliffhanger at the end of every part. Viewers follow the account to see the next part, so a series grows followers better than one-off videos.
- For us: Grandma (Huss Huss Huss) becomes an ongoing story, "Grandma on the run Part 1, 2, 3…". Each part is 60–120 s with a cliffhanger and "Part N" on frame 1. Test it alongside the short videos.
- Also 23 Dec: the container restarted and killed the voice and render jobs. Restarted with /home/claude/f5/chain.sh (voices, then the 3 builds, then a commit). It resumes where it left off.

### 23 Dec: "Everyone has to dance" (from Owen)
- @talesbyyoshi "In this town, everyone has to dance!": 14.3M views, 2.2M likes, 1.1M shares (7.7% of views!), 70 s. This is the strongest proof yet for our exact format plus dance.
- Built our own version FIRST, ahead of the language videos: tools/whatif/dn_shots.py and assets/scripts/dance.
  - The town is frozen, the narrator gets cut off by a beat DROP at 2.0 s (new cfg "drop_at" in itt_compose), then the whole town dances.
  - Stakes: stop dancing and Grandma finds you. Kevin's shoe ending. Loop.
  - YouTube gets our own Huss phonk. IG/TT get a licensed trending song once Owen connects it.

### 24 Dec check
- YouTube (data to 21 Dec): 15 Dec 923, 16 Dec 240, 17 Dec 1,193, 18 Dec 1,017, 19 Dec 20, 20 Dec 930, 21 Dec 1,173 views (3 subs). Steady at about 1k/day; not viral yet. Record is still 2,935 (13 Dec).
- TikTok @whatstories4u: 3 followers, 30 likes, 4 videos.
- The container restarted again and killed the builds. Restarted dance.sh and chain.sh (both resume).

### 24 Dec: "Everyone Has To Dance" built, checked and booked (19.3 s, asset 6b2d0a286d3bd61a11274c64)
- TikTok 25 Dec 19:00 (6b2d5ffa17c09749fe104505), YouTube 26 Dec 00:00 (6b2d535b7d6a8c0c2280e3be), Instagram 26 Dec 12:00. All SAST.
- The compilation moved to YouTube 30 Dec 02:00.
- Test of the day: frozen town, then a beat drop at 2.0 s. Judge on stayed %, shares and rewatches.
- Waiting on a harness-tracked background task kept the machine alive for the whole render; setsid jobs alone died.
- Next builds, one at a time: Zulu taxi, Xhosa load shedding, Afrikaans braai.
- 24 Dec: Owen asked for the background music other creators use. Added 4 Kevin MacLeod tracks (CC BY 4.0, credit required) in assets/music. The dance video was re-mixed with Monkeys Spinning Monkeys (videos/InThisTown_EveryoneDances_v2.mp4) and swapped into the 3 booked posts.

### 27 Dec check
- CORRECTION to 24 Dec: only Instagram got the dance v2 (new music). The TikTok and YouTube swaps never ran, so those two went out with our own beat.
- Voice: cbx_voice.py records 3 takes per line and keeps the liveliest of natural length; voice_fx.py widens the tone per emotion. New Year v3 (6b311523f18b2803f4dbaa3e) is in all 3 booked posts.
- Zulu taxi (6b2fac9a7a06cb8c398161cf): TikTok 27 Dec 19:00, Instagram 28 Dec 12:00, YouTube 31 Dec 02:30 SAST. Zulu wording not yet checked by a native speaker.
- LENGTH TEST DONE: 15–25 s default, longer only for series parts. Views were about 1,000 at every length. Details in docs/reports/2026-12-27.md.
- Main problem now: 0 shares on YouTube. Next test: a "send this to..." ending.

## 27 Dec (evening)
- Xhosa load shedding (20.4 s, Sneaky Snitch) booked: TikTok 28 Dec 19:00, Instagram 29 Dec 19:00, YouTube 1 Jan 03:00.
- Afrikaans braai (18 s, Monkeys Spinning Monkeys) booked: TikTok 29 Dec 19:00, Instagram 30 Dec 19:00, YouTube 2 Jan 03:30.
- Test: Zulu vs Xhosa vs Afrikaans, a different idea each. Compare views, likes and shares once all three have had 3 days on each app.
- Not checked by native speakers. Whisper matched the Afrikaans lines roughly; "kar ook" runs together.
- Next build: "Grandma on the run" Part 1, needed for TikTok on 30 Dec and Instagram on 31 Dec.

## 27 Dec (night): Owen's new standing orders
- Orders saved in docs/creative-playbook.md, Part 1. They replace anything older that conflicts.
- New files: data/videos.csv (37 posts backfilled), tools/db.py, docs/experiments.md, docs/learnings.md.
- Scoreboard restarted; 19-25 Dec filled in (it had stopped at 18 Dec).
- **The daily task had been failing.** Its fresh sessions had no Buffer, no Composio and no push access to this repo.
- **YouTube time reset** to the 18:00-22:00 window. Queue: Height 28 Dec 01:00, Gogo Taxi 29 Dec 18:00, Compilation 30 Dec 18:30, New Year 31 Dec 19:00, Load Shedding 1 Jan 19:30, Ouma Braai 2 Jan 20:00.
- **TikTok** is now at 19:00 instead of 01:30, so both sides of EXP-001 go out at the same hour. Queue: Load Shedding 28 Dec, Ouma Braai 29 Dec, Height 30 Dec, New Year 31 Dec, Laugh Tax 1 Jan.
- **Instagram** at 19:00. Queue: Gogo Taxi 28 Dec, Load Shedding 29 Dec, Ouma Braai 30 Dec, New Year 31 Dec, Height 1 Jan, Laugh Tax 2 Jan.
- Still unused on TikTok and Instagram: Lie Inch, Snow, GTA 6, Search Bar, 10,000 Words, More Friends, Naughty List (only near Christmas).
- YouTube Data API quota was used up tonight, so comments and direct uploads were not possible. Analytics still works.

## 28 Dec daily run (done from the main chat; the fresh session had no Buffer or Composio)
- Errors: none new. Height Bank Balance went out on YouTube at 01:03.
- YouTube Analytics still ends at 25 Dec, so the scoreboard has no new day.
- New checks: Instagram Santa v2 344 views, 3AM Reflections 200, Everyone Dances 386 (24 h), Grandma vs Santa 234 (24 h). TikTok Santa v2 136. All normal; no new hits or flops.
- TikTok Gogo Taxi showed 0 views, but Buffer had not refreshed it yet. Check tomorrow.
- Queue: YouTube and Instagram to 2 Jan, TikTok to 1 Jan. No build needed today.
- Next build: an English video for EXP-001, planned slot YouTube 3 Jan 20:30.
- YouTube Data API quota still used up (comments, uploads).
- Test running: EXP-001.
- Fixed: new sessions with this repo crashed in the setup script, because it copied a file from a path starting with "-". The voice sample is now assets/voices/voice_b_ref.wav, so that step is skipped and our tools read it straight from the repo.
- New: `tools/db.py buffer <file>` fills the TikTok and Instagram numbers in one go.
- **Daily run moved** to its own chat, "What?! daily run", which was tested and has Buffer, Composio and the repo. The old fresh-session task is turned off, because connectors can't be attached to it from here. First real run: 29 Dec 08:17.
- **From Owen, 28 Dec:** POV story TikTok (3.3M views). Studied in docs/learnings.md. Planned as EXP-005, "Grandma on the Run", script in assets/scripts/run1/. Build order: first the next English video for EXP-001 (YouTube 3 Jan), then Part 1.

## 28 Dec, afternoon (Owen's new orders)
- Owen: any content is allowed inside YouTube's guidelines, big videos are fine, ask when unsure. Saved in the playbook, Part 1.
- Language check done (translate back + speech model). Wording means what it should. Unclear lines re-recorded: Zulu "Akami neze." and "Ufuna ukwehla? Gxuma!", Xhosa "Abamelwane batshaja iifowuni zabo kuye." The v2 videos replaced the old ones in all 5 booked posts. The TikTok Zulu post (27 Dec) keeps the old audio.
- Uploads now go straight to Buffer, and the setup script no longer needs a public project. Only Owen can switch the project to private (GitHub blocks that setting here).
- Reel from speedy_devv ("Can Claude run your entire YouTube channel?"): the skill link is only sent to people who comment, so it is not identified or installed. Our 12 yt- skills cover the same jobs.
- **Grandma on the Run, Part 1** (23.2 s, EXP-005) booked for 29 Dec: YouTube 18:00, TikTok and Instagram 19:00. To make room: YouTube Gogo Taxi moved to 3 Jan 20:30, TikTok Ouma Braai to 2 Jan, Instagram Load Shedding to 3 Jan.
- **NEXT BUILD, top priority: Part 2**, out by about 1 Jan (swap it into a booked slot; a cliffhanger goes cold after a few days). Opens on the mayor's voice from the goat's phone: "Check inside the medal." Reuse tools/whatif/run1_shots.py (the taxi scene) and cfg "pov" in itt_compose.py. The render takes about 45 min in the background.

## 29 Dec daily run (first real run in its own chat)
- Errors: none new.
- YouTube Analytics now ends at 26 Dec: 1,170 views, 0 subs. Grandma vs Santa day 1: 939 views, 53% stay (s1ns2IMNLtE).
- New checks: TikTok Gogo Taxi 138 views at 24 h (the 0 of yesterday was only late), Grandma vs Santa 134 at 24 h, Everyone Dances 127 and Grandma Gym 141 at 72 h. Instagram Grandma Gym 139 at 24 h, Everyone Dances 386 and Grandma vs Santa 235 at 72 h. No new hits or flops.
- TikTok stays at 127-141 views whatever we post, so it looks like the same fixed test audience as on YouTube.
- TikTok Load Shedding (28 Dec 19:04) shows 0 views; Buffer had not refreshed it yet.
- YouTube Data API quota still used up: no comments read, no subscriber total.
- **Built and booked: Grandma on the Run, Part 2** (22.5 s, EXP-005), 30 Dec: YouTube 18:30, TikTok and Instagram 19:00. One day after Part 1, while the cliffhanger is fresh. Voice lines checked with a speech model; only "Kid. Check your phone." was heard slightly wrong, and its caption covers that.
- To make room: TikTok Height moved to 3 Jan, Instagram Ouma Braai to 4 Jan.
- **Compilation Vol 1 is off the YouTube queue.** Buffer refused twice to move it to 4 Jan ("maximum number of posts YouTube allows in a day (0)"), so its 30 Dec slot now holds Part 2. Caption saved in assets/scripts/compilation_vol1/caption.txt. Try to book it again on Sunday; if a new YouTube booking is refused too, put it in the Sunday report, because then the queue can't be refilled.
- Queue: YouTube to 3 Jan, TikTok to 3 Jan, Instagram to 4 Jan.
- Tests running: EXP-001 (local language) and EXP-005 (POV series).
- **Next build:** an English In This Town video (EXP-001's English side, also the comparison for EXP-005), then Part 3 (two Grandmas; the key fits the mayor's bingo safe, number 19).
- New machine needed `pip install opencv-python-headless` before composing.

## 30-31 Dec daily runs
- **YOUTUBE IS DOWN: nothing new since 28 Dec 01:03.** Part 1 failed on 29 Dec 18:00 and again on 30 Dec 18:30 ("daily posting limit"). On 31 Dec Buffer gave the real reason: "Automatic publishing to YouTube is not available on the Free plan right now. Use notification scheduling (Notify Me) instead, or upgrade your plan." The booked YouTube posts (31 Dec to 3 Jan) will most likely fail too. They stay booked in case Buffer turns it back on.
- The refusal on 29 Dec ("maximum ... in a day (0)") was already this problem; that day's run did not recognise it.
- Direct upload through Composio needs COMPOSIO_REMOTE_WORKBENCH to stage the file. That tool asked for permission on 30 Dec and nobody was there, which stopped the whole run. **Name it in the Sunday report.** The YouTube Data API quota is also used up at 08:20 SAST every day; it resets at 10:00 SAST. Not tested after the reset.
- Owen was told on 31 Dec, because only he can choose: allow that tool, or post by hand from Buffer's "Notify Me".
- When YouTube works again: post Part 1 first, then Part 2 (videos/GrandmaOnTheRun_Part1.mp4 and _Part2.mp4), then Pay With Secrets. The two failed posts in Buffer (6b32952b308dc3a0c62f2a56 and 6b27b016c7a6e541bd2a9397) both hold Part 1.
- TikTok and Instagram are fine. New: TikTok Load Shedding 173 (24 h, 1 share), Gogo Taxi 138 (72 h), Grandma on the Run 1 140 so far. Instagram Grandma on the Run 1 163 (24 h, 44% watched), Gogo Taxi 134 (72 h). No new hits or flops.
- **Built and booked: Pay With Secrets** (21.3 s, English side of EXP-001): TikTok 4 Jan, Instagram 5 Jan, 19:00. No YouTube booking.
- Queue: TikTok to 4 Jan, Instagram to 5 Jan.
- Comments not read (quota).
- Next build: Grandma on the Run, Part 3.

## 1 Jan daily run
- **YouTube still blocked.** New Year v3 failed on 31 Dec with the same Buffer message (Free plan, no automatic YouTube posting). Nothing new on YouTube since 28 Dec; views fell to 185 on 28 Dec and 26 on 29 Dec. No answer from Owen yet. Not asked again: it goes in the Sunday report.
- YouTube checks: Grandma Gym 7 days 1,278 views, 54% stay, 3 subs. Grandma vs Santa 72 h 996 views, 53% stay, 84% watched, 0 subs. Both normal.
- Grandma on the Run so far: Instagram Part 1 163 (60 h, guess was 350) and Part 2 167 (36 h, 43% watched). TikTok Part 1 142 (41 h, guess was 250) and Part 2 107 so far. Normal, not a hit; my guesses for Part 1 were too high.
- **Built and booked: Grandma on the Run, Part 3** (20.4 s, EXP-005), tonight 19:00 on TikTok and Instagram. No YouTube booking. Speech check: "Uh... Goat?" and "Kevin." were misheard by the model; captions show both.
- To make room: TikTok Laugh Tax moved to 5 Jan, Instagram Height to 6 Jan.
- Queue: TikTok to 5 Jan, Instagram to 6 Jan, 19:00 each day. YouTube bookings 1-3 Jan will most likely fail.
- When YouTube works again: Parts 1, 2, 3, then Pay With Secrets.
- Comments not read (403 again).
- EXP-005 now has its 3 parts, but its win rule needs YouTube stay and subs, so it can't be decided until YouTube posting works. Hold Part 4 until the Part 3 numbers are in.
- Next build: an English In This Town video (EXP-001).

## 2 Jan daily run (Saturday)
- **YouTube still blocked.** Load Shedding failed on 1 Jan 19:30 ("daily posting limit"), the 4th failure in a row. Views are down to 6 on 30 Dec. Nothing reposted, because it would fail the same way. Goes in the Sunday report.
- Part 3 went out on TikTok and Instagram on 1 Jan. Instagram 141 views and 52% watched after about 12 h; TikTok not refreshed yet.
- YouTube checks: Height 72 h 994 (49% stay, guess 1,000), More Friends 7 days 1,025 (47% stay). Both normal.
- **Watch: New Year v3 on TikTok had only 18 views in Buffer after a day** (normal is 107-174). Could be slow data; check at 72 h before calling it a flop.
- No new hits or flops, so no new teardowns. Pattern review (`db.py review`): series parts 54% stay (n=12) against 48% (n=28); every other group is too small or too close to say.
- Niche study done from TikTok captions and view counts only; limits are written in docs/learnings.md. Main finding: the biggest series lets viewers choose what happens next. EXP-004 rewritten around that.
- Comments: YouTube 403 again. TikTok Part 2 has 1 comment, but Buffer only gives the number, not the text.
- Queue: TikTok to 5 Jan, Instagram to 6 Jan. Nothing built today, because both queues have 3+ days.
- Next build: the third English In This Town video (EXP-001), then Part 4.
