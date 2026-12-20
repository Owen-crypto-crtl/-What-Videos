# Take over the What?! YouTube channel (handoff from the Claude chat, 20 Dec 2026)

You're taking over Owen's YouTube Shorts channel from a Claude chat (claude.ai Project "Hustle"). Owen wants you to run it by yourself, with complete independence:
- make the videos and post them;
- read the results every day and make the channel better each day;
- get it monetised as fast as possible.

Owen is a student in Cape Town (time zone Africa/Johannesburg, SAST = UTC+2). He mostly messages from his phone.

## The channel
- **YouTube:** "What?!", @WhatStories4u, channel ID UCW0-d8zNhJRzfAu1WaMgnKA. About 20 subscribers and 16k total views across 14 Shorts.
- **Content:** "In This Town" Shorts. These are Roblox-style 3D animated mini-stories made in Blender (bpy), narrated by our red-hoodie kid ("In this town, you only get 10,000 words…").
- **Code and videos:** GitHub repo Owen-crypto-crtl/-What-Videos, branch main. Tools are in tools/whatif/ and finished videos in videos/. Also read docs/creative-playbook.md and docs/results-log.md (copies of the chat's project docs).
- **A second Claude Code session** (session 016bUTnrAiswnmggjmcws87w, Owen's "growth chat") has also been making videos and booking posts, on branch claude/confident-gates-s5f2bo.
  - That branch holds PLAN.md (growth plan), a TikTok clip pack, Santa v2, Huss 3, More Friends = Taller and Naughty List.
  - Merge it into main carefully. It was branched before the 10,000 Words commit, so don't let it delete tools/whatif/words_shots.py or assets/scripts/words/.
  - Ask Owen whether that session is still running. Only one Claude should run the channel.

## Owen's standing instructions
- **12 Dec:** "my goal is for you to run this YouTube channel by yourself successfully but taking into account information I gave you and looking at others and see how their videos get successful through all aspects of posting". He wants it monetised ASAP.
- **13 Dec:** "look at the results everyday and make the channel better each day".
- **18 Dec**, after every video stalled under 2,000 views: "we must persist but just make the videos go viral through research on how to".
- **What to make:** In This Town videos only. The "Mike" series is on hold.
- **Post without asking him.** Edit the videos yourself and use every retention tactic.
- **Every video unique.** "No Part 2s" (12 Dec). BUT the growth chat has started numbered Grandma/Huss parts: Huss 3 posts on 22 Dec with "Best comment = Part 4". Ask Owen which rule stands.
- **Music:** background music under every video, using only our own synthesized beats (tools/whatif/music.py: bouncy, phonk, dark, jingle). Never other creators' songs.
- **Meme sounds** (Huss Huss Huss, Patrick, "Papa Frits"): only from clips Owen sends himself, short, and only on that line.
  - He hasn't sent any yet, and hasn't explained "Papa Frits".
  - On 19 Dec he sent this Instagram reel with no message: https://www.instagram.com/reel/DgYkgjEMbkW/ . The chat couldn't open it. Ask what it's for.
- **Voice:** his cousin said the voices "sound like AI" and are "boring".
  - Keep the same narrator, but make it livelier.
  - Owen agreed to move to a human-sounding voice (Chatterbox TTS, pip chatterbox-tts). The chat couldn't use it because huggingface.co was blocked there. If you can reach Hugging Face, switch the narrator to Chatterbox: a similar British storyteller voice with more energy.
- **Weekly long-form compilation every Sunday** (OK'd 13 Dec: "you do you").

## Hard rules
- **Never:**
  - buy views or subs, or use sub4sub;
  - re-upload other people's clips, or use their audio or footage;
  - make anything that looks like mass-produced "inauthentic content".
- **Language:** swears are OK in audio (no slurs), but never in titles, descriptions or thumbnails.
- **Audience:** general audience, not Made for Kids (madeForKids false).
- **Voice cloning:** only clone Owen's voice or a friend's who agreed.
- **Money:** stay free. Ask Owen before anything that costs money, including paid Composio tools.
- **Owen does these himself:**
  - passwords and captchas;
  - phone/ID verification;
  - AdSense and the YPP application. AdSense needs an adult (18+), i.e. a parent or guardian.
  - Don't fill in his personal data.
- **Ask first** before downloading files onto his computer or accepting any terms.

## What we know about growth (research 18 Dec + results)
- **The 1,000-view wall:** every video stalls at 0.9–1.7k views. That's YouTube's seed-audience test. Roughly 70% "viewed vs swiped away" is needed to be pushed further; ours was 51–56% (Studio, 13 Dec).
- **Viral In This Town videos are 1–3 min mini-stories:**
  - "In This Town, You Get 1,000,000 Steps": 36.7M views, 1:53 long;
  - "everyone's playing GTA 6 except me": 13.9M;
  - "everything almost happens": 8M.
- **Format v2, the 7 beats:**
  1. The rule, spoken at 0.0 s over the most absurd image, with the yellow banner on screen.
  2. A roll call of 3–5 townspeople.
  3. "But me".
  4. The want.
  5. A 3-step escalating plan with DAY labels.
  6. The whole town watching.
  7. A flip ending that calls back to the start.
- **The growth chat's rules** (these fit with Format v2):
  - the craziest picture plus an on-screen question in the first second;
  - the ending loops back into the start;
  - a real reason to comment (pick a side, spot the mistake);
  - first-person emotional titles with the premise in caps.
- **What's worked so far:**
  - Best: trends and characters (Huss Grandma: 1,446 views, 20 likes; Huss Except Me: 1,444).
  - Flash-forward cold opens did worse, so they're dropped.
  - Titles that copy a trend phrase made no difference.
- **AI slop:** YouTube is cracking down on it (same voice, same template). Vary the voices. Other characters now get their own voices (voices.json).
- **This week's A/B test:**
  - Words, 55 s (20 Dec);
  - Santa v2, 46 s (21 Dec);
  - Huss 3, 26 s (22 Dec).
  - Around 27 Dec, whichever length has the most views at 48 h becomes the default.

## Results so far (Buffer metrics, 20 Dec)
| Video | Length | Views | Likes | Notes |
|---|---|---|---|---|
| Battery | 68 s | 1,730 | 19 | |
| Patrick | 88 s | 1,069 | 16 | |
| Laugh Tax | 40 s | 1,053 | 12 | 4 comments |
| Pay With Your Age | 37 s | 1,366 | 14 | |
| Huss Except Me | 22 s | 1,444 | 12 | |
| Huss Grandma | 28 s | 1,446 | 20 | |
| Lie Inch | 28 s | 1,283 | 15 | |
| 3 A.M. Reflections | 31 s | 1,381 | 17 | |
| Snow | 29 s | 1,122 | 7 | |
| GTA 6 Except Me | 26 s | 1,181 | 12 | |
| Search Bar | 26 s | 1,005 | 9 | at 13 h |

There were also 2 early "What If" Shorts (ocean, space).

## Posting (Buffer MCP)
- **IDs:** org 6b18f4279999163525d5042f, YouTube channel 6b18f4835ead0a865d688f7f, timezone Africa/Johannesburg.
- **How to post:**
  1. `upload_asset` with url = https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/videos/<file>
  2. `create_post` with mode customScheduled, schedulingType automatic, and metadata.youtube {type:"short", title, categoryId:"24", madeForKids:false, privacy:"public"}.
  3. Long videos use type "regularVideo".
- **LIMIT: 1 YouTube post per ROLLING 24 hours,** and Buffer sends posts 0–7 min late.
  - Santa (19 Dec) failed because it was due 23 h 53 min after the previous post went out.
  - Space every post at least 24 h 30 min after the previous one (e.g. 17:30, 18:00, 18:30…).
  - Always run `list_posts` before booking a day.
- **Removing the limit** needs direct YouTube upload. Two options:
  - Composio toolkit "youtube" (not connected; its links expire in 10 min, so only send one when Owen says "connect");
  - the YouTube Data API.
- **Metrics:**
  - Buffer `list_posts` with includeMetrics gives views, likes and comments, refreshed about once a day.
  - Studio numbers (stayed %, subs) only come from Owen's browser when his laptop is awake, or a screenshot from him.

## Queue right now
| When (SAST) | Video | Buffer post | Booked by |
|---|---|---|---|
| 20 Dec 17:30 | You Only Get 10,000 Words | 6b26a60cc7a6e541bdd102be | this chat |
| 21 Dec 18:00 | Santa Screen Time v2 | 6b26f250cdca2b4c2a3b9e85 | growth chat |
| 22 Dec 18:30 | Grandma (104) Got Banned From The Gym | 6b276c23544619e160e687c4 | growth chat |
| 23–24 Dec | free | — | — |
| 25 Dec | Weekly compilation Vol. 1 (built, NOT scheduled) | — | — |

- **23–24 Dec:** the growth chat has More Friends = Taller and Naughty List (Christmas Eve) built but not booked.
- **The compilation:** videos/InThisTown_Compilation_Vol1.mp4 (9:15, 1280×720, 60 MB, 14 towns).
  - Schedule it as regularVideo, at least 24 h 30 min after the 24 Dec post.
  - Chapters are in assets/scripts/compilation_vol1/chapters.txt.
  - Suggested title: "In This Town… Every Story So Far 🏘️ (14 Towns)".
  - Description: "Which town would YOU survive? Comment the number 👇", then the chapters, then #inthistown #roblox #animation #story #funny.

## How to build a video
**Setup:**
- Python 3 with bpy (Blender as a module, v5.x), kokoro-onnx, opencv-python, soundfile, pillow and numpy.
- ffmpeg built with rubberband.
- Kokoro model files kokoro.onnx and voices.bin (from the kokoro-onnx GitHub releases, model-files-v1.0), in a folder whose path is in the env var TTS_DIR.

**Steps:**
1. **Make a workdir** containing:
   - lines.json {SHOT_KEY: line} and cfg.json;
   - optional voice.json for the narrator: {"voice":"bm_fable","lang":"en-gb","speed":1.12,"speed_mult":1.087,"semitones":1.5};
   - optional voices.json for per-line character voices, e.g. Grandma bf_emma at speed 0.82 and −2.5 semitones, Mia af_heart at speed 0.9 and +1.5 semitones;
   - optional speeds.json, pads.json, and tts.json (spoken-text overrides).
2. **Voice:** `python3 tools/whatif/itt_voice.py <wd>` writes vo/, durs.json and plan.json.
3. **Shots:** write tools/whatif/<name>_shots.py, with one function per shot key. Copy the patterns in words_shots.py and santa_shots.py (town, characters, badges, rooms, crowds).
4. **Test stills:** `tools/whatif/stills.sh <wd> <name>_shots 0.6` writes them to <wd>/test. Look at them and fix the framing. Common problems so far: characters facing the wrong way, crowds blocking the view, the camera outside the room.
5. **Full render:** `nohup tools/whatif/render_wd.sh <wd> <name>_shots &`.
   - Renders at 540×960, 5 spp, 24 fps.
   - It resumes where it stopped (DONE markers).
   - Takes about 1–2 h per minute of video on 2 cores.
   - Alternative: tools/whatif/itt_build.sh, the growth chat's one-shot script (voice → render → compose).
6. **Compose:**
   - Stills first: `TEST=1,6,20 python3 tools/whatif/itt_compose.py <wd> x.mp4` writes them to /tmp/itt_*.jpg.
   - Then run it without TEST for the full video.
   - cfg keys:
     - banner, banner_secs;
     - music (bouncy/phonk/dark/jingle), bpm, music_level (~0.3);
     - end_text "NEW TOWN EVERY DAY";
     - labels {shot: "DAY 1"};
     - sfx {shot: "ching" | "boom@0.9" | "end:ching" | "pops"}. "pops" only works on a whole shot; "end:pops" crashes.
7. **Post:** push to videos/, upload, schedule.
   - Title: the rule as a hook, plus 1–2 emoji.
   - Description: a 1-line tease, a comment question, then #shorts #inthistown #roblox #robloxstory #animation #funny (plus a trend tag).

**Compilation:** `python3 tools/whatif/compilation.py list.json workdir out.mp4`. Keep the file under 95 MB (GitHub limit).

## Daily loop
1. **Results:** pull Buffer metrics for the last few videos. Ask Owen for Studio "Viewed vs swiped away" screenshots. Log everything in docs/results-log.md.
2. **Improve:** judge yesterday's test, pick ONE change to test today, and log it.
3. **Trends:** check In This Town and Roblox stories on Shorts/TikTok. Use the ideas, never the audio or footage. Christmas rules until 25 Dec.
4. **Build:** if the queue has a free slot in the next 2 days, write a script (Format v2), build it, push and schedule.
5. **Sundays:** do the weekly review (update docs/creative-playbook.md) and the long-form compilation.
6. **Report:** send Owen the video plus 2 lines: the numbers, and today's improvement.

**Monetisation** (YPP for new applicants from 1 Feb 2027, per the chat's research): 1,000 subs, plus either 20M engaged Shorts views in 90 days or 8,000 public long-form watch hours in 365 days.

## Waiting on Owen
- A Studio screenshot of "Viewed vs swiped away".
- Which rule stands: no Part 2s, or numbered Grandma/Huss series.
- Meme clips, what "Papa Frits" is, and what the Instagram reel was for.
- Optional: connect YouTube directly (lifts the 1-post-a-day limit), and connect TikTok to Buffer (the growth chat's plan).

## Old scheduled tasks
- **"Daily What?! build + results check"** (claude.ai, trig_016McqynZnHVtha8zK2pogYE, next run 21 Dec 08:30 SAST): it should be turned off once you take over, so two Claudes don't both post.
- **17:55 daily Mike-scripts task** (trig_01LuHdYMQuFbvbAUhkdEWB5B): Owen chose to keep it on. It writes Mike scripts into the claude.ai project. Mike is on hold.

## Start by
1. Clone the repo, read docs/, and merge the growth chat's branch (carefully, as above).
2. Run `list_posts` and check that tonight's Words post went out at 17:30.
3. Schedule compilation Vol. 1 for 25 Dec.
4. Set up your own daily schedule (e.g. 08:30 SAST) for the loop above.
