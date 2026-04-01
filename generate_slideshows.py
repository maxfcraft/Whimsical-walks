#!/usr/bin/env python3
"""
generate_slideshows.py — Whimsical Walks TikTok Slideshow Generator

Generates clean 1080×1920 background images (NO text) + a text_guide.txt
telling you exactly what to type on each slide in TikTok's native bold white text editor.

Usage:
    python generate_slideshows.py              # 1 slideshow
    python generate_slideshows.py --batch 10   # 10 slideshows
    python generate_slideshows.py --batch 10 --dry-run  # preview without API calls
"""

import argparse
import os
import random
import sys
import time
from datetime import date
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFilter

load_dotenv()

# ── Config ─────────────────────────────────────────────────────────────────────
W, H = 1080, 1920
API_KEY = os.getenv("GEMINI_API_KEY")
OUTPUT_ROOT = Path("output")
SCREENSHOTS_DIR = Path("assets/screenshots")
IMAGEN_MODEL = "imagen-3.0-generate-002"
RPM_DELAY = 7  # seconds between Imagen calls (~8 RPM, safely under free tier)

# ── Hook Bank ───────────────────────────────────────────────────────────────────
# Each hook has: text for slide 1, 3-line story for slides 2-4, background mood for Imagen
HOOKS = [
    # ── Relatable Problem ──────────────────────────────────────────────────────
    {
        "id": "rp_motivation",
        "category": "relatable_problem",
        "hook_text": "I literally cannot motivate myself to go on walks anymore",
        "story": [
            "like I'll put my shoes on and everything",
            "and then just... sit back down and open TikTok",
            "I needed a reason to actually go outside",
        ],
        "bg_mood": "cozy bedroom morning, unmade bed, soft pink tones, phone on pillow, warm morning light, dreamy film grain, no people",
    },
    {
        "id": "rp_10k",
        "category": "relatable_problem",
        "hook_text": "I told myself I'd hit 10k steps every day this month... it lasted 2 days",
        "story": [
            "day 1 was cute. day 2 was fine.",
            "day 3 it rained and I decided that counted as a rest day",
            "the problem isn't laziness. it's that walking alone is just boring",
        ],
        "bg_mood": "rainy window with droplets, soft cozy interior blur, warm amber light, whimsical aesthetic, no people",
    },
    {
        "id": "rp_screentime",
        "category": "relatable_problem",
        "hook_text": "My screen time is embarrassing and I know a walk would fix it but they're so boring",
        "story": [
            "6 hours. my screen time was literally 6 hours yesterday",
            "I WANT to be an outside girl. I just need a reason to go",
            "turns out the reason was this app",
        ],
        "bg_mood": "soft morning light through sheer curtains, cozy window seat, dreamy blurred background, warm tones, no people",
    },
    {
        "id": "rp_girl",
        "category": "relatable_problem",
        "hook_text": "I want to be the girl who goes on pretty walks but I have zero motivation",
        "story": [
            "she wakes up, makes her little tea, and just... goes outside. how.",
            "I've been trying to be her for literally two years",
            "I finally figured out what she has that I don't",
        ],
        "bg_mood": "dreamy golden hour path through tall trees, dappled sunlight, wildflowers, soft bokeh, whimsical cottagecore, no people",
    },
    # ── Curiosity / Discovery ──────────────────────────────────────────────────
    {
        "id": "cur_want",
        "category": "curiosity",
        "hook_text": "Wait this app actually made me WANT to go outside",
        "story": [
            "it gives you little quests to complete on your walk",
            "\"find something heart-shaped\" \"photograph a door that interests you\"",
            "I was out the door in 5 minutes. that never happens.",
        ],
        "bg_mood": "sunlit meadow path with wildflowers, warm golden hour, dreamy bokeh background, soft aesthetic, no people",
    },
    {
        "id": "cur_whimsical",
        "category": "curiosity",
        "hook_text": "OK who made a step tracker for girls who want to be whimsical",
        "story": [
            "it's pink. it has little companion pets. the quests are genuinely fun.",
            "it's like someone took a Pinterest board and made it into an app",
            "the polaroid filter on your quest photos is so good I screenshot them",
        ],
        "bg_mood": "whimsical cottage garden, pink roses and wildflowers, fairy tale aesthetic, soft warm light, no people, vertical portrait",
    },
    {
        "id": "cur_obsessed",
        "category": "curiosity",
        "hook_text": "I found the most aesthetic step counter app and I'm obsessed",
        "story": [
            "it looks like a Pinterest board, not a fitness app",
            "there are little companion animals you unlock the more you walk",
            "I have a koala named Kiki. I will not be accepting criticism.",
        ],
        "bg_mood": "aesthetic flat lay, soft cream background, pink flowers, delicate objects, morning light, cottagecore, no text",
    },
    {
        "id": "cur_adventure",
        "category": "curiosity",
        "hook_text": "This app turned my boring neighborhood walk into an actual adventure",
        "story": [
            "I've walked the same 3 streets for two years and never noticed anything",
            "today's quest: find the most interesting door on your route",
            "found a green door with a fox knocker and genuinely got excited",
        ],
        "bg_mood": "charming neighborhood street at golden hour, interesting doorways, warm light, magical feeling, no people",
    },
    # ── Transformation ─────────────────────────────────────────────────────────
    {
        "id": "tr_pov",
        "category": "transformation",
        "hook_text": "POV: you finally became the girl who goes on whimsical walks every day",
        "story": [
            "she doesn't dread it. she looks forward to it.",
            "she has a little quest waiting. a companion that greets her when she gets home.",
            "she has a 14-day streak and she's not breaking it.",
        ],
        "bg_mood": "girl silhouette walking through golden meadow, flowing dress, warm sunset light, dreamy whimsical cottagecore, soft tones",
    },
    {
        "id": "tr_steps",
        "category": "transformation",
        "hook_text": "Me before this app: 2,000 steps. Me after: can't stop going outside",
        "story": [
            "genuinely thought I was just not a walking person",
            "turns out I needed it to feel like more than just... walking",
            "118,000 steps and I'm trying to unlock a little bear named Honey",
        ],
        "bg_mood": "sunny park path at golden hour, green trees, warm light, joyful atmosphere, soft aesthetic, no people",
    },
    {
        "id": "tr_grass",
        "category": "transformation",
        "hook_text": "How I went from doom scrolling to actually touching grass every single day",
        "story": [
            "I replaced 30 minutes of morning scrolling with a walk",
            "the quests give it purpose. the pets give it stakes.",
            "6-hour screen time is now 3 hours. my therapist is proud.",
        ],
        "bg_mood": "dewy morning grass close-up, soft green bokeh, sunrise warm light, peaceful nature, whimsical, no people",
    },
    # ── Challenge / Social ─────────────────────────────────────────────────────
    {
        "id": "ch_bet",
        "category": "challenge",
        "hook_text": "My friend bet me I couldn't hit 10k steps for 30 days straight",
        "story": [
            "she knows me. she KNOWS I give up on things.",
            "I downloaded this app the same day as a joke",
            "day 22. I am winning. I have a rabbit named Rosie.",
        ],
        "bg_mood": "two girl silhouettes walking together at golden hour, laughing, backlit, warm tones, friendship aesthetic",
    },
    {
        "id": "ch_30day",
        "category": "challenge",
        "hook_text": "Doing a 30-day whimsical walk challenge and this app is literally carrying me",
        "story": [
            "the streak feature is what got me. I cannot break it. I physically cannot.",
            "the quests reset daily so every walk feels different",
            "on day 11 I got rained on and still finished because I needed the steps for Poppy",
        ],
        "bg_mood": "aesthetic journal open with pressed flowers, pink pen, soft morning light, cozy desk, cottagecore",
    },
    # ── Aspiration ─────────────────────────────────────────────────────────────
    {
        "id": "asp_golden",
        "category": "aspiration",
        "hook_text": "The version of me that goes on golden hour walks every evening exists and she's so close",
        "story": [
            "she doesn't need motivation. her quest is already waiting.",
            "she knows her favorite route. she has her little companion.",
            "she's been walking with me every day for three weeks now.",
        ],
        "bg_mood": "breathtaking golden hour path, warm orange light through trees, dreamy lens flare, aspirational nature photography, no people",
    },
    {
        "id": "asp_romanticize",
        "category": "aspiration",
        "hook_text": "Romanticizing my walks was the best decision I ever made",
        "story": [
            "I pretend I'm a main character on a quest. (I am. the app said so.)",
            "there's something about having a tiny koala waiting on your home screen",
            "it sounds silly. it works completely.",
        ],
        "bg_mood": "romantic walk path lined with cherry blossoms, petals falling, soft pink tones, magical lighting, whimsical aesthetic, no people",
    },
]

