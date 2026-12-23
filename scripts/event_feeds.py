#!/usr/bin/env python3
"""
Feed-based candidate finder for free live ONLINE events (queued for Mr Eric's approval in
review.html -- nothing here ever touches the live site directly).

Adapters (all read open, key-less, machine-readable feeds listed in scripts/event_sources.json):
  localist  - university calendars on the Localist platform: /api/2/events, has a real
              "experience: virtual|hybrid|inperson" flag.
  tribe     - WordPress "The Events Calendar" REST API: /wp-json/tribe/events/v1/events
  ics       - plain iCalendar feeds (.ics)
  jsonld    - listing page crawl, reading schema.org Event JSON-LD (same idea as discover_events.py)

Every candidate must pass: in the date window, online (flag or explicit online/virtual/webinar/
livestream wording), not explicitly paid, not clearly staff/alumni/grad-only, and not matching
the topic blocklist (Mr Eric's content rules are conservative: he reviews each one anyway, so the
filter errs on blocking). Times are normalised to UTC ("2:30 PM UTC") so review.html can show
Tashkent time.

Run directly for a dry run:  python3 scripts/event_feeds.py   (prints per-source yield, writes nothing)
"""
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin, urlparse

import requests

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept-Language": "en"}
SOURCES_PATH = "scripts/event_sources.json"
WINDOW_DAYS = 90

ONLINE_RE = re.compile(r"\b(online|virtual(?:ly)?|webinar|live ?stream(?:ed)?|livestream|zoom|youtube live|remote|web ?cast|streamed live)\b", re.I)
INPERSON_ONLY_RE = re.compile(r"\b(in[- ]person only|on[- ]campus only|in person event)\b", re.I)
PAID_RE = re.compile(r"(\$|£|€)\s?\d|\b(tickets? (?:are|from)|ticket price|paid|fee of|registration fee|cost:?\s*\d)", re.I)
FREE_RE = re.compile(r"\bfree\b|no cost|no charge|complimentary", re.I)
INTERNAL_RE = re.compile(r"\b(faculty|staff|alumni|employees?|postdocs?|graduate students? only|phd students?|affiliates?|members only|"
                         r"department(?:al)? (?:seminar|meeting|colloquium)|thesis defen[cs]e|dissertation|job talk|office hours|"
                         r"orientation|info(?:rmation)? session for (?:admitted|prospective)|reunion)\b", re.I)
# Conservative topic blocklist: politics, religion, sexuality/gender identity, alcohol/drugs/gambling,
# violence/war/crime, dating, health/medical-adult, finance-for-adults.
BLOCK_RE = re.compile(
    r"\b(politic\w*|election\w*|campaign\b|partisan|democrat\w*|republican\w*|trump|biden|congress\w*|senat(?:e|or)\b|"
    r"immigration|abortion|gun\b|guns\b|firearm\w*|police|military|army|navy|combat|terror\w*|genocide|"
    r"religio\w*|church|christian\w*|muslim\w*|islam\w*|jewish|judaism|hindu\w*|buddhis\w*|prayer|worship|bible|quran|"
    r"lgbt\w*|queer|transgender|gender identity|sexual\w*|sex\b|dating|erotic\w*|"
    r"alcohol|beer|wine|whisk(?:e)?y|cocktail\w*|cannabis|marijuana|drug\w*|opioid\w*|gambl\w*|casino|betting|"
    r"cancer|dementia|alzheimer\w*|caregiv\w*|aging|menopause|pregnan\w*|fertility|surgery|therapy|mental health|suicide|"
    r"crypto\w*|bitcoin|invest(?:ing|ment)\w*|mortgage|retirement|taxes|"
    r"israel|palestin\w*|gaza|ukraine|russia\w*|china\b|taiwan|iran\b|kashmir|"
    r"racism|racial|slavery|colonial\w*|reparations|protest\w*|activis\w*|union\b)\b", re.I)

