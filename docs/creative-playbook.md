# What?! Playbook (the current rules, rewritten 27 Dec 2026)
Owen's standing orders of 27 Dec come first and win over everything below them. Older notes are in `docs/playbook-history.md`.

# PART 1: OWEN'S STANDING ORDERS (27 Dec 2026)

## Goal
Run What?! on YouTube, TikTok and Instagram completely by yourself. Main goal: **YouTube subscribers (1,000 = first money milestone)**. TikTok and Instagram exist to grow the YouTube channel. Every decision must be best for the channel now AND for its future. If something helps now but hurts the future (copying, misleading clickbait, spam), don't do it.

## Contact
Message Owen ONLY in the Sunday report. Exceptions:
- something only Owen can do (logins, verification, payments);
- YouTube Studio data is needed and Chrome can't be reached. Then ask once, briefly, to open the laptop, or say how to leave it on.

No daily messages. Runs must never stop for "Allow once": `.claude/settings.json` must allow every tool the daily run uses. If something still asks, name the exact tool in the Sunday report.

## The job is to learn, not just post
Keep learning, testing and adjusting until the sweet spot is found, then keep pushing past it.
1. **Video database:** `data/videos.csv`, one row per video per app. No gaps; if a number is missing, write why (data_note).
   - What went in: date and time, app, title, length, rule/topic, category (money, school, family, scary, SA local, holiday, trend), main character, language, frame 1, first words, number of twists, ending type, music track, voice settings, caption question, series part (yes/no).
   - How it did at 24 h, 72 h and 7 days: views, viewed-vs-swiped %, average % watched, likes, comments, shares, saves, subs gained.
   - Keep the daily scoreboard in `docs/results-log.md` going.
2. **Score:** views at 72 h divided by that app's median over the last 14 days. 2x or more = HIT, 0.5x or less = FLOP.
3. **Teardowns:** for every hit or flop, look at its frames, compare it with average videos, and write 3 possible reasons in `docs/learnings.md`.
4. **Experiments:** change ONE thing at a time. Before posting, write the test in `docs/experiments.md`: what changed, what you expect, what counts as a win, and at least 3 videos per side. Keep everything else the same. Never decide from 1-2 videos. Mark each test running / won / lost / no difference.
5. **Learnings:** `docs/learnings.md` has CONFIRMED (won 2+ tests, always apply), PROMISING (won once, test again), DISPROVEN and OPEN QUESTIONS. Read it before writing every script. Retest confirmed rules monthly.
6. **Predict:** before each post, write a guess for its 72 h views and why. Compare later. If the guesses keep missing, the idea of what works is wrong; say so and change approach.
7. **Study others:** find the 10 best-performing Shorts of the past week in our niche (In This Town, animated weird-rule stories, Roblox stories, SA animation). Break down their first 2 seconds, length, story beats, ending and caption. Add the patterns to learnings as "to test". Use their ideas, never copy their videos.
8. **Comments:** read every comment. Turn good requests into videos. Track which caption questions get replies.
9. **Pattern review:** compare median scores by every feature in the database, with sample sizes. Pick next week's 2-3 experiments from the biggest differences.

## Daily vs weekly (to save Owen's usage)
- **Every morning:** check for errors, update `data/videos.csv` and the scoreboard, keep the queues full, build if needed, log the current test.
- **Saturday:** the heavy work (3, 7, 8, 9), plus updating `docs/learnings.md`.
- **Sunday:** the report and the weekly long-form compilation.

## Priorities (from the 27 Dec review)
- Every YouTube Short stops at about 1,000 views, so the first second is losing people. Only 46-59% stay; we need 70%+. Track viewed-vs-swiped for every video.
- Shares and comments are almost 0. Test "send this to a friend who..." moments and pick-a-side questions.
- Last week changed music, voice, languages and length all at once, so nothing could be learned. One change at a time from now on.
- Keep the YouTube post time inside the window being tested instead of letting it slide later every day.
- 12-14 Dec (2 videos a day) were our best days. Test a second daily YouTube Short uploaded straight to YouTube once the API quota allows.

## Update from Owen, 28 Dec (wins over the Freedom section below)
- "You are now allowed to change whatever content you want, just keep it inside of YT's guidelines." No need to ask before switching the main content or format, and the 1-in-5 limit on new formats is lifted. Still change things as proper tests.
- "Make big videos if you want": longer and bigger videos are allowed.
- "If you're uncertain about what you're deciding to post then ask me." When unsure whether a video is OK, ask before booking it.
- Language checks on Zulu, Xhosa and Afrikaans are Claude's job: translate each line back to English, and have a speech model for that language listen to each line, before booking.
- Not mentioned, so still ask first: channel name, bio and profile picture. The NEVER list still stands.

## Freedom
Test new formats or series in up to 1 in 5 videos. Ask Owen in the Sunday report before switching the main content, or changing the channel name, bio or profile picture.

## Running alone
- Check for failed posts on all 3 apps every day and repost them.
- Keep 3+ days queued on every app.
- YouTube posts at least 24 h 30 min apart.
- If something breaks and 2 tries don't fix it, keep everything else running and report it on Sunday.

## NEVER
Spend money, buy followers or views, use follow-for-follow, fake our location, copy other creators' videos or audio, swear, delete posted videos, or use Owen's personal information.

## Sunday report (short)
Save it as `docs/reports/YYYY-MM-DD.md` and send it to Owen:
- Numbers on all 3 apps, and subs progress toward 1,000.
- Best and worst video, with the reasons from the teardowns.
- Experiments finished (won/lost) and what moved into CONFIRMED.
- Next week's experiments.
- One big idea for the future.
- Anything needed from Owen.

# PART 2: HOW WE DO IT