# ── Background image prompt pools ──────────────────────────────────────────────
NATURE_BGS = [
    "golden hour sunlight filtering through tall grass, wildflowers, warm tones, dreamy bokeh, no people, whimsical cottagecore, film grain",
    "morning mist over a meadow path, soft pink sunrise light, dewy wildflowers, whimsical, no people",
    "autumn leaves on a quiet park path, warm amber and orange light, soft focus, peaceful, aesthetic photography, no people",
    "cherry blossom petals falling on a mossy stone path, soft pink tones, dreamy spring, no people",
    "sunflower field at golden hour, warm golden light, soft bokeh, dreamy, no people, vertical",
    "winding country path through green hills, soft morning light, whimsical, cottagecore, no people",
    "wildflower meadow at magic hour, purple and pink flowers, warm sunset tones, dreamy, no people",
    "forest path with golden light beams, soft green and gold tones, magical, no people",
    "stone path through an English cottage garden, roses, soft light, dreamy, no people",
    "misty morning lake with reflections, soft pink and lavender sky, peaceful, no people",
]

CTA_BGS = [
    "soft watercolor pink and cream floral background, delicate flowers, no text, minimal aesthetic",
    "blush pink rose petals scattered on cream linen, soft light, beautiful, minimal",
    "pastel pink gradient sky with delicate flower silhouettes, dreamy, minimal",
    "soft pink and white peony flowers, dreamy bokeh, feminine aesthetic, no text",
    "cream background with scattered pressed flowers, vintage aesthetic, soft light",
]