# Audience fit: Mr Eric's students are Grade 10-11 in Tashkent. University calendars are full of
# admin dates, grad-school info sessions and researcher training -- reject those by title/description.
NEG_AUDIENCE_RE = re.compile(
    r"\b(deadline|info(?:rmation)? session|application\w*|apply|masterclass|enrol\w*|registration|closure|holiday|housing|conferral|add/drop|"
    r"mba|m\.?eng|master'?s|graduate|phd|postgrad\w*|degree|thesis|faculty|researchers?|iap\b|data bites|data management|reproducible|"
    r"open access|publication|publish\w*|author rights|repository|citation|compliance|intellectual property|\bip\b|funder|funding|grants?|"
    r"mindful\w*|meditat\w*|sleep|glucose|eating|habit\w*|craving\w*|glp|eye care|lactation|wellness|self-worth|resume|internship|"
    r"career fair|job search|networking|startup|founder|enterprise|perusall|office hours|drop-in|advising|support group|class meets|no classes|"
    r"healthy|physical activity|parenting|workplace|neurodivers\w*|resolution\w*|future self|online student|label|harassment|behaviou?r|goal\w*|"
    r"leadership|productivity|budget\w*|social impact|bonds|standards for engineers|yelling|vision board|cybersecurity|equine|veterinar\w*|hangover|"
    r"quarter|semester|term begins|first day|last day|commencement|graduation|alumni|continuing education|certificate)\b", re.I)
EVENT_TYPE_RE = re.compile(r"\b(lecture|talk|seminar|webinar|live ?stream\w*|livestream|panel|conversation|q ?& ?a|colloquium|symposium|"
                           r"lunch ?& ?learn|public|discussion|tour|class|course|workshop|show|screening|reading|recital|concert|launch|coverage|"
                           r"competition|contest|olympiad|hackathon|open day|astro live|night sky|stargaz\w*)\b", re.I)
TEEN_CAREERS_RE = re.compile(r"\b(open day|undergraduate|high school|school students?|summer school|olympiad|competition|contest|essay|scholarship)\b", re.I)

CATEGORY_RULES = [
    ("space", r"astro\w*|space|nasa|planet\w*|moon|lunar|telescope|cosmos|cosmolog\w*|galax\w*|rocket|satellite|mars\b|solar system|eclipse|exoplanet|orbit"),
    ("science", r"physic\w*|chemi\w*|biolog\w*|ecolog\w*|climate|ocean\w*|geolog\w*|volcan\w*|earth science|neuro\w*|genetic\w*|quantum|energy|science|laborator\w*|species|wildlife|marine"),
    ("technology", r"comput\w*|software|programm\w*|coding|ai\b|artificial intelligence|machine learning|robot\w*|data science|cyber\w*|engineer\w*|technolog\w*|hackathon"),
    ("math", r"mathemat\w*|math\b|maths|geometr\w*|algebra|statistics|puzzle"),
    ("history", r"histor\w*|archaeolog\w*|ancient|medieval|museum|civili[sz]ation|heritage|dynasty|empire"),
    ("art", r"\bart\b|artist\w*|paint\w*|sculpt\w*|design|architect\w*|photograph\w*|gallery|drawing"),
    ("literature", r"literat\w*|poet\w*|novel\w*|shakespeare|writer\w*|writing|book\w*|author\w*|storytelling"),
    ("music", r"music\w*|orchestra|opera|piano|violin|compos\w*|concert"),
    ("language", r"language\w*|linguistic\w*|english|french|spanish|german|translation|grammar"),
    ("careers", r"career\w*|university|college|admission\w*|scholarship\w*|open day|study abroad|competition|olympiad|essay"),
]


def log(msg):
    print(f"[event-feeds] {msg}", flush=True)


def get(url, **kw):
    r = requests.get(url, headers=UA, timeout=kw.pop("timeout", 25), **kw)
    r.raise_for_status()
    return r


