# What?! Playbook (the current rules, rewritten 21 Dec 2026)
Older notes and how we got here are in `docs/playbook-history.md`. The rules here are the ones in force.

## The main rule (Owen, 21 Dec)
Every decision must be best for the channel **now** and for its **future**. Ask two questions:
- **Now:** will it get more views, subs and followers this week?
- **Future:** does it build a lasting, monetisable channel? That means a loyal audience, characters people come back for, a recognisable brand, clean accounts (no strikes and no "inauthentic/reused content" risk) and a working pipeline.

If it helps now but hurts the future (shortcuts, copied content, misleading clickbait, spammy posting), don't do it. If a rule here stops being best for the channel, change it, write down why in `docs/results-log.md`, and mention it in the Sunday update.
The objective is money: YPP and Creator Rewards.

## Every day
1. **Check for failed posts first.** Look for Buffer posts with status `error` on YouTube, TikTok and Instagram. Repost straight away and log it. Never let a day go empty.
2. **YouTube spacing:** posts must be at least **24 h 30 min** apart. Buffer allows 1 YouTube post per rolling 24 h and sends up to ~7 min late.
3. **Keep 3+ days queued** on all 3 channels (max 10 scheduled per channel). If a queue runs short, building comes before everything else.
4. **Test ONE change a day** and log the result in the scoreboard.
5. **Reply to comments.** Turn the best viewer-suggested rules into videos.

## What the data says (21 Dec)
- **The first second is the biggest problem.** Only 46–59% of viewers stay instead of swiping; we need 70%+. Those who stay mostly finish.
  - Test a new kind of opening frame every day and log the stayed % for each.
  - What's known: frame 1 = the craziest moment plus hook text; the first word is spoken in the first half-second; flash-forward + rewind opens did worse.
- **Grandma is our star** (best like rate). Make her a regular. When she's in a video, show her in the first second.
- **Comments are near zero.** Laugh Tax got the most with a one-word or number question. End every video AND caption with an easy question ("Comment your number", "Grandma or me?").
- **Length:** the default is 20–30 s. On 27 Dec, decide for good from the length test: 10,000 Words (55 s), Santa v2 (46 s), Grandma Gym (26 s).
- **Numbered parts and series are allowed** (Huss Huss Huss, "Best comment = next part").
- **Two videos on one day helped:** 12–14 Dec were our best days and each had 2 posts. Buffer can't do 2 YouTube posts a day; test a direct second upload when the YouTube API quota allows.

## How a video is made
- **Story:** one absurd rule, spoken at 0 s → a quick laugh or gasp → "but me" / Grandma → escalation → a twist every 8–10 s → a flip ending that loops back to frame 1. No cut-aways or lists from 0:03 to 0:10.
- **Voice:** narrator = voice B (Chatterbox clone, venv /home/claude/cbx, ref.wav).
  - Each line gets an `emo` level: calm 0.35, normal 0.6, hyped 0.9, shock 1.1 → `exaggeration`. Use cfg_weight ~0.3 on hyped and shock lines.
  - Build a deliberate rise and fall: a quiet line before each big twist, whisper-low for creepy beats, never the same level 3 lines in a row.
  - Other characters get their own voices.
- **Music:** our own beats only (`tools/whatif/music.py`), audible on every video.
- **Meme lines:** our characters say them in our own voices. Never ripped meme audio; royalty-free or "free to use" clips are OK.
- **Every town looks and sounds different** (sets, colours, characters, music, camera), so YouTube never sees a template channel.
- **Humour comes from writing:** deadpan lines, overreactions, savage Grandma, absurd escalation. **No swearing anywhere.**
- **Pipeline:** `tools/whatif/itt_build.sh <workdir> <shot_module> <out.mp4>` (voice → render → compose; it resumes). Check stills before posting. 540×960, 24 fps.

## Posting
| Channel | Time (SAST) | Notes |
|---|---|---|
| YouTube | 22:00–01:00, drifting 30 min later each day (24 h 30 gap) | Title ≤ 60 chars + #shorts; caption ends with a question; madeForKids false |
| TikTok | 01:30 | Same video; caption with an easy question |
| Instagram | 19:00 | Reel, shared to feed; caption with an easy question |

- **Posting times are NOT locked.** 12–14 Dec were best because they had 2 videos each, not because of the time.
  - Test times properly: compare 24 h views by post hour across at least 2 weeks before locking.
  - The YouTube drift (22:00 → 01:00) is the time test for now.
- **Sunday:** the weekly long-form compilation (`tools/whatif/compilation.py`, regularVideo, < 95 MB). It builds watch hours.

## Think ahead
- **Monetisation goal (YPP, new rules from 1 Feb 2027):** 1,000 subs plus either 20M Shorts views in 90 days or 8,000 long-form watch hours in 365 days. Re-check before applying.
  - Track progress weekly and say which route is closer.