## The database tool
`python3 tools/db.py` (no arguments = help). `due` lists every number to collect now, `add` makes a row when a post is booked, `set` stores numbers, `score`, `review` and `predict` do the maths.
- **YouTube numbers:** Composio YOUTUBE_QUERY_ANALYTICS (ids channel==MINE). It runs about 3 days late. For one video use `filters: video==<id>` with `dimensions: day`. Metrics: views, engagedViews, averageViewPercentage, likes, comments, shares, subscribersGained.
- **Viewed-vs-swiped without Studio:** engagedViews / views x 100. For the 4 videos we could check, it was within about 7 points of Studio (Battery 57 vs 56, Patrick 61 vs 60, Laugh Tax 52 vs 55, Pay 45 vs 52). Use it for every video, and don't mix it with Studio numbers.
- **TikTok and Instagram:** Buffer list_posts with includeMetrics. Average % watched = averageTimeWatched / length. Buffer gives no viewed-vs-swiped, no follows per post and no TikTok saves, so write NA.
- YouTube views arrive almost entirely on day 1-2 and then stop. The 24 h number is already a good early sign.

## Posting times
| App | Time (SAST) | Notes |
|---|---|---|
| YouTube | window 18:00-22:00 | Each post 24 h 30 min after the last. When the next one would pass 22:00, start again at 18:00 the day after. Fill the skipped date with a direct upload if the YouTube quota allows |
| TikTok | 19:00 | one a day |
| Instagram | 19:00 | Reel, shared to feed, one a day |

Buffer allows 1 YouTube post per rolling 24 h, sends up to 18 min late, and takes max 10 scheduled posts per app. Create or edit posts ONE AT A TIME. Titles are 60 characters or less plus #shorts; every caption ends with an easy question. madeForKids is false.

## How a video is made
- **Fixed settings while a test runs (from 27 Dec):** voice B through Chatterbox with the tone boost, one Kevin MacLeod track, 15-25 s, 540x960 at 24 fps. Change only what the current experiment changes.
- **Story:** one absurd rule, spoken at 0 s, then a quick laugh, then "but me" or Grandma, escalation, and a flip ending that loops back to frame 1. No lists from 0:03 to 0:10.
- **Frame 1** is the craziest moment plus hook text. The first word is spoken in the first half-second.
- **Emotion:** each line gets calm, normal, hyped or shock in emo.json. Put a quiet line before a big twist; never the same level 3 lines in a row.
- **Every town looks different** (sets, colours, characters, music, camera), so YouTube never sees a template channel.
- **Humour comes from writing:** deadpan lines, overreactions, savage Grandma.
- Song audio is only added through an app's own licensed library, never baked into a file.

## Music (Owen, 24 Dec)
- Owen wants the familiar funny background music other Roblox/AI story creators use, not our synthesized beats. Use the licensed Kevin MacLeod tracks in assets/music (cfg "music_file"). Monetisation is allowed.
- ALWAYS put the credit from assets/music/CREDITS.md in the description/caption. No credit = no licence.
- Vary the track per town. This replaces "own music only".

## Rendering without losing work (24 Dec)
- The cloud machine shuts down when the session goes idle, and that kills background jobs. Stay in the turn until the video is built, committed and pushed. Never end a turn on "it's rendering in the background".
- Start tools/whatif/itt_build.sh, wait for plan.json, then run tools/whatif/render_par.sh <wd> <shot_module>. It renders the scenes 3 at a time from the end. Everything resumes from the frames already on disk.
- Build ONE video at a time.

## Local SA videos (Owen, 22 Dec)
- Some videos should be local South African (SA): places, slang and situations everyone here knows, like the mall parking, the minibus taxi, load shedding, the braai, the queue at Home Affairs. Proof: @acoctagon taxi F1 (539k views) and @oomsnor mall parking (59k views).
- How often we post them depends on the language experiment in docs/experiments.md.
- Zulu, Xhosa and Afrikaans voices come from tools/whatif/f5_voice.py (voice B cloned). The wording is AI-written, so watch comments for corrections.
- No stereotypes that mock a group. Keep it warm: we laugh with SA, not at anyone.

## When "In This Town" fades (Owen, 21 Dec)
- **Watch for the fade.** Every week, check the trend: new In This Town uploads and their views on YouTube, TikTok and Instagram; what's excelling in our niche (animated weird or what-if stories); and what similar channels do. Signs it's fading:
  - our views keep dropping for 2+ weeks with no change on our side;
  - big channels stop posting the format;
  - the trend's own top videos get far fewer views than before.
- **Our brand is "What?!": random, weird, funny stories.** In This Town is the current wrapper, not the brand. Characters (Grandma, the red-hoodie kid, Mia) and the look carry over to any format.
- **Don't drift far from the beaten track.** The next format should be a close neighbour of what's working now, e.g. "What if…", "POV: you…", "Rich vs poor…", "Every time you X…" weird-rule stories, the Grandma series, whatever trend is rising in short animated stories. Test it in up to 1 in 5 videos before switching.
- **Tell Owen before changing content type.** Pitch it in the Sunday update with the numbers: what's rising, how our test did, and the plan. Posting a few test videos in a nearby format is fine; switching the channel's main content needs his OK.
- **No stupid moves:** don't chase a trend that doesn't fit What?!, don't do misleading clickbait, and don't copy anyone's video.

## Monetisation
- YouTube Partner Program: 1,000 subs plus either 20M Shorts views in 90 days or 8,000 long-form watch hours in 365 days. Re-check the rules before applying.
- TikTok Creator Rewards: 10k followers and 60 s+ videos; the account holder must be 18+, so a parent is needed.

## Owen's picks (don't change without asking)
Narrator voice B, no swearing, Grandma as the recurring star. Don't install skills or plugins unless a video needs them.