def strip_html(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def to_utc(dt_str):
    """ISO-ish string -> aware datetime in UTC, or None. Naive times are returned as naive-marked via ValueError."""
    if not dt_str:
        return None
    s = str(dt_str).strip().replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        try:
            d = datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            try:
                d = datetime.strptime(s[:10], "%Y-%m-%d")
            except ValueError:
                return None
    if d.tzinfo is None:
        return None  # unknown zone -> caller keeps the date but no time
    return d.astimezone(timezone.utc)


def category_for(text):
    t = text.lower()
    for name, pat in CATEGORY_RULES:
        if re.search(pat, t):
            return name
    return "learning"


def clean_title(t):
    return re.sub(r"\s+", " ", html.unescape(t or "")).strip()[:200]


def make_candidate(title, org, desc, start, url, source, text_extra="", online_flag=None, free_flag=None, tz_naive_date=None):
    """Applies every filter. Returns a candidate dict or None. `start` is an aware datetime or None."""
    title = clean_title(title)
    desc = strip_html(desc)
    blob = f"{title} {desc} {text_extra}"
    if not title or not url:
        return None
    if BLOCK_RE.search(blob) or INTERNAL_RE.search(blob):
        return None
    if NEG_AUDIENCE_RE.search(f"{title} {desc[:300]}"):
        return None
    cat = category_for(blob)
    if cat == "learning" or not EVENT_TYPE_RE.search(blob):
        return None
    if cat == "careers" and not TEEN_CAREERS_RE.search(blob):
        return None
    if online_flag is False:
        return None
    if online_flag is None and not ONLINE_RE.search(blob):
        return None
    if online_flag is None and INPERSON_ONLY_RE.search(blob):
        return None
    if free_flag is False:
        return None
    if free_flag is None and PAID_RE.search(blob) and not FREE_RE.search(blob):
        return None
    if start is not None:
        start_date = start.strftime("%Y-%m-%d")
        h = start.hour % 12 or 12
        time_text = f"{h}:{start.minute:02d} {'AM' if start.hour < 12 else 'PM'} UTC"
    elif tz_naive_date:
        start_date, time_text = tz_naive_date, ""
    else:
        return None
    note = "" if (free_flag or FREE_RE.search(blob)) else " (Cost not stated by the source - check before approving.)"
    return {
        "title": title,
        "org": (org or "")[:120],
        "description": (desc[:420] + note).strip(),
        "start_date": start_date,
        "time_text": time_text,
        "category": cat,
        "url": url,
        "source": source,
    }


# ---------------- adapters ----------------

def adapter_localist(src, now, end):
    base = src["url"].rstrip("/")
    out = []
    for page in range(1, 6):
        r = get(f"{base}/api/2/events", params={"pp": 100, "page": page, "days": WINDOW_DAYS, "distinct": "true"})
        data = r.json()
        for item in data.get("events", []):
            e = item.get("event", item)
            exp = (e.get("experience") or "").lower()
            if exp != "virtual":
                continue
            inst = (e.get("event_instances") or [{}])[0].get("event_instance", {})
            start = to_utc(inst.get("start") or e.get("first_date"))
            free = e.get("free")
            cost = (e.get("ticket_cost") or "").strip()
            free_flag = True if (free is True or cost.lower() in ("free", "no cost")) else (False if cost and PAID_RE.search(cost) else None)
            c = make_candidate(e.get("title"), src.get("org") or e.get("location_name"), e.get("description_text") or e.get("description"),
                               start, e.get("localist_url") or e.get("url"), f"{src['name']} (Localist feed)",
                               text_extra=" ".join(f.get("name", "") for f in (e.get("filters", {}).get("event_audience") or [])) if isinstance(e.get("filters"), dict) else "",
                               online_flag=True, free_flag=free_flag,
                               tz_naive_date=(inst.get("start") or e.get("first_date") or "")[:10] or None)
            if c:
                out.append(c)
        if page >= (data.get("page", {}).get("total", 1) or 1):
            break
    return out


def adapter_tribe(src, now, end):
    base = src["url"].rstrip("/")
    out = []
    page = 1
    while page <= 5:
        r = get(f"{base}/wp-json/tribe/events/v1/events", params={
            "per_page": 50, "page": page, "start_date": now.strftime("%Y-%m-%d"), "end_date": end.strftime("%Y-%m-%d")})
        data = r.json()
        for e in data.get("events", []):
            venue = e.get("venue") or {}
            venue_name = (venue.get("venue") if isinstance(venue, dict) else "") or ""
            cost = (e.get("cost") or "").strip()
            tz = e.get("timezone")
            start = to_utc(e.get("utc_start_date", "").replace(" ", "T") + "+00:00") if e.get("utc_start_date") else None
            free_flag = True if cost.lower() in ("free", "0", "$0") else (False if cost and PAID_RE.search(cost) else None)
            c = make_candidate(e.get("title"), src.get("org"), e.get("description"), start, e.get("url"),
                               f"{src['name']} (events calendar feed)", text_extra=venue_name, free_flag=free_flag,
                               tz_naive_date=(e.get("start_date") or "")[:10] or None)
            if c:
                out.append(c)
        if not data.get("next_rest_url"):
            break
        page += 1
    return out


def _ics_unfold(text):
    return re.sub(r"\r?\n[ \t]", "", text)


def _ics_dt(val):
    v = val.strip()
    m = re.match(r"(\d{4})(\d{2})(\d{2})(?:T(\d{2})(\d{2})(\d{2})(Z?))?", v)
    if not m:
        return None, None
    y, mo, d, hh, mm, ss, z = m.groups()
    if hh is None:
        return None, f"{y}-{mo}-{d}"
    dt = datetime(int(y), int(mo), int(d), int(hh), int(mm), int(ss))
    if z:
        return dt.replace(tzinfo=timezone.utc), f"{y}-{mo}-{d}"
    return None, f"{y}-{mo}-{d}"


def adapter_ics(src, now, end):
    text = _ics_unfold(get(src["url"]).text)
    out = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.S):
        def field(name):
            m = re.search(rf"^{name}(?:;[^:\r\n]*)?:(.*)$", block, re.M)
            return m.group(1).strip().replace("\\n", " ").replace("\\,", ",").replace("\\;", ";") if m else ""
        start_raw = re.search(r"^DTSTART(?:;[^:\r\n]*)?:(.*)$", block, re.M)
        start, date_only = _ics_dt(start_raw.group(1)) if start_raw else (None, None)
        if not date_only:
            continue
        d = datetime.strptime(date_only, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        if not (now.date() <= d.date() <= end.date()):
            continue
        c = make_candidate(field("SUMMARY"), src.get("org"), field("DESCRIPTION"), start, field("URL") or src.get("page") or src["url"],
                           f"{src['name']} (calendar feed)", text_extra=field("LOCATION"), tz_naive_date=date_only)
        if c:
            out.append(c)
    return out


def _jsonld_events(page):
    out = []
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S | re.I):
        try:
            d = json.loads(html.unescape(m.group(1)).strip())
        except Exception:
            continue
        st = [d]
        while st:
            x = st.pop()
            if isinstance(x, list):
                st += x
            elif isinstance(x, dict):
                t = x.get("@type")
                ts = t if isinstance(t, list) else [t]
                if any(isinstance(a, str) and a.endswith("Event") for a in ts):
                    out.append(x)
                for v in x.values():
                    if isinstance(v, (list, dict)):
                        st.append(v)
    return out