# ── App reveal screenshot assignments ──────────────────────────────────────────
REVEAL_PAIRS = [
    # Primary pair (most visually impactful)
    [
        {"file": "home.png",  "caption": "it's called Whimsical Walks"},
        {"file": "pets.png",  "caption": "unlock companions by walking 🐨"},
    ],
    # Secondary pair
    [
        {"file": "quests.png",   "caption": "daily quests give every walk a purpose"},
        {"file": "profile.png",  "caption": "track your whimsical journey"},
    ],
    # Mix 1
    [
        {"file": "home.png",     "caption": "the most aesthetic step tracker"},
        {"file": "quests.png",   "caption": "a new quest every single day"},
    ],
    # Mix 2
    [
        {"file": "pets.png",     "caption": "kiki. leo. freddie. honey. 🐻"},
        {"file": "profile.png",  "caption": "your streak. your companions. your journey."},
    ],
]

CTA_OPTIONS = [
    "link in bio to download 🩷",
    "it's called Whimsical Walks — link in bio",
    "comment WALK and I'll send you the link",
    "search Whimsical Walks on the App Store 🌸",
    "free on TestFlight rn — link in bio",
]


# ── Image generation ────────────────────────────────────────────────────────────

def setup_client():
    """Initialize Gemini client. Exits with helpful message if API key missing."""
    if not API_KEY:
        sys.exit(
            "Error: GEMINI_API_KEY not found.\n"
            "Copy .env.example to .env and add your key."
        )
    try:
        from google import genai
        return genai.Client(api_key=API_KEY)
    except ImportError:
        sys.exit("Error: google-genai not installed. Run: pip install -r requirements.txt")


def generate_bg(client, prompt: str) -> Image.Image:
    """Call Imagen 3 and return a PIL Image at exactly 1080×1920."""
    from google.genai import types

    full_prompt = (
        f"{prompt}, vertical portrait 9:16 orientation, "
        "no text, no watermarks, no logos, photographic quality"
    )
    response = client.models.generate_images(
        model=IMAGEN_MODEL,
        prompt=full_prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio="9:16",
        ),
    )
    img_bytes = response.generated_images[0].image.image_bytes
    img = Image.open(BytesIO(img_bytes)).convert("RGB")
    return img.resize((W, H), Image.LANCZOS)


