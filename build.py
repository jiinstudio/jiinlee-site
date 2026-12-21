"""Builds the static jiinlee.com pages into this folder.
Run: python3 build.py   (pages are plain HTML, this script only saves typing)
"""
import os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.jiinlee.com"
RESUME = "/JiinLee_Resume.pdf"
EMAIL = "mailto:jiin9442@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/jiinlee"

def rich(t):
    """{s|..} strong, {m|..} muted, {g|..} grey. Text is HTML-escaped first."""
    t = html.escape(t, quote=False)
    return re.sub(r"\{([smg])\|(.*?)\}", r'<span class="\1">\2</span>', t, flags=re.S)

def page(path, title, desc, body, active=None, extra_js=False):
    canon = SITE + ("/" if path == "" else "/" + path)
    nav = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a></li>'
        for key, label, href in [("work", "WORK", "/"), ("about", "ABOUT", "/about/"), ("play", "PLAYGROUND", "/playground/")]
    )
    js = '\n<script src="/js/site.js" defer></script>' if extra_js else ""
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}/images/common/2ea81aa1.png">
<meta property="og:url" content="{canon}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/images/common/8bbd3078.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;1,400&family=JetBrains+Mono:wght@100;300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
</head>
<body>
<header class="site-header">
<a class="logo" href="/">Jiin Lee</a>
<ul class="nav">{nav}</ul>
</header>
<main>
{body}
</main>
<footer class="site-footer">
<p class="links"><a href="{EMAIL}">Email</a><span>·</span><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a><span>·</span><a href="{RESUME}" target="_blank" rel="noopener">Resume</a></p>
<p>© 2026 Jiin Lee</p>
</footer>{js}
</body>
</html>
"""
    # relative links so the site also works on a github.io preview address
    depth = 0 if not path or path.startswith("404") else 1
    pre = "../" * depth if depth else "./"
    if not path.startswith("404"):
        doc = re.sub(r'((?:src|href|poster|data-full)=")/(?!/)', lambda m: m.group(1) + pre, doc)
        doc = doc.replace('href="./"', 'href="./index.html"') if depth == 0 else doc
    out = os.path.join(ROOT, path, "index.html") if path else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)

def img(src, alt="", cls="", w=None, h=None, lazy=True):
    a = f' class="{cls}"' if cls else ""
    size = f' width="{w}" height="{h}"' if w else ""
    ld = ' loading="lazy" decoding="async"' if lazy else ""
    return f'<img src="{src}" alt="{html.escape(alt)}"{a}{size}{ld}>'

# ---------------- shared case-study blocks ----------------
def intro(name, tagline, meta):
    cells = []
    for i, (k, v) in enumerate(meta):
        full = ' class="full"' if (k == "PLATFORM" and i == len(meta) - 1) else ""
        cells.append(f'<div{full}><p class="label">{k}</p><p>{rich(v)}</p></div>')
    return f"""<section class="intro">
<h1>{name}</h1>
<div><p class="tagline">{rich(tagline)}</p>
<div class="meta">{''.join(cells)}</div></div>
</section>"""

def band(heading, paras, label=None, italic=False):
    lb = f'<p class="label">{label}</p>' if label else ""
    ps = "".join(f"<p>{rich(p)}</p>" for p in paras)
    return f'<section class="band{" italic" if italic else ""}">{lb}<h2>{rich(heading)}</h2><div class="body">{ps}</div></section>'

def split(label, heading, paras, tight=False, inner="", rule=True):
    ps = "".join(f"<p>{rich(p)}</p>" for p in paras)
    r = '<hr class="rule">' if rule else ""
    return f"""{r}<section class="sec">