def adapter_jsonld(src, now, end):
    page_url = src["url"]
    page = get(page_url).text
    pages = [(page_url, page)]
    host = urlparse(page_url).netloc
    link_re = re.compile(src.get("link_regex") or r"event|webinar|lecture|whats-on|online|livestream|calendar|talk", re.I)
    links = []
    for m in re.finditer(r'href="([^"#]+)"', page):
        u = urljoin(page_url, html.unescape(m.group(1)))
        p = urlparse(u)
        if p.netloc == host and link_re.search(p.path) and not re.search(r"\.(jpg|png|pdf|css|js|ics)$", p.path) and u not in links and u != page_url:
            links.append(u)
    for u in links[: src.get("max_links", 40)]:
        try:
            pages.append((u, get(u, timeout=20).text))
        except Exception:
            pass
    out, seen = [], set()
    for u, pg in pages:
        for ev in _jsonld_events(pg):
            name = ev.get("name")
            if (name, ev.get("startDate")) in seen:
                continue
            seen.add((name, ev.get("startDate")))
            mode = str(ev.get("eventAttendanceMode") or "")
            loc = ev.get("location")
            loc_s = json.dumps(loc)[:300] if loc else ""
            online_flag = True if ("Online" in mode and "Mixed" not in mode) or "VirtualLocation" in loc_s else None
            off = ev.get("offers")
            if isinstance(off, list):
                off = off[0] if off else {}
            price = (off or {}).get("price") if isinstance(off, dict) else None
            free_flag = True if str(price) in ("0", "0.0", "0.00", "free", "Free") else (False if price not in (None, "") else None)
            start = to_utc(ev.get("startDate"))
            tz_date = str(ev.get("startDate") or "")[:10] or None
            if start is None and tz_date:
                d = datetime.strptime(tz_date, "%Y-%m-%d").replace(tzinfo=timezone.utc) if re.match(r"\d{4}-\d{2}-\d{2}$", tz_date) else None
            else:
                d = start
            if d is None or not (now.date() <= d.date() <= end.date()):
                continue
            org = ev.get("organizer")
            org = org[0] if isinstance(org, list) and org else org
            c = make_candidate(name, src.get("org") or (org.get("name") if isinstance(org, dict) else ""), ev.get("description"), start,
                               ev.get("url") or u, f"{src['name']} (event pages)", text_extra=loc_s, online_flag=online_flag,
                               free_flag=free_flag, tz_naive_date=tz_date)
            if c:
                out.append(c)
    return out


