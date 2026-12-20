# What?! (@WhatStories4u) growth plan

_Last updated: 19 Dec 2026, overnight session._

## Where we are
| | |
|---|---|
| Subscribers | 20 |
| Total views | 16,075 |
| Videos | 13 |
| Views per video | 909 – 1,730 (every one) |
| Comments | 8 total |

**Diagnosis.** Every video stops at about 1K views. That's YouTube's first test audience: nothing has been pushed past it yet. The ideas aren't the problem (Grandma and Huss do as well as anything). The problems are:
1. **Slow openings.** Videos start on a character standing still and the words "In this town,".
2. **Too long.** 22–87 seconds. Stories run long and none of them loop.
3. **No real reason to comment.** "Who's the Grandma in YOUR family?" is easy to ignore.
4. **Name doesn't match the videos.** The channel is called "What?!" but the content is "In This Town", so very few viewers subscribe (20 from 16K views).

## Rules for every new video
1. **Show the craziest picture in the first second,** with a question on screen ("WHAT DID HE GET?"). The "In this town…" premise comes second.
2. **Keep it to 20–45 seconds.** Cut any line that doesn't move the story.
3. **Make the last line lead back into the first,** so the video loops.
4. **Give people a reason to comment:** hide a mistake on purpose ("spot it"), make them pick a side ("Grandma or Huss?"), or end on "Part 2?".
5. **Make series.** Grandma and Huss are the strongest characters. Number the parts.
6. **Titles:** first person, emotional, premise in capitals. Example: "Every LIE Makes You SHORTER In My Town 😳".

## What's trending (YouTube search, this week)
- First-person emotional twists: "Nobody Wanted to Be His Friend… Until THIS Happened 😭", "He Was Late EVERY Day… The Reason Made Everyone Cry".
- Numbered series: "…Part 3", "…Part 5".
- "In this town" premises are a real genre: "In this town everyone sleeps under their BEDS".
- A competitor posted **"Every LIE Makes You SHORTER In My House"**, the same premise as our Lie Inch. The idea works, so re-post Lie Inch with a new opening and a new title.

## Next three videos
1. **Grandma vs Huss, Part 1.** In this town, the loudest Huss becomes mayor. Grandma (104) enters. Open on Grandma's Huss shattering windows. End on "Part 2?"
2. **Lie Inch re-cut.** Open on him being 2 cm tall at the haircut. Title: "Every LIE Makes You SHORTER In My Town 😳".
3. **"Nobody sat with Grandma at lunch…"** The emotional twist: she's the town's secret Santa, which ties into the Santa video. Open on the empty lunch table.

## TikTok series, the "meta" angle
A creator's TikTok about *starting a Claude Shorts channel* got 14.5K likes and 4.6K saves. The Short itself got 2 views. People want to watch the journey. We have a better story than he does.

**Format:** your face at your desk, 25–35 seconds, with the cartoons cut in. Caption: "Day X of making a YouTube Shorts channel with AI".

- **Day 1:** "I let AI run my YouTube channel for 10 days. 13 videos. Every single one got stuck at 1,000 views. Here's why." Then the montage, then the stats card. Cliffhanger: "Tomorrow I'm fixing the first second of every video."
- **Day 2:** The opening fix. Show the Santa video before and after. "If this gets more views than the old one, the algorithm is real."
- **Day 3:** Santa results: show the views next to the old average. Then the new rules.
- **Day 4:** "My competitor stole my idea" (the Lie Inch / Lie Shorter video). Ask viewers who did it better.
- **Day 5:** Grandma vs Huss Part 1 goes live: "Comment who wins."

**Clip pack (Day 1):** `assets/tiktok/broll_montage.mp4` (17 s, 11 of your best moments) and `assets/tiktok/stats_card.mp4` (4 s).

## Posting calendar (YouTube via Buffer, 1 post per day max)
Two Claude sessions share this Buffer (this one and the Hustle project). **Check the queue before booking a day.**

| Date (18:00 SAST) | Video | Booked by |
|---|---|---|
| 20 Dec | 41 Words | Hustle project |
| 21 Dec | Santa Screen Time v2 (46 s, cold open) | this session |
| 22 Dec | Huss Huss Huss 3: Grandma Got Banned From The Gym (26 s) | this session |
| 23 Dec | More Friends = Taller (25 s, emotional) | this session |
| 24 Dec | Santa's Naughty List Is Public (18 s) | this session |
| 25 Dec → | open | |

## Making videos in this cloud session
Blender (`pip install bpy`) and the Kokoro voice (model files from the kokoro-onnx GitHub releases, into /home/claude/tts) both install here.
One command builds a whole episode, resuming if interrupted: `tools/whatif/itt_build.sh <workdir> <shot_module> <out.mp4>`.
About 25 minutes per 25-second video on 4 CPUs.

## Waiting on Owen
- [ ] Connect **TikTok** to Buffer (the plan allows 3 channels; only YouTube is connected).
- [ ] Consider renaming the channel to match "In This Town".
- [ ] In YouTube Studio, check "Viewed vs swiped away" for a few videos (target 70% or more).
- [ ] Record the Day 1 talking-head clip (one take, about 30 s).