<div class="split"><div><p class="label">{label}</p><h2>{rich(heading)}</h2></div><div class="text{' tight' if tight else ''}">{ps}</div></div>
{inner}
</section>"""

def statement(label, heading, points=None, grid=None, rule=False):
    out = ['<hr class="rule">' if rule else "", '<section class="sec statement">', f'<p class="label">{label}</p><h2>{rich(heading)}</h2>']
    if points:
        out.append('<div class="points">' + "".join(f'<div><p class="label">{k}</p><p>{rich(v)}</p></div>' for k, v in points) + "</div>")
    if grid:
        out.append('<div class="grid4">' + "".join(f'<div><p class="label">{k}</p><p>{rich(v)}</p></div>' for k, v in grid) + "</div>")
    out.append("</section>")
    return "".join(out)

def features(rows, folder):
    out = ['<div class="features">']
    for r in rows:
        src, kind, label, text = r
        lab = f'<p class="small">{html.escape(label)}</p>' if kind == "small" else f'<p class="label">{html.escape(label)}</p>'
        t = f'<div class="txt">{lab}<p>{rich(text)}</p></div>'
        im = img(f"/images/{folder}/{src}.webp", label, w=475, h=513)
        rev = kind == "rev"
        out.append(f'<div class="feature{" rev" if rev else ""}">' + (t + im if rev else im + t) + "</div>")
    out.append("</div>")
    return "".join(out)

def pager(prev, nxt):
    return f'<nav class="pager"><a href="/{prev}/">&lt;  Previous</a><a href="/{nxt}/">Next  &gt;</a></nav>'

def carousel(ids, alt):
    slides = "".join(img(f"/images/trustlease/{i}.webp", f"{alt} {n+1}", w=843, h=474) for n, i in enumerate(ids))
    thumbs = "".join(f'<button type="button" aria-label="Slide {n+1}">{img(f"/images/trustlease/{i}.webp", "")}</button>' for n, i in enumerate(ids))
    return f"""<div class="carousel" data-carousel>