ADAPTERS = {"localist": adapter_localist, "tribe": adapter_tribe, "ics": adapter_ics, "jsonld": adapter_jsonld}


def fetch_feed_candidates(verbose=True):
    sources = json.load(open(SOURCES_PATH, encoding="utf-8"))
    now = datetime.now(timezone.utc)
    end = now + timedelta(days=WINDOW_DAYS)
    all_c, report = [], []

    def run(src):
        fn = ADAPTERS.get(src["type"])
        try:
            return src, fn(src, now, end), "ok"
        except Exception as e:
            return src, [], f"ERR {type(e).__name__} {str(e)[:70]}"

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(run, sources))
    seen_urls, stems = set(), {}
    for src, res, st in results:
        kept = 0
        for c in res:
            stem = re.sub(r"[\d\W_]+", " ", c["title"].lower()).strip()[:40]
            if c["url"] in seen_urls or stems.get(stem, 0) >= 2:
                continue  # same event twice, or the 3rd+ instance of a repeating series
            if kept >= src.get("max_per_run", 15):
                continue
            seen_urls.add(c["url"])
            stems[stem] = stems.get(stem, 0) + 1
            all_c.append(c)
            kept += 1
        report.append((kept, st, src["name"]))
    if verbose:
        for n, st, name in report:
            log(f"{n:3d}  {st:<60} {name}")
        log(f"feeds: {len(all_c)} candidate(s) from {len(sources)} source(s), {sum(1 for r in report if r[1] == 'ok')} responding")
    return all_c


if __name__ == "__main__":
    cands = fetch_feed_candidates()
    for c in sorted(cands, key=lambda c: c["start_date"])[:int(sys.argv[1]) if len(sys.argv) > 1 else 60]:
        print(f"{c['start_date']} {c['time_text']:<12} [{c['category']}] {c['title'][:70]} | {c['org'][:30]} | {c['url'][:70]}")
