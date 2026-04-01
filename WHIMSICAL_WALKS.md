# Whimsical Walks — Business Context & TikTok Content System

> **Living document.** Update after every posting session. The script reads this file's structure and gets smarter the more you update it.

---

## The App

**Name:** Whimsical Walks
**Platform:** iOS (currently on TestFlight)
**Target Audience:** Women 18-30 who want to hit 10,000 steps, live more whimsically, and make walking feel like an adventure
**Aesthetic:** Pink, coquette, soft, dreamy — inspired by Pinterest whimsical/cottagecore aesthetics
**Tagline ideas:** "Your whimsical step companion" / "Make every walk an adventure"

### Core Features
- **Step Tracker** — Beautiful pink coquette-styled step counter as the home screen
- **Quests** — Daily challenges like "take a photo of a blue flower" that give walking purpose and adventure
- **Polaroid Library** — Photos from quests get a custom whimsical filter (sourced from Pinterest aesthetic). Girls will WANT to take photos here because they look good
- **Pets** — Unlock cute pets with your steps. They appear on your home screen as you walk more
  - Kiki (koala), Leo (lion), Freddie (frog), Honey (bear), Poppy (pig), Clover (fox), Rosie (bunny), Bamboo (panda), Pippin (penguin)
- **Streaks** — Keep your walking streak alive
- **Journey** — Track your total walking progress
- **Profile** — Shows total steps, achievements, streak calendar, companion count
- **Opening Animation** — Polished app open experience

### Why Girls Will Love This
- Every other step tracker is boring and masculine (health/fitness focused)
- This makes walking feel like a Pinterest board came to life
- The quest system gives you a REASON to go outside beyond "get steps"
- The Polaroid filter means your walk photos actually look aesthetic
- Pets unlocking gives dopamine hits tied to real movement
- Streaks create habit loops

---

## TikTok Marketing Strategy

### Account Purpose
This account posts ONLY slideshows (carousel-style TikToks). Separate account will handle skits and video content.

### Slideshow Format (Based on what works — Oliver Henry / viral TikTok slideshow style)
The format is STORYTELLING through slides. Not ads. Stories.

**Structure (6-7 slides):**
1. **Slide 1 — The Hook.** Relatable text over an aesthetic background photo. Must stop the scroll. Written like a girl talking to her friends, not an ad.
2. **Slides 2-4 — The Story/Build.** Continue the narrative. Build curiosity or relatability. Each slide should make them want to swipe to the next one.
3. **Slides 5-6 — The Reveal.** Show the actual app screenshots. This is where they see the solution.
4. **Slide 7 — CTA.** "Link in bio" or "App is called Whimsical Walks" or "Comment WALK and I'll send you the link"

**Text style:** TikTok native bold white text (default font, centered). NOT image text overlays.

### Hook Categories

**Relatable Problem Hooks:**
- "I literally cannot motivate myself to go on walks anymore"
- "I told myself I'd hit 10k steps every day this month... it lasted 2 days"
- "My screen time is embarrassing and I know walks would fix it but they're so boring"
- "I want to be the girl who goes on pretty walks but I have zero motivation"

**Curiosity/Discovery Hooks:**
- "Wait this app actually made me WANT to go outside"
- "OK who made a step tracker for girls who want to be whimsical"
- "I found the most aesthetic step counter app and I'm obsessed"
- "This app turned my boring neighborhood walk into an actual adventure"

**Transformation Hooks:**
- "POV: you finally became the girl who goes on whimsical walks every day"
- "Me before this app: 2,000 steps. Me after: can't stop going outside"
- "How I went from doom scrolling to actually touching grass every single day"

**Challenge/Social Hooks:**
- "My friend bet me I couldn't hit 10k steps for 30 days straight"
- "Doing a 30-day whimsical walk challenge and this app is literally carrying me"

**Emotional/Aspiration Hooks:**
- "The version of me that goes on golden hour walks every evening exists and she's so close"
- "Romanticizing my walks was the best decision I ever made"

### Image Style Guide
- **Lifestyle slides:** Soft, warm-toned photos. Golden hour lighting, flowers, meadows, cozy morning coffee before a walk, sunset paths. Pinterest "whimsical cottagecore walk" aesthetic.
- **App screenshots:** Real screenshots of the actual app on a soft cream/white background. Clean, centered, with a subtle shadow.
- **NO text on images** — all text added natively in TikTok's bold white text editor
- **NO:** Stock photo vibes, gym/fitness aesthetic, masculine energy, corporate feel

### Content Rules (Update this as you learn what works)
- Every slideshow MUST tell a mini story — not just list features
- Hook must be relatable FIRST, product-related SECOND
- Never lead with "Download my app" — that's an ad, not content
- App screenshots appear on slides 5+ ONLY, never before
- Text must sound like a 22-year-old girl talking, not a marketer
- Keep text short per slide — one thought per swipe
- Music: trending soft/aesthetic sounds, not hype music

### Performance Tracking (Update weekly)

> Add notes here after each posting session. The more specific the better.

**What's working:**
- (update after first batch)

**What flopped:**
- (update after first batch)

**Hook performance rankings:**
- (update after first batch)

---

## Script: generate_slideshows.py

### What This Script Does
Takes hooks from the hook bank above, generates 6-7 clean background images per slideshow using Gemini Imagen, composites real app screenshots onto soft backgrounds for reveal slides, and outputs everything ready to post with a `text_guide.txt` telling you exactly what to type on each slide.

### How to Run
```bash
python generate_slideshows.py
```
Generates one complete slideshow in `output/slideshow_YYYY-MM-DD_001/`

```bash
python generate_slideshows.py --batch 10
```
Generates 10 slideshows at once.

### Setup
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your Gemini API key
3. Save app screenshots to `assets/screenshots/`:
   - `home.png` — step counter home screen
   - `quests.png` — quests screen
   - `pets.png` — pet collection screen
   - `profile.png` — profile/stats screen

### Output per Slideshow
```
output/slideshow_2026-04-01_001/
├── 01_hook.png        ← aesthetic background, add hook text in TikTok
├── 02_story.png       ← lifestyle background
├── 03_story.png       ← lifestyle background
├── 04_story.png       ← lifestyle background
├── 05_reveal.png      ← app screenshot (home screen)
├── 06_reveal.png      ← app screenshot (pets screen)
├── 07_cta.png         ← soft floral background
└── text_guide.txt     ← exact text for each slide + caption suggestion
```

---

## Workflow (Daily)

### Morning (10 min)
1. Run `python generate_slideshows.py --batch 10`
2. Review the slideshows in the output folder
3. Trash any that feel off, keep the good ones
4. Download to phone, add trending audio in TikTok
5. For each slide, type the text from `text_guide.txt` using TikTok's default bold white font
6. Post throughout the day

### Evening (5 min)
1. Check TikTok analytics on what you posted
2. Open this file, update the Performance Tracking section:
   - "Curiosity hooks outperformed relatable hooks today"
   - "Story slide 3 text was too long"
   - "The pets screenshot got the most comments"
3. Run Claude Code to adjust generation parameters for tomorrow

### Weekly
- Review best performing hooks and create variations
- Add new hook formulas based on what's trending in your niche
- Update the Performance Tracking section
- Check if downloads are coming from TikTok traffic

---

## Notes
- The pets grid screenshot (Kiki, Leo, Freddie, etc.) is your strongest reveal asset — use it first
- "Romanticizing my walks" and "POV: you finally became..." perform best in aspirational niches per TikTok data
- Don't over-engineer. Ship slideshows, learn, adjust. Speed > perfection.