<div class="viewport"><div class="track">{slides}</div></div>
<button class="arrow prev" type="button" aria-label="Previous slide">&lsaquo;</button>
<button class="arrow next" type="button" aria-label="Next slide">&rsaquo;</button>
<div class="thumbs">{thumbs}</div>
</div>"""

LIGHTBOX = '<div class="lightbox" role="dialog" aria-modal="true" aria-label="Image viewer"><button class="close" type="button">CLOSE</button><img alt=""></div>'

# ================= HOME =================
cards = [
    ("bok", "fbe90f24", "BOK Healthcare (2023-2026)", "An AI layer that turns wearable and diet data into personal daily actions.", "UX/UI Design Lead", "Healthtech · B2C · App · Web · Shopify · Shipped"),
    ("trustlease", "08990890", "Trust Lease (2025-2026)", "A rental platform that builds trust into the experience, not onto users.", "Researcher & Product Designer", "Proptech · C2C · App · MSc Research"),
    ("ponte", "204b8fb9", "Ponte (2026)", "Personalised care guidance that speaks to the doctor in the user’s language.", "Researcher & Product Designer", "Healthtech · B2C · App · Concept"),
    ("miniko", "b6e9e674", "MINIKO (2026)", "Brand identity and e-commerce for a Korean culture store in Italy, built as one system across web and print.", "Brand & Product Designer", "Retail · Brand · Web · E-commerce · Pre-launch"),
    ("fundmatch", "1f90c375", "Fund Match (2022)", "Takes owners from finding the right fund to securing it, no sign-up needed.", "UX Designer", "Fintech · B2B · SME · App · Shipped"),
]
words = "Product designer across banking, health and AI-driven services. I find the moments where people get lost and turn them into clear, trustworthy experiences.".split()
hero = ('<div class="hero-track"><section class="intro-hero"><p class="eyebrow">Jiin Lee · Product Designer (UX/UI)</p><h1 class="title">Clarity where it matters most.</h1>'
        '<p class="desc" data-reveal>' + " ".join(f'<span class="w">{html.escape(w)}</span>' for w in words) + "</p></section><div class=\"spacer\"></div></div>")
home = hero + '<section class="work-grid">' + "".join(
    f'<a class="card" href="/{slug}/">{img(f"/images/home/{im}.webp", title, "thumb", 300, 300, lazy=i > 1)}<h2>{html.escape(title)}</h2><p class="desc">{html.escape(desc)}</p><p class="role">{html.escape(role)}</p><p class="tags">{html.escape(tags)}</p></a>'
    for i, (slug, im, title, desc, role, tags) in enumerate(cards)
) + "</section>"
DESC_HOME = "Product designer moving to France, designing for trust and clarity in complex services like banking and health. EU work authorization."
page("", "Jiin Lee | Product Designer", DESC_HOME, home, "work", extra_js=True)

# ================= ABOUT =================
about = f"""<section class="about">
<div class="side">
<p class="hi">Hi, I’m Jiin.</p>
<p class="label">Location</p><p>France (Open to Remote/Relocation)</p>
<p class="label second">Work authorization</p><p>EU/EEA (Full rights; no sponsorship required), South Korea</p>
<div class="links"><a href="{RESUME}" target="_blank" rel="noopener">Resume</a><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a><a href="{EMAIL}">Email</a></div>
</div>
<div class="main">
{img("/images/about/5eadaa83.webp", "Jiin Lee", "photo", 578, 413, lazy=False)}
<h2 class="lead">I’m a product designer who designs for the moments when people get lost in unfamiliar systems.</h2>
<div class="body">
<p>Most of my work has been in <span class="s">banking and health</span>, where trust and clarity matter most. I’m also drawn to <span class="s">education and the environment</span>, where the same problems show up.</p>
<p>AI speeds up much of my work, from research to prototyping. But the faster it handles the repeatable parts, the more the outcome depends on <span class="s">a human read of the problem.</span> That’s the part I bring, and it’s why empathy still sits at the center of how I design.</p>
<p>Away from the screen, I write fiction, read, press leaves I find on the street, and take long walks with a coffee.</p>
</div>
</div>
</section>"""
page("about", "About | Jiin Lee", DESC_HOME, about, "about")

# ================= PLAYGROUND =================
play = f"""<section class="play">
<a href="/aina/"><h2>ʻāina</h2><p>Photography</p>{img("/images/playground/fa49a1dc.webp", "ʻāina photography", w=358, h=358, lazy=False)}</a>
<a href="/posterrack/"><h2>poster rack</h2><p>Poster design</p>{img("/images/playground/393d8a87.webp", "Poster rack", w=358, h=358, lazy=False)}</a>
</section>"""
page("playground", "Playground | Jiin Lee", DESC_HOME, play, "play")

# ================= AINA =================
W, H, X0, Y0 = 1284, 2081, 184, 139
tiles = [("fa49a1dc",184,139,574,432),("2fb84dfc",768,139,231,348),("c1042d4e",1009,139,459,348),("0721b5dc",768,497,700,467),("95f39b89",184,581,574,383),
         ("7bf4415d",184,974,570,380),("8a5a84e8",764,974,704,469),("c261f8c5",184,1364,570,320),("ea5b3be4",764,1453,347,231),("246ccd55",1121,1453,347,231),
         ("5372ae31",184,1694,482,342),("0613a67c",676,1694,792,526),("24baefef",184,2046,212,174),("c0580601",406,2046,260,174)]
pct = lambda v, t: f"{v / t * 100:.4f}%"
aina = '<section class="collage">' + "".join(
    f'<button type="button" style="left:{pct(x-X0,W)};top:{pct(y-Y0,H)};width:{pct(w,W)};height:{pct(h,H)}" data-full="/images/aina/{i}.webp">{img(f"/images/aina/{i}.webp", "ʻāina photograph", w=w, h=h, lazy=n > 4)}</button>'
    for n, (i, x, y, w, h) in enumerate(tiles)) + "</section>" + LIGHTBOX
page("aina", "ʻāina | Jiin Lee", "ʻāina, a photography series by Jiin Lee.", aina, "play", extra_js=True)

# ================= POSTER RACK =================
posters = '<section class="posters">' + "".join(
    f'<button type="button" data-full="/images/posterrack/{i}.webp">{img(f"/images/posterrack/{i}.webp", "Poster", w=450, h=637, lazy=n > 1)}</button>'
    for n, i in enumerate(["393d8a87", "c18313d4", "5ae226ea", "b6ab756d"])) + "</section>" + LIGHTBOX
page("posterrack", "poster rack | Jiin Lee", "poster rack, poster design by Jiin Lee.", posters, "play", extra_js=True)

# ================= BOK =================
bok = [
    img("/images/bok/b53cb69f.webp", "BOK Healthcare app screens", "hero", 1272, 530, lazy=False),
    intro("BOK Healthcare", "Leading the UX/UI for an AI wellness app that turns wearable and diet data into personal daily actions.",
          [("ROLE", "UX/UI Design Lead (sole designer)"), ("YEAR", "2023-2026"), ("TEAM", "1 PM, 3-4 Engineers"), ("STATUS", "Shipped"), ("PLATFORM", "Mobile app, Web, Shopify")]),
    band("PROJECT OVERVIEW", ["BOK is an AI wellness app paired with its own smart ring. It turns the ring’s health data, from sleep to heart rate variability, together with diet logs into personal daily actions that help users stay in balance."]),
    statement("PROBLEM DEFINITION", "Wearables track dozens of health metrics, from sleep to heart rate variability. But users couldn’t tell what those numbers meant for how they felt, or what to do next.",
              points=[("PAIN POINT (01)", "Users could see their numbers, but not what they meant."), ("PAIN POINT (02)", "Even when they understood, they didn’t know what to change in their day."), ("PAIN POINT (03)", "Without a clear payoff, checking the app never became a habit.")]),
    band("HOW MIGHT WE", ["How might we design an experience that effectively translates wearable health data into actionable daily behaviors?"]),
    statement("SYSTEM ARCHITECTURE", "Data-to-Action Pipeline", grid=[
        ("Contextual Data Ingestion (01)", "Beyond simple numbers, this stage captures the context of a user's eating habits and daily routines. This serves as the essential \"raw material\" that allows data to be translated into actual behavior."),
        ("Dynamic Action Generation (03)", "Based on the analyzed data, the system creates behavioral guidelines best suited to the user's current status. This is a key step that provides actionable, real-time guidance rather than vague health information."),
        ("AI-Driven Interpretive Engine (02)", "The system uses AI to integrate and analyze complex, fragmented signals. In this process, raw data is transformed into \"digestible feedback\" that users can easily understand at a glance."),
        ("Continuous Adaptive Loop (04)", "The system monitors daily and weekly progress to see if the suggested actions are turning into real habits. Through this loop, the system builds a more refined algorithm that evolves along with the user’s changes.")]),
    '<section class="sec" style="padding-top:20px">' + features([
        ("d9dcfa8d", "img", "Autonomic State Feedback UI", "Designed a comprehensive scoring system on the main screen that integrates autonomic balance with key health metrics, enabling users to intuitively perceive their real-time condition."),
        ("a84bd243", "rev", "Personalized Diet Recommendation UI", "Suggests optimal, personalized meal plans to support autonomic regulation by matching analyzed health data with the user's dietary preferences."),
        ("0a546cdd", "img", "Wearable Data Dashboard UI", "Built an integrated dashboard that visualizes complex raw data from wearables, allowing users to monitor trends in key biomarkers, such as sleep, activity levels, and HRV, at a glance."),
        ("31f91fa6", "rev", "Periodic Report UI", "Issues visualized periodic reports that deeply analyze accumulated health data to provide actionable health insights and allow users to track long-term trends.")], "bok") + "</section>",
    statement("CONSTRAINTS & LEARNINGS", "Balancing creative vision with practical realities", grid=[
        ("Technical Feasibility", "The importance of aligning design vision with technical infrastructure."),
        ("Strategic Design", "Gained a deeper understanding of designing for product sustainability within organizational constraints.")], rule=True),
    band("Redefining health communication through data and trust", [
        "BOK is a project designed to bridge the gap between various user-generated health signals and understandable language through daily routines.",
        "Shipped on iOS, Android, web and Shopify. There was no design system when I joined, so I built one from scratch, which made development noticeably faster.",
        "Through this project, I identified the critical importance of maintaining a trustworthy tone in the health domain, where uncertainty often exists, while designing AI interactions that preserve user agency."]),
    f"""<section class="gallery" style="margin-top:110px">
{img("/images/bok/c59dcd5a.webp", "BOK product overview", "full", 980, 551)}
<video controls playsinline preload="none" poster="/media/bok-website-poster.jpg" width="485" height="306"><source src="/media/bok-website.mp4" type="video/mp4"></video>
<video controls playsinline preload="none" poster="/media/bok-landing-poster.jpg" width="485" height="306"><source src="/media/bok-landing.mp4" type="video/mp4"></video>
<video controls playsinline preload="none" poster="/media/bok-shopify-poster.jpg" width="485" height="306"><source src="/media/bok-shopify.mp4" type="video/mp4"></video>
{img("/images/bok/60839dfe.webp", "BOK hardware kit", "sq", 485, 485)}
{img("/images/bok/60dfb6af.webp", "BOK smart ring", "sq", 485, 485)}
{img("/images/bok/8477bfb2.webp", "BOK smart ring case", "sq", 485, 485)}
{img("/images/bok/a9514cde.webp", "BOK smart scale", "sq", 485, 485)}
{img("/images/bok/3a4a1143.webp", "BOK stress relief patch", "sq", 485, 485)}
</section>""",
    pager("fundmatch", "trustlease"),
]
page("bok", "BOK Healthcare: AI Wellness Product Design | Jiin Lee",
     "Design lead for BOK Healthcare across the app, website, Shopify store, hardware, packaging and social content, turning wearable data into clear daily guidance.",
     "\n".join(bok), "work")

# ================= PONTE =================
steps = [("01", "Research", "Claude"), ("02", "Wireframe", "Claude"), ("03", "Prototype", "Google Stitch"), ("04", "Vibecode", "Lovable"), ("05", "Critique", "Claude"), ("06", "Refine", "Figma")]
tools = "".join(img(f"/images/ponte/{i}.webp", a, w=38, h=38) for i, a in [("0c2399da", "Claude"), ("6b85196a", "Google Stitch"), ("a5e5698d", "Lovable"), ("60c8451e", "Figma")])
ponte = [
    img("/images/ponte/775e9639.avif", "Ponte app screens", "hero", 1272, 530, lazy=False),
    intro("Ponte", "Situation-adaptive healthcare access for foreigners living in Italy. A self-directed study in what a product designer is for, in a world where anyone can use AI.",
          [("ROLE", "Researcher & Product Designer"), ("YEAR", "2026"), ("TEAM", "Solo project"), ("STATUS", "Concept"), ("PLATFORM", "Mobile app")]),
    band("What is a designer for, when anyone can prompt?", ["Using AI is no longer what sets a designer apart. Anyone can prompt a tool. So I asked a harder question: in that world, what does a product designer actually need to be good at? This project is my answer, worked out in the open."], italic=True),
    split("THE MESSAGE", "AI does the volume. I own the decisions.", ["On this project, AI took me from research to a working prototype in three days, work that would normally take about two weeks. The value I add is the last mile: the judgment about what is safe to ship, the craft that makes it real, and the preparation that lets engineers build it."], rule=False),
    split("THE PROCESS", "One AI-augmented pass, then the last mile by hand", ["AI carried the volume in the early steps. The last two are where the design actually got decided and made."],
          inner='<div class="steps">' + "".join(f'<div class="step"><p class="n">{n}</p><p class="name">{s}</p><p class="tool">{t}</p></div>' for n, s, t in steps) + "</div>"),
    split("01", "Research", [
        "I used Claude to map the landscape quickly: the Italian health system and its gatekeeper GP, the medico di base, the competitors, and the gap. A few findings anchored the concept.",
        "Italy has 5.56 million foreign residents, about 9.4% of the population, including roughly 96,000 foreign university students. The system runs on GP registration, and prescriptions from abroad are not honored.",
        "The existing products were either broad-but-shallow booking apps or traveler services that route people around the public system. Nobody owned depth for the long-term newcomer who has to live inside it. That gap became the brief."],
        inner='<div class="boxes"><div class="box"><h3>Front of house</h3><p>The input plus her situation, registered with the health service or not, produces one clear recommendation: pharmacy, GP first, specialist, or emergency, with a plain reason. Routing adapts to the situation, not just the symptom.</p></div><div class="box"><h3>Back of house</h3><p>When she picks a clinic, the same structured input is translated into the doctor\'s language and sent ahead of the visit. She walks in already understood.</p></div></div>'),
    split("02", "Wireframe", [
        "I shaped the hero flow as six screens, following one anxious newcomer from \"I'm sick and lost\" to \"I know where to go, why, what it costs, and my symptoms are already translated.\"",
        "I set the design guardrails at this stage too, because in health the constraints are the design: structured input as the spine, an always-visible emergency exit, and an explicit consent step before any health data is shared."],
        inner=img("/images/ponte/91c6f0bb.webp", "Ponte wireframes", "center-img", 600, 632)),
    split("03", "Prototype", [
        "I prototyped in Stitch, driven by a single source-of-truth design file so every screen stayed consistent. Stitch is strong on mobile and multi-screen work and exports natively to Figma, which fit my pipeline. This is where the six screens became an interactive flow.",
        "Stitch is fast and its output is genuinely attractive, but that speed comes with errors. My rule: fix the obvious problems right away, and flag the subtler ones for the refining pass, where they get the attention they need."],
        inner=features([
            ("64266549", "small", "01  SITUATION", "Country, stay, and health-system status. This is what makes routing adaptive."),
            ("a05e17da", "small", "02  SYMPTOM", "Structured by design, so the same input can be safely translated later."),
            ("593e530b", "small", "03  GUIDANCE | SIGNATURE", "One urgency-colored recommendation, with the emergency exit one tap away."),
            ("204b8fb9", "small", "04  CLINICS", "Honest signals first: English level, real price or \"not listed\", booking method."),
            ("0b694721", "small", "05  CONSENT", "An explicit consent gate, off by default, listing exactly what is shared."),
            ("e0d3681e", "small", "06  HANDOFF", "A summary in Korean and Italian, side by side, plus what to bring.")], "ponte")),
    split("04", "Vibecode", [
        "To stay fluent across the tool landscape, I took the same design into Lovable, a vibe-coding tool, to see how it handles the build. The goal was not to ship from it. The import came out close but not exact, and Lovable changed some things on its own.",
        "That is the nature of the category: a vibe-coding tool keeps its source of truth in running code, so it regenerates rather than preserves. An AI UI design tool like Stitch keeps the source of truth in an editable design file. Knowing that difference is how I decide which tool to reach for. I kept Figma as my source of truth and corrected the drift there."],
        inner=img("/images/ponte/8455da60.webp", "Ponte built in Lovable", "center-img", 696, 632)),
    split("05", "Design critique", ["Then I stress-tested the prototype with Claude against the design system and the safety rules. This is where the real decisions got made."],
          inner='<div class="callout fill"><h3>Caught in critique</h3><p>Generating sample content for the handoff screen, the AI produced a summary describing chest pain and shortness of breath radiating to the left shoulder, and the flow routed it to a GP booking. That is a textbook cardiac emergency, and routing it to a booking breaks the product\'s first safety rule. The machine produced something plausible and dangerous. I rewrote it to a throat-infection story that genuinely belongs with a GP, because the safety logic has to hold even in a demo. This is exactly why a human owns the call on what ships.</p></div>'
                '<div class="callout line"><h3>The guardrails I held the design to</h3><ol><li>Ponte never diagnoses or prescribes. It guides, translates, and hands off to a professional.</li><li>Structured input is the spine, not free text, so translation stays safe and consistent.</li><li>Red-flag symptoms route to 112, never to a booking.</li><li>Health information is shared only behind an explicit consent gate.</li><li>Data limits, like an unknown English level or an unlisted price, are shown honestly, not hidden.</li></ol></div>'),
    split("06", "Refining", [
        "Refining is the last mile, and it is where being a designer actually shows. There are two jobs. First, I reconcile every mismatch and error the earlier passes left behind: where the Stitch prototype and the Lovable build diverged, the invented Milan clinics that had to become Rome, the inconsistent icons, the safety slip from the critique. The fast tools hand you most of a screen. Closing the last stretch is the work.",
        "Second, I rebuild the design system to be scalable. Stitch exports its system as a flat image, not as usable styles, so I rebuilt it in Figma as real tokens and components: color, the type scale, the routing system. Built this way, every new screen inherits the same rules without re-deciding them, and an engineer can build straight from the file. AI handed me the picture. Turning it into a system that survives scale and handoff is the work only a designer does."],
        tight=True, inner=img("/images/ponte/b5ef14b0.webp", "Ponte design system in Figma", "center-img", 866, 585)),
    band("AI as intern, me as lead.", ["The tools gave me speed and a strong first draft. Everything that made the product trustworthy, the safety call, the honest data, the rebuilt system, came from judgment, not generation. In a world where everyone can prompt, that judgment is the job."], label="WHAT I LEARNED", italic=True),
    pager("trustlease", "fundmatch"),
]
ponte_html = "\n".join(ponte).replace('<p class="label">THE PROCESS</p>', '<p class="label">THE PROCESS</p>', 1)
# tool icons sit under the process paragraph
ponte_html = ponte_html.replace("The last two are where the design actually got decided and made.</p>", "The last two are where the design actually got decided and made.</p><div class=\"tools\">" + tools + "</div>", 1)
page("ponte", "Ponte: Healthcare Access for Foreigners | Jiin Lee",
     "How I used AI for the volume and human judgment for the decisions in a healthcare navigation concept for foreigners in Italy.", ponte_html, "work")

# ================= FUND MATCH =================
fm = [
    img("/images/fundmatch/9e9aabad.webp", "Fund Match app screens", "hero", 1272, 530, lazy=False),
    intro("Fund Match", "Helping small business owners find and secure the government funding that fits them.",
          [("ROLE", "Sole UX Designer"), ("YEAR", "2022"), ("TEAM", "1 UI designer, 1 PM, 1 Engineer"), ("STATUS", "Shipped"), ("PLATFORM", "Mobile app"), ("CLIENT", "Hana Bank")]),
    band("PROJECT OVERVIEW", ["For most small business owners, loans are a necessary part of running a business. Government funds exist to help, but the regulations and policies behind them are complex and take real time and effort to research. Each owner needs a way to find only the information that applies to them, without sifting through everything else."]),
    split("GOAL", "From searching to securing", [
        "Build a customized search service that is both useful and easy to use. By entering a few basic details, business owners can quickly find the government funds that fit their situation.",
        "The service is open to non-members as well, and instead of stopping at the search results, it guides users through the steps to actually secure the funding. This turns it from a simple lookup tool into a path toward becoming a real loan customer."], rule=False),
    statement("THE CHALLENGE", "Lower the barrier to government funding", points=[
        ("Challenge (01)", "Make the service open to everyone, both non-members and members."),
        ("Challenge (02)", "Provide a seamless, linear experience."),
        ("Challenge (03)", "Design a UI that is both functional and user-friendly.")], rule=True),
    split("SOLUTION 1", "Open to all users, members and non-members", [
        "Applying for a loan takes care and consideration, especially for small business owners who want to know which funds suit them and what the interest rates are before deciding.",
        "To keep the service accessible, users can search without logging in. Since sensitive details like the business registration number are required, the data is not stored unless the user chooses to connect with a branch consultant.",
        "For users who do want to apply, the service connects them smoothly to a consultation branch to move the loan process forward."],
        inner=features([("97a2f2fa", "img", "Home", "Non-members can start searching right away. Sign-up only comes up when they choose to take a real next step, so nothing blocks the first try."),
                        ("bbe45299", "img", "Popup", "If a user leaves mid-way, a prompt offers to save their inputs. It turns a drop-off into a reason to come back, and gently opens the door to signing up.")], "fundmatch")),
    split("SOLUTION 2", "A seamless, linear experience", [
        "Searching for government funds requires a lot of company information. Rather than spreading this across multiple screens, the form is designed to be completed on a single page.",
        "Once the details are entered, matching funds appear immediately, along with the reasons a user is eligible or not. This gives people everything they need in one place, without having to look elsewhere for answers."],
        inner=features([("18203389", "img", "Steps", "After the search, users see exactly what to do next to secure the funding, so the journey doesn't end at the results."),
                        ("cb04a555", "img", "Form", "Every input, required and optional, sits on one page. No multi-step back-and-forth, just one clear pass to a result.")], "fundmatch")),
    split("SOLUTION 3", "A functional, user-friendly UI", [
        "Government funds can feel intimidating, weighed down by complex rules and regulations.",
        "The interface is kept simple and approachable to remove that hesitation and make the process feel manageable."],
        inner=features([("227d8153", "img", "Tooltip", "Unfamiliar funding terms get plain-language explanations right where they appear, so users never have to leave to look something up."),
                        ("1f90c375", "img", "Result", "Results stay brief and surface what matters most, so people can judge their options at a glance instead of parsing dense policy text.")], "fundmatch")),
    '<section class="band" style="margin-top:110px"><div class="split"><div><p class="label">TAKEAWAYS</p><h2>Clarity is what builds trust in a regulated product</h2></div><div class="text">'
    '<p>After launch, both search completion and consultation requests increased.</p>'
    '<p>The hardest part wasn\'t the interface, it was making dense eligibility rules feel approachable without oversimplifying them. I learned that in a regulated domain, the design\'s job is to translate complexity into something a user can act on with confidence, not to hide it.</p>'
    '<p>Decisions like keeping the flow on one page, explaining terms in place, and protecting sensitive data unless the user opts in were all in service of that trust.</p></div></div></section>',
    pager("ponte", "bok"),
]
page("fundmatch", "Fund Match: Government Funding Search | Jiin Lee",
     "UX design for a service that helps small business owners find government funding they qualify for.", "\n".join(fm), "work")

# ================= TRUST LEASE =================
tl = [
    img("/images/trustlease/c3d4bb7d.avif", "Trust Lease app screens", "hero", 1272, 530, lazy=False),
    intro("Trust Lease", "A service design framework for building trust between tenants and landlords who meet as strangers online.",
          [("ROLE", "Researcher & Product Designer"), ("YEAR", "2025-2026"), ("TEAM", "Solo project"), ("STATUS", "MSc research"), ("PLATFORM", "Mobile app")]),
    split("PROBLEM DISCOVERY", "Distrust runs in both directions", ["In peer-to-peer long-term rental, tenants and landlords meet online as strangers and have to judge each other on signals they cannot verify. I wanted to see this from both sides, so I interviewed three tenants and three landlords across five rental markets: Ireland, Italy, New Zealand, South Korea and the US. The pattern was clear. Each side saw the other as a potential risk, and current platforms, which work like passive bulletin boards, left the whole burden of checking on the users."],
          inner=carousel(["826ea371", "385ffcf5", "f1403c85"], "Problem discovery")),
    split("SYNTHESIS & STRATEGY", "Four barriers, one framework", ["I coded the interviews line by line into thirteen codes, then clustered them through affinity mapping into four trust barriers that both sides shared: unverifiable signals, unpredictable communication, fragmented information, and no consequences for past behaviour. Each barrier became one layer of the 4-Layer Trust Framework: Verification, Predictability, Transparency and Accountability."],
          inner=carousel(["17180d99", "e1420db6", "72c21ff5", "97dade98"], "Synthesis")),
    split("LOGIC & CONCEPT", "Deciding who carries the weight of trust", ["The layers are stacked by who guarantees them. Verification (ID, credit and property-registry checks) and Predictability (system-measured response time) sit at the base. The platform generates them, so they cannot be faked. Transparency is shared: the platform enforces structured listing fields, while users write their own bio and micro-story. Accountability, built on mutual written reviews, depends entirely on users taking part. This split showed where design can remove doubt outright and where it can only motivate. Visually, neutral base tones signal reliability, and warm accents keep the human side in view."],
          inner=carousel(["4cb19407", "bdca8734", "fc3a60e4"], "Concept")),
    split("NARRATIVE & CRITIQUE", "Trust for whom, and at whose cost?", ["A scenario with two personas, Joy, a tenant new to the city, and Kate, a landlord, shows the four layers building on each other in a single interaction. Then I turned the framework on itself. The same ID and credit checks that reassure some users shut out migrants, students and freelancers without a formal record. Writing a good bio rewards language fluency. And a landlord's profile may really be written by an agent. Designing trust is also deciding who gets left out, and I treated that as a design question, not a footnote."],
          inner=carousel(["f05dc66a", "44986b97"], "Narrative")),
    split("FINAL IMPLEMENTATION", "A prototype tested with the people it came from", ["The high-fidelity prototype puts each layer on screen: verification badges, average response time, structured listings with landlord micro-stories, and mutual reviews. In a second round of interviews, I walked the same six participants through it, and each layer matched the trust need they had described. The research is written up as a paper, \"Designing Trust, Drawing Divides,\" now submitted to ServDes 2027."],
          inner=carousel(["9934fe69", "e74353cd", "b08024a5", "c1102ad2", "4d8de182", "a5e234cb", "9f3f01fb"], "Prototype")),
    LIGHTBOX,
    pager("bok", "ponte"),
]
page("trustlease", "Trust Lease: Trust-Based Rental Platform | Jiin Lee",
     "MSc project: a trust framework and app design that reduces risk and anxiety in peer-to-peer rentals.", "\n".join(tl), "work", extra_js=True)

# ================= MINIKO (placeholder, see note) =================
mk = """<section class="guest"><h1>MINIKO</h1>
<p>This case study is shared on request while the store is in pre-launch.</p>
<p><a href="mailto:jiin9442@gmail.com?subject=MINIKO%20case%20study">Email me for access</a></p></section>"""
page("miniko", "MINIKO | Jiin Lee", "Brand identity and e-commerce for a Korean culture store in Italy.", mk, "work")

# 404
page("404-tmp", "Page not found | Jiin Lee", DESC_HOME, '<section class="guest"><h1>404</h1><p>This page doesn’t exist. <a href="/">Back to work</a></p></section>', None)
os.replace(os.path.join(ROOT, "404-tmp", "index.html"), os.path.join(ROOT, "404.html")); os.rmdir(os.path.join(ROOT, "404-tmp"))
print("built")