def make_fallback_bg(color=(245, 237, 235)) -> Image.Image:
    """Soft cream fallback when Imagen fails."""
    img = Image.new("RGB", (W, H), color)
    draw = ImageDraw.Draw(img)
    # Subtle vignette
    for i in range(200):
        alpha = int(30 * (i / 200))
        draw.rectangle([i, i, W - i, H - i], outline=(200, 180, 178, alpha))
    return img


def make_reveal_slide(screenshot_path: Path) -> Image.Image:
    """
    Composite an app screenshot centered on a soft cream background
    with a subtle drop shadow. Looks like an Apple product page.
    """
    # Soft warm cream background
    bg = Image.new("RGB", (W, H), (253, 248, 244))

    # Subtle top and bottom gradient vignette
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for i in range(300):
        a = int(40 * (1 - i / 300))
        draw.line([(0, i), (W, i)], fill=(200, 180, 175, a))
        draw.line([(0, H - i), (W, H - i)], fill=(200, 180, 175, a))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")

    # Load screenshot
    shot = Image.open(screenshot_path).convert("RGBA")

    # Scale to fit within 880px wide
    max_w = 880
    scale = max_w / shot.width
    new_h = int(shot.height * scale)
    shot = shot.resize((max_w, new_h), Image.LANCZOS)

    # Clamp height — leave at least 120px top and bottom
    max_h = H - 240
    if new_h > max_h:
        scale2 = max_h / new_h
        shot = shot.resize((int(max_w * scale2), max_h), Image.LANCZOS)
        max_w = shot.width
        new_h = shot.height

    # Drop shadow
    shadow_offset = 18
    shadow = Image.new("RGBA", (max_w + shadow_offset * 2, new_h + shadow_offset * 2), (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.rounded_rectangle(
        [shadow_offset, shadow_offset, max_w + shadow_offset, new_h + shadow_offset],
        radius=30,
        fill=(0, 0, 0, 60),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=16))
    x = (W - max_w) // 2
    y = (H - new_h) // 2
    bg.paste(shadow, (x - shadow_offset, y - shadow_offset), shadow)

    # Paste screenshot
    if shot.mode == "RGBA":
        bg.paste(shot, (x, y), shot)
    else:
        bg.paste(shot, (x, y))

    return bg


def make_placeholder_reveal(feature: str) -> Image.Image:
    """Placeholder when screenshot file is missing."""
    img = make_fallback_bg((252, 244, 248))
    draw = ImageDraw.Draw(img)
    # Phone outline placeholder
    rx, ry = W // 2 - 160, H // 2 - 280
    rw, rh = 320, 560
    draw.rounded_rectangle([rx, ry, rx + rw, ry + rh], radius=24, outline=(210, 180, 185), width=3)
    draw.text(
        (W // 2, H // 2),
        f"Add screenshot:\nassets/screenshots/\n{feature}",
        fill=(180, 150, 155),
        anchor="mm",
        align="center",
    )
    return img


# ── Text guide ─────────────────────────────────────────────────────────────────

def build_text_guide(hook: dict, reveals: list, cta: str) -> str:
    """Return the full text_guide.txt content for this slideshow."""
    lines = [
        "=" * 56,
        f"WHIMSICAL WALKS SLIDESHOW — {hook['id'].upper()}",
        "=" * 56,
        "",
        "HOW TO POST IN TIKTOK:",
        "1. Tap + → Photo",
        "2. Select images 01 through 07 in order",
        "3. Add trending soft/aesthetic audio",
        "4. On each slide tap Text → type the line below",
        "   Use: Bold • White • Centered (default TikTok style)",
        "",
        "─" * 56,
        "",
        "SLIDE 01 — HOOK",
        f'   "{hook["hook_text"]}"',
        "",
    ]

    for i, story_line in enumerate(hook["story"], start=2):
        lines += [
            f"SLIDE 0{i} — STORY",
            f'   "{story_line}"',
            "",
        ]

    for j, rev in enumerate(reveals, start=5):
        lines += [
            f"SLIDE 0{j} — REVEAL  (smaller text, bottom third)",
            f'   "{rev["caption"]}"',
            "",
        ]

    lines += [
        "SLIDE 07 — CTA",
        f'   "{cta}"',
        "",
        "─" * 56,
        "",
        "CAPTION (copy-paste):",
        f"   {hook['hook_text'].lower()} 🌸 #whimsicalwalks #walkwithme #10ksteps #steptracker #cottagecore #girlswhoWalk",
        "",
        "HASHTAG NOTE: Replace 1-2 hashtags with whatever's trending",
        "that day for maximum reach.",
        "",
    ]
    return "\n".join(lines)


# ── Slideshow generator ────────────────────────────────────────────────────────

def generate_slideshow(client, hook: dict, out_dir: Path, reveal_pair: list, dry_run: bool):
    """Generate all 7 images + text_guide.txt for one slideshow."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # Assign background prompts
    nature_pool = NATURE_BGS.copy()
    random.shuffle(nature_pool)

    slides = [
        ("01_hook.png",   hook["bg_mood"],      "lifestyle"),
        ("02_story.png",  nature_pool[0],        "lifestyle"),
        ("03_story.png",  nature_pool[1],        "lifestyle"),
        ("04_story.png",  nature_pool[2],        "lifestyle"),
        ("07_cta.png",    random.choice(CTA_BGS), "cta"),
    ]

    # Generate Imagen backgrounds
    for filename, prompt, _ in slides:
        dest = out_dir / filename
        if dry_run:
            print(f"  [dry-run] Would generate: {filename}")
            make_fallback_bg().save(dest)
        else:
            print(f"  Generating {filename}...")
            try:
                img = generate_bg(client, prompt)
                img.save(dest)
            except Exception as e:
                print(f"  Warning: {filename} failed ({e}) — using fallback")
                make_fallback_bg().save(dest)
            time.sleep(RPM_DELAY)

    # Reveal slides — use real screenshots or placeholders
    for j, rev in enumerate(reveal_pair, start=5):
        filename = f"0{j}_reveal.png"
        shot_path = SCREENSHOTS_DIR / rev["file"]
        if shot_path.exists():
            img = make_reveal_slide(shot_path)
            print(f"  Composited {filename} from {rev['file']}")
        else:
            img = make_placeholder_reveal(rev["file"])
            print(f"  Placeholder {filename} (add {rev['file']} to assets/screenshots/)")
        img.save(out_dir / filename)

    # Text guide
    cta = random.choice(CTA_OPTIONS)
    guide = build_text_guide(hook, reveal_pair, cta)
    (out_dir / "text_guide.txt").write_text(guide)
    print(f"  Saved text_guide.txt")


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Whimsical Walks — TikTok slideshow generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--batch", type=int, default=1, metavar="N",
        help="Number of slideshows to generate (default: 1)",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Skip Imagen API calls, output fallback images (fast, free)",
    )
    args = parser.parse_args()

    if args.dry_run:
        print("Dry-run mode: no API calls, fallback images only\n")
        client = None
    else:
        client = setup_client()

    # Shuffle hooks so batch variety is good
    hooks = HOOKS.copy()
    random.shuffle(hooks)

    today = date.today().isoformat()
    total_api_calls = args.batch * 5  # 5 Imagen calls per slideshow
    eta_min = (total_api_calls * RPM_DELAY) // 60

    if not args.dry_run and args.batch > 1:
        print(f"Generating {args.batch} slideshows ({total_api_calls} Imagen calls)")
        print(f"Estimated time: ~{eta_min}-{eta_min + 2} minutes\n")

    for i in range(args.batch):
        hook = hooks[i % len(hooks)]
        idx = str(i + 1).zfill(3)
        out_dir = OUTPUT_ROOT / f"slideshow_{today}_{idx}"
        reveal_pair = REVEAL_PAIRS[i % len(REVEAL_PAIRS)]

        print(f"[{i + 1}/{args.batch}] \"{hook['hook_text'][:55]}\"")
        print(f"  → {out_dir}/")

        generate_slideshow(client, hook, out_dir, reveal_pair, dry_run=args.dry_run)
        print()

    print(f"Done! {args.batch} slideshow(s) ready in {OUTPUT_ROOT}/")
    if not args.dry_run:
        print("Open each folder, review the images, check text_guide.txt, then post.")


if __name__ == "__main__":
    main()