- **TikTok Creator Rewards:** 10k followers and 60 s+ videos; the account holder must be 18+, so a parent is needed.
- **Every month,** look for the next big opportunity (a new series, trend, format or platform feature) and pitch it to Owen in the Sunday update.

## When "In This Town" fades (Owen, 21 Dec)
- **Watch for the fade.** Every week, check the trend: new In This Town uploads and their views on YouTube, TikTok and Instagram; what's excelling in our niche (animated weird or what-if stories); and what similar channels do. Signs it's fading:
  - our views keep dropping for 2+ weeks with no change on our side;
  - big channels stop posting the format;
  - the trend's own top videos get far fewer views than before.
- **Our brand is "What?!": random, weird, funny stories.** In This Town is the current wrapper, not the brand. Characters (Grandma, the red-hoodie kid, Mia) and the look carry over to any format.
- **Don't drift far from the beaten track.** The next format should be a close neighbour of what's working now, e.g. "What if…", "POV: you…", "Rich vs poor…", "Every time you X…" weird-rule stories, the Grandma series, whatever trend is rising in short animated stories. Test it inside the normal posting (1 in 5 videos) before switching.
- **Tell Owen before changing content type.** Pitch it in the Sunday update with the numbers: what's rising, how our test did, and the plan. Posting a few test videos in a nearby format is fine; switching the channel's main content needs his OK.
- **No stupid moves:** don't chase a trend that doesn't fit What?!, don't do misleading clickbait, and don't copy anyone's video.

## Local SA videos (Owen, 22 Dec)
- Some videos should be local South African (SA): places, slang and situations everyone here knows, like the mall parking, the minibus taxi, load shedding, the braai, the queue at Home Affairs. Proof: @acoctagon taxi F1 (539k views) and @oomsnor mall parking (59k views).
- Mix them in with the global videos, roughly 1 in 3, not on a fixed schedule. Vary the style (setting, slang level, Grandma or not), then compare stayed %, views and shares in the results log until a formula shows up. Then lock it.
- Voice B speaks English with light SA slang. Zulu, Afrikaans and Xhosa versions wait for real recorded voices (no good free voice for those languages).
- No stereotypes that mock a group. Keep it warm: we laugh with SA, not at anyone.

## Music (Owen, 24 Dec)
- Owen wants the familiar funny background music other Roblox/AI story creators use, not our synthesized beats. Use the licensed Kevin MacLeod tracks in assets/music (cfg "music_file"). Monetisation is allowed.
- ALWAYS put the credit from assets/music/CREDITS.md in the description/caption. No credit = no licence.
- Vary the track per town. This replaces "own music only".

## Rendering without losing work (24 Dec)
- The cloud machine shuts down when the session goes idle, and that kills background jobs. Stay in the turn until the video is built, committed and pushed. Never end a turn on "it's rendering in the background".
- Start tools/whatif/itt_build.sh, wait for plan.json, then run tools/whatif/render_par.sh <wd> <shot_module>. It renders the scenes 3 at a time from the end. Everything resumes from the frames already on disk.
- Build ONE video at a time.

## Who decides
- Claude runs all 3 channels day to day (scripts, videos, titles, captions, times, tests, replies) without asking.
- **Ask Owen first** before changing a channel as a whole: name, bio, profile picture, banner, or a switch to a different type of content.
- **Contact Owen only for:** things only he can do (logins, verification, payments, AdSense) or big news (a video passing 10k views, a milestone).
- If something breaks and 2 tries don't fix it: keep everything else running, skip it, and tell Owen on Sunday.
- **Don't install skills or plugins** unless a video needs them.

## Reports
- **Daily:** no message to Owen. Log everything in `docs/results-log.md`.
- **Every Sunday:** a short update in `docs/reports/YYYY-MM-DD.md`, also sent to Owen:
  - views and followers on all 3 apps;
  - best and worst video;
  - progress to monetisation (and which route is closer);
  - what changed;
  - next week's plan;
  - one idea for the future.

## LOCKED (proven, don't change)
Something gets locked once it has clearly won (beat the alternatives in 2+ tests). Unlock it only if it stops working for a week.
- Narrator voice B (Owen's pick).
- No swearing.
- Grandma as the recurring star.

## NEVER
Spend money, buy followers or views, use follow-for-follow, fake our location, use other creators' clips, bake other people's songs into our files (22 Dec, Owen: trending dance songs ARE allowed, but only added through each app's own licensed sound library: Instagram via Buffer audio, TikTok in-app; YouTube gets our own drop because a baked-in song gets Content ID claimed and pays the song owner, not us), swear (in videos or text), use Owen's personal information, or make Made-for-Kids posts.
