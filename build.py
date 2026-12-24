#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the GARVEE 7-stage clearing guide + full product catalog."""
import base64
import html
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "index.html"
PRODUCTS_OUT = HERE / "products.html"
TEMPLATE = HERE / "template.html"
TEMPLATE_PRODUCTS = HERE / "template-products.html"
TEMPLATE_LOOP = HERE / "template-loop.html"
LOOP_OUT = HERE / "guide-loop.html"
CONTENT = HERE / "content"
FONTS = HERE / "assets" / "fonts"
CHECKED = "December 15, 2026"

CATALOG_DOC = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
CATALOG = CATALOG_DOC["products"]
assert len(CATALOG) == 169, len(CATALOG)
N_PRODUCTS = len(CATALOG)
STAGE_TOTALS = Counter(p["stage"] for p in CATALOG.values())
FAMILY_COUNTS = Counter(p["family"] for p in CATALOG.values())
N_FAMILIES = len(FAMILY_COUNTS)


def esc(value):
    return html.escape(str(value), quote=True)


def usd(cents):
    return "$" + "{:,.2f}".format(cents / 100)


def data_uri(path):
    return "data:image/webp;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


ALERT_LABEL = {"safety": "Safety note", "rules": "Local rules"}

# Consumer-readable picks. (code, display name, why it is here, spec line)
STAGES = [
    {
        "slug": "prep", "num": "01", "name": "Prepare & fit",
        "lede": "Your machine chooses the attachment. Measure the bucket, then check the hitch, the rated load and what your loader can really lift.",
        "checks": [
            "Measure the bucket's inside width.",
            "Check hitch type, hydraulics and rated lift.",
            "Confirm cutting-edge thickness before a tooth bar.",
        ],
        "picksLabel": "Fit and protection picks",
        "picks": [
            ("PPG_33GFGFNF", "43″ Clamp-On Pallet Forks, 2,000 lb", "18–24″ fork spread · 43″ long", "2,000 lb · 43″ length · 18–24″ spread"),
            ("PPG_33GF4Q7T", "60″ Clamp-On Pallet Forks, 2,000 lb", "24.5–40.5″ fork spread · 60″ long", "2,000 lb · 60″ length · 24.5–40.5″ spread"),
            ("PHO_132NA5B5", "48″ Skid Steer Pallet Fork Frame", "For quick-tach loaders", "4,000 lb · 48″ forks · quick tach"),
            ("PHO_0XQCGLKF", "Tractor Bucket Protector, 2-Pack", "Guard the bucket edge", "3/8″ steel · fits edges up to 3″"),
        ],
        "alerts": [
            {"kind": "safety", "title": "Rated load is a limit, not a target.", "text": "Never lift more than the lower of your loader's capacity and the attachment's rated load. Keep people clear of a raised bucket or load, and follow your operator's manual."},
        ],
    },
    {
        "slug": "prune", "num": "02", "name": "Prune & shape",
        "lede": "Match the reach to the limb: pole saws for high branches, hedge trimmers for the line, hand tools for close cuts. Stay clear of power lines and cut outside the branch collar.",
        "checks": [
            "Power lines? Call the utility first.",
            "Cut outside the branch collar.",
            "Chip, burn where allowed, or haul.",
        ],
        "picksLabel": "Cut high · trim wide · finish clean",
        "picks": [
            ("PPG_348QGGLV", "52cc Gas Pole Saw", "Reach high limbs from the ground", "52cc · 12″ bar · up to 16 ft reach"),
            ("PPG_34EU7HCM", "Gas Hedge Trimmer, 43cc Multi-Tool", "Hedge trimmer with pole-saw attachment", "43cc · hedge trimmer + pole-saw tool"),
            ("PPG_34FXAW35", "Heavy-Duty Pruning Shears, 2-Pack", "Clean cuts at the branch collar", "8″ bypass pruners · set of 2"),
            ("PPG_345LAOSQ", "20″ 52cc Gas Chainsaw", "After the limb is on the ground", "52cc · 20″ bar · 3.0 HP"),
            ("PLS_3387XU9G", "Mini Chainsaw, 6″/8″ Cordless", "Cordless for small branches", "21V · 6″ and 8″ bars · 2 batteries"),
        ],
        "alerts": [
            {"kind": "safety", "title": "Overhead lines: stop.", "text": "If a branch is touching or close to a power line, call the utility. Do not use a ladder or lift near lines."},
            {"kind": "rules", "title": "Check tree rules before you cut.", "text": "Cities, HOAs and conservation rules can limit tree removal. Confirm what applies to you before cutting."},
        ],
    },
    {
        "slug": "clear", "num": "03", "name": "Clear & haul",
        "lede": "Loose branches want clamp-on debris forks. Dense piles and roots want a root grapple. Match the tool to the pile—and to your bucket.",
        "checks": [
            "Loose brush → clamp-on debris forks",
            "Piles or roots → root grapple",
            "Check gate width and turning room",
        ],
        "picksLabel": "Match the tool to the pile",
        "picks": [
            ("PAU_0HLGU4QH", "42″ Clamp-On Debris Forks", "Loose brush · confirm bucket fit", "2,500 lb · 5 tines"),
            ("PPG_33GFPE2J", "58″ Clamp-On Debris Forks", "58″ attachment · confirm bucket fit", "4,000 lb · 6 tines · anti-slip pads"),
            ("PHO_155TBLQL", "48″ Economy Root Grapple", "Dense piles and root balls", "3/8″ steel frame · quick tach"),
        ],
        "alerts": [
            {"kind": "safety", "title": "Keep the swing zone clear.", "text": "Anyone on the ground should stay outside the loader's turning and lifting zone. Never carry people in the bucket, and stay within the rated load."},
        ],
    },
    {
        "slug": "stumps", "num": "04", "name": "Stumps & grading",
        "lede": "After the stump is out, make the ground usable again. Loosen it, level it, and finish the surface you want to mow or drive on.",
        "checks": [
            "Tooth bar: match cutting-edge thickness.",
            "Blade: check hitch class.",
            "Harrow: finish gravel or soil.",
        ],
        "picksLabel": "After the stump, grade it back",
        "picks": [
            ("PHO_15L8ZVW9", "48″ Bucket Tooth Bar", "Digging · 48″ buckets", "4,560 lb · fits cutting edges ≤ 1/2″"),
            ("PHO_15L82IMF", "72″ Heavy-Duty Bucket Tooth Bar", "Check bucket fit with GARVEE", "72″ model · confirm fit with GARVEE"),
            ("PHO_119VZ8VK", "52″ Rear Grading Blade", "Level and crown a drive", "Cat 0 / Cat 1 · 3-point hitch"),
            ("PHO_15EYKU5K", "4 ft Drag Harrow", "Finish gravel or soil", "4 ft wide · surface grading"),
        ],
        "alerts": [
            {"kind": "rules", "title": "Call 811 before you dig.", "text": "Buried power, gas, water and communications lines are not always visible. In the US, call 811 before digging and wait for locates."},
            {"kind": "rules", "title": "Burning? Ask first.", "text": "Brush burning can need a permit and can be banned during fire season. Check with your local fire department before burning."},
        ],
    },
    {
        "slug": "logs", "num": "05", "name": "Logs & milling",
        "lede": "Roll it, lift it, or hold it for the cut. Choose by the log's diameter and what you want to do next.",
        "checks": [
            "Lifting tongs: check static and dynamic rating.",
            "Match tool size to log diameter.",
            "Rail guide: match length to the log.",
        ],
        "picksLabel": "Move, roll, hold, mill",
        "picks": [
            ("PHO_0ZJ3Q0XK", "28″ 4-Claw Log Lifting Tongs", "Lift and drag logs", "5,500 lb static / 4,409 lb dynamic · 32″ opening"),
            ("PHO_0ZJ3HK1R", "36″ 4-Claw Log Lifting Tongs", "Larger opening", "5,500 lb static / 4,409 lb dynamic · 36″ opening"),
            ("PHO_0ZJ84PP4", "60″ Steel Cant Hook", "Roll logs into position", "60″ handle · confirm head design"),
            ("PPG_35U7SY4E", "46″ Timberjack Log Lifter", "Hold a log for cutting: up to 19″ dia", "46″ handle · logs up to 19″ dia"),
            ("PHO_12AI01SC", "9 ft Rail Mill Guide System", "Mill lumber from logs", "9 ft rail · 3 crossbar kits"),
        ],
        "alerts": [
            {"kind": "safety", "title": "Watch the rolling path.", "text": "Keep people clear while moving or rolling a log. Never stand downslope of a log that could roll."},
            {"kind": "safety", "title": "Stop on tensioned timber.", "text": "A log that is suspended, wedged or under tension can spring free. Stop and call an experienced sawyer."},
            {"kind": "safety", "title": "Saw with protection.", "text": "Wear chainsaw chaps, eye and hearing protection, and cut with the log supported off the ground."},
        ],
    },
    {
        "slug": "split", "num": "06", "name": "Split & store",
        "lede": "Match the splitter to the wood—length and diameter, not tonnage alone. Then stack it off the ground and keep it dry.",
        "checks": [
            "12-ton max log: 18.7″ or 18″ long, 8″ dia.",
            "Stack off the ground; cover the top.",
            "Move firewood with pallet forks.",
        ],
        "picksLabel": "Split it, move it, stack it",
        "picks": [
            ("PHO_33VU45B3", "12-Ton Manual Log Splitter", "Basic 12-ton, two-speed", "12 ton · up to 18.7″ L × 8″ dia"),
            ("PHO_33VUEB66", "12-Ton Log Splitter, Spring Return", "Spring-return ram", "12 ton · up to 18.7″ L × 8″ dia"),
            ("PTH_33PCIC5K", "12-Ton Log Splitter with Log Cradle", "Built-in log cradle", "12 ton · up to 18″ L × 8″ dia"),
            ("PTH_33PCZPEJ", "12-Ton Splitter, Cradle + Spring Return", "Cradle plus spring return", "12 ton · up to 18″ L × 8″ dia"),
        ],
        "alerts": [
            {"kind": "safety", "title": "Clear a jam—safely.", "text": "Stop the splitter, switch it off or disconnect power, and follow the manual. Never reach into the wedge zone; keep helpers and pets back."},
            {"kind": "safety", "title": "Protect eyes and feet.", "text": "Wear eye and foot protection whenever you're at the splitter, and keep the area around the beam clear."},
        ],
    },
    {
        "slug": "care", "num": "07", "name": "Season-end care",
        "lede": "No new tool needed here. A little end-of-season care makes next year easier.",
        "checks": [
            "Clean and dry pins, wedges and edges.",
            "Check hoses, seals and hydraulic lines.",
            "Store under cover, out of standing water.",
        ],
        "picksLabel": "",
        "picks": [],
        "noPicks": {
            "title": "No purchase needed at this stage.",
            "copy": "Clean it, dry it and store it. Then come back to Stage 01 when the next job starts.",
            "label": "Back to Stage 01",
            "stage": "prep",
        },
        "alerts": [
            {"kind": "safety", "title": "Lock it out before you check it.", "text": "Stop and disconnect power, or remove the engine key, before reaching near the wedge, hoses or pins. Follow the owner's manual for service."},
            {"kind": "rules", "title": "Dispose of oil and filters properly.", "text": "Used oil, fuel and hydraulic fluid should go to an approved collection point or household hazardous waste site. Check local rules."},
        ],
    },
]

for stage in STAGES:
    for code, *_ in stage["picks"]:
        assert code in CATALOG, code
    for alert in stage.get("alerts", []):
        assert alert["kind"] in ALERT_LABEL

STAGE_BY_SLUG = {s["slug"]: s for s in STAGES}
STAGE_NUM = {s["slug"]: s["num"] for s in STAGES}
STAGE_NAME = {s["slug"]: s["name"] for s in STAGES}


# ---- 2.7 condition-first fit chooser: click a job, narrow the SKU picks ----
STAGE_FIT = {
    "prep": [
        {"id": "lift", "label": "Lift pallets & bales", "codes": ["PPG_33GFGFNF", "PPG_33GF4Q7T"],
         "note": "Both clamp-on sets are rated 2,000 lb. Match the fork spread: 18–24″ on the 43″ set, 24.5–40.5″ on the 60″ set. The 60″ also adds 17″ of length for $23 more."},
        {"id": "quick", "label": "Use a quick-attach loader", "codes": ["PHO_132NA5B5"],
         "note": "48″ skid-steer quick-tach fork frame, rated 4,000 lb."},
        {"id": "edge", "label": "Protect the bucket edge", "codes": ["PHO_0XQCGLKF"],
         "note": "3/8″ steel bucket protectors; fit cutting edges up to 3″."},
    ],
    "prune": [
        {"id": "high", "label": "Reach a high limb", "codes": ["PPG_348QGGLV"],
         "note": "52cc pole saw, 12″ bar, 7–9.5 ft pole; GARVEE lists up to 16 ft working reach from the ground. Never work near power lines."},
        {"id": "hedge", "label": "Trim a hedge line", "codes": ["PPG_34EU7HCM"],
         "note": "43cc 2-cycle multi-tool with a hedge-trimmer head and pole-saw attachment."},
        {"id": "hand", "label": "Make clean hand cuts", "codes": ["PPG_34FXAW35"],
         "note": "8″ bypass pruning shears, set of two. Cut just outside the branch collar."},
        {"id": "cutup", "label": "Cut branches into lengths", "codes": ["PPG_345LAOSQ", "PLS_3387XU9G"],
         "note": "20″ 52cc gas saw for larger limbs; 6″/8″ cordless saw for small branches. Keep two hands on the saw and clear the kickback zone."},
    ],
    "clear": [
        {"id": "loose", "label": "Loose brush piles", "codes": ["PAU_0HLGU4QH", "PPG_33GFPE2J"],
         "note": "Check bucket fit with GARVEE. The 42″ product title states 42–48″ and the description refers to a 48″ bucket. Confirm the exact 58″ model separately."},
        {"id": "dense", "label": "Dense piles & root balls", "codes": ["PHO_155TBLQL"],
         "note": "48″ Economy Root Grapple is out of stock in the checked data. There is no in-stock root grapple; browse in-stock Clear & haul tools."},
    ],
    "stumps": [
        {"id": "tooth48", "label": "Cut roots in a 48″ bucket", "codes": ["PHO_15L8ZVW9"],
         "note": "48″ bucket tooth bar for cutting edges up to 1/2″; 4,560 lb load."},
        {"id": "tooth72", "label": "Check fit for the 72″ tooth bar", "codes": ["PHO_15L82IMF"],
         "note": "The product title and bucket-width description differ. Confirm inside bucket width and cutting-edge thickness for this model."},
        {"id": "grade", "label": "Grade a gravel drive", "codes": ["PHO_119VZ8VK"],
         "note": "52″ rear grading blade; Category 0 / 1, 3-point hitch."},
        {"id": "finish", "label": "Finish gravel or soil", "codes": ["PHO_15EYKU5K"],
         "note": "4 ft wide drag harrow for surface grading."},
    ],
    "logs": [
        {"id": "drag", "label": "Lift & drag logs", "codes": ["PHO_0ZJ3Q0XK", "PHO_0ZJ3HK1R"],
         "note": "4-claw tongs, 28″ or 36″ opening; 5,500 lb static / 4,409 lb dynamic capacity."},
        {"id": "roll", "label": "Roll a log into position", "codes": ["PHO_0ZJ84PP4"],
         "note": "60″ steel cant hook with adjustable hook for rolling logs."},
        {"id": "hold", "label": "Hold a log for cutting", "codes": ["PPG_35U7SY4E"],
         "note": "46″ Timberjack log lifter; GARVEE lists logs up to 19″ diameter."},
        {"id": "mill", "label": "Mill logs into lumber", "codes": ["PHO_12AI01SC"],
         "note": "9 ft rail mill guide system is out of stock in the checked data. Browse in-stock Logs & milling tools."},
    ],
    "split": [
        {"id": "basic", "label": "Lowest price, basic split", "codes": ["PHO_33VU45B3"],
         "note": "12-ton two-speed manual; up to 18.7″ long × 8″ diameter."},
        {"id": "spring", "label": "Spring-return ram", "codes": ["PHO_33VUEB66"],
         "note": "Spring-return ram; up to 18.7″ long × 8″ diameter."},
        {"id": "cradle", "label": "Cradle keeps rounds on the beam", "codes": ["PTH_33PCIC5K"],
         "note": "Built-in log cradle; max 18″ long × 8″ diameter."},
        {"id": "both", "label": "Cradle + spring return", "codes": ["PTH_33PCZPEJ"],
         "note": "Built-in log cradle and spring-return ram; max 18″ long × 8″ diameter."},
    ],
}
FIT_BY_CODE = {}
for stage in STAGES:
    opts = STAGE_FIT.get(stage["slug"], [])
    pick_codes = {c for c, *_ in stage["picks"]}
    if stage["picks"]:
        assert opts, stage["slug"]
        for opt in opts:
            assert opt["codes"] and set(opt["codes"]) <= pick_codes, (stage["slug"], opt["id"], set(opt["codes"]) - pick_codes)
            for c in opt["codes"]:
                FIT_BY_CODE.setdefault(c, []).append(opt["id"])
        assert {c for o in opts for c in o["codes"]} == pick_codes, stage["slug"]
    else:
        assert not opts, stage["slug"]

STAGE_QUICK_SCENARIO = {"prep": "s05", "prune": "s34", "clear": "s06", "stumps": "s11", "logs": "s17", "split": "s26", "care": "s31"}

STAGE_ZH_TO_SLUG = {
    "准备与适配": "prep", "修剪与整形": "prune", "清理与装运": "clear",
    "起桩与整地": "stumps", "原木搬运与制材": "logs", "劈柴与存放": "split", "季末维护": "care",
}
STAGE_SEQ = ["prep", "prune", "clear", "stumps", "logs", "split", "care"]
_SCENARIO_SOURCE = {x["id"]: x for x in json.loads((HERE / "scenarios_source.json").read_text(encoding="utf-8"))["items"]}
_SCENARIO_COPY = json.loads((CONTENT / "scenario_copy.json").read_text(encoding="utf-8"))
SCENARIOS = []
for _c in _SCENARIO_COPY:
    _b = _SCENARIO_SOURCE[_c["id"]]
    _sc = dict(_c)
    _sc["stage"] = STAGE_ZH_TO_SLUG[_b["stage"]]
    assert _sc["stage"] == _c["stage"], _c["id"]
    _sc["index"] = _b.get("index")
    _sc["skus"] = [x["code"] for x in (_b.get("skus") or [])]
    _sc["supportQuestions"] = _b.get("supportQuestions") or 0
    _sc["supportAnswers"] = _b.get("supportAnswers") or 0
    for _code in _sc["skus"]:
        assert _code in CATALOG, (_c["id"], _code)
    SCENARIOS.append(_sc)
SCENARIOS.sort(key=lambda x: (STAGE_SEQ.index(x["stage"]), x["index"]))
assert len(SCENARIOS) == 38, len(SCENARIOS)
assert len({s["slug"] for s in SCENARIOS}) == 38
SCENARIO_BY_STAGE = {s: [] for s in STAGE_SEQ}
SCENARIO_POS = {}
for _sc in SCENARIOS:
    SCENARIO_BY_STAGE[_sc["stage"]].append(_sc)
for _s in STAGE_SEQ:
    for _i, _sc in enumerate(SCENARIO_BY_STAGE[_s], 1):
        _sc["stagePos"] = _i
        _sc["stageCount"] = len(SCENARIO_BY_STAGE[_s])
        SCENARIO_POS[_sc["id"]] = _i
assert [len(SCENARIO_BY_STAGE[s]) for s in STAGE_SEQ] == [4, 6, 6, 2, 10, 9, 1]
TOP_SCENARIOS = {s: sorted(v, key=lambda x: (-x["supportQuestions"], x["index"]))[:3] for s, v in SCENARIO_BY_STAGE.items()}
SCENARIO_BY_SLUG = {s["slug"]: s for s in SCENARIOS}
SCENARIO_BY_ID = {s["id"]: s for s in SCENARIOS}



# ---- merged field guides: 38 source scenarios -> 12 substantial guides ----
_GROUP_RAW = json.loads((CONTENT / "blog_groups.json").read_text(encoding="utf-8"))
BLOG_GROUPS = []
for _i, _g in enumerate(sorted(_GROUP_RAW, key=lambda x: x["order"]), 1):
    _g = dict(_g)
    _g["order"] = _i
    for _s in _g["stages"]:
        assert _s in STAGE_SEQ, (_g["slug"], _s)
    _g["scenarioObjs"] = [SCENARIO_BY_ID[_s] for _s in _g["scenarios"]]
    for _sc in _g["scenarioObjs"]:
        assert _sc["stage"] in _g["stages"], (_g["slug"], _sc["id"], _sc["stage"])
    _seen = []
    for _sc in _g["scenarioObjs"]:
        for _c in _sc["skus"]:
            if _c not in _seen:
                _seen.append(_c)
    _g["skus"] = _seen
    _g["productCount"] = len(_seen)
    _g["scenarioCount"] = len(_g["scenarioObjs"])
    _g["supportQuestions"] = sum(x["supportQuestions"] for x in _g["scenarioObjs"])
    _g["stage"] = _g["stages"][0]
    _g["stageKicker"] = " · ".join("Stage " + STAGE_BY_SLUG[_s]["num"] + " · " + STAGE_BY_SLUG[_s]["name"] for _s in _g["stages"])
    _g["stageLine"] = " · ".join(STAGE_BY_SLUG[_s]["name"] for _s in _g["stages"])
    _g["linkTitle"] = (_g["title"].split(": ", 1)[1] if ": " in _g["title"] else _g["title"])
    _g["linkTitle"] = _g["linkTitle"][0].upper() + _g["linkTitle"][1:]
    BLOG_GROUPS.append(_g)
assert len(BLOG_GROUPS) == 12, len(BLOG_GROUPS)
_cover = [x for g in BLOG_GROUPS for x in g["scenarios"]]
assert len(_cover) == 38 and len(set(_cover)) == 38, (len(_cover), len(set(_cover)))
assert set(_cover) == {x["id"] for x in SCENARIOS}
assert len({g["slug"] for g in BLOG_GROUPS}) == 12
GUIDES_BY_STAGE = {s: [] for s in STAGE_SEQ}
for _g in BLOG_GROUPS:
    for _s in _g["stages"]:
        GUIDES_BY_STAGE[_s].append(_g)
assert [len(GUIDES_BY_STAGE[s]) for s in STAGE_SEQ] == [1, 2, 2, 1, 3, 3, 1]
GUIDE_BY_SLUG = {g["slug"]: g for g in BLOG_GROUPS}
SCENARIO_GUIDE_SLUG = {sc["id"]: g["slug"] for g in BLOG_GROUPS for sc in g["scenarioObjs"]}
assert set(SCENARIO_GUIDE_SLUG) == set(SCENARIO_BY_ID)


def guide_url(g):
    return "blog/" + g["slug"] + ".html"


def render_stage_scenarios(slug):
    guides = GUIDES_BY_STAGE[slug]
    links = "\n".join(
        '        <li><a href="' + guide_url(g) + '">' + esc(g["linkTitle"]) + '<span aria-hidden="true">↗</span></a></li>'
        for g in guides
    )
    return (
        '<div class="stage-scenarios">'
        '<div class="stage-scenarios-head">'
        '<a class="stage-scenarios-title" href="blog.html?stage=' + slug + '"><span class="mini-label">Field guides</span><span aria-hidden="true">→</span></a>'
        '<span class="stage-scenarios-count">' + str(len(guides)) + ' ' + ('guide' if len(guides) == 1 else 'guides') + '</span></div>'
        '<ul class="guide-links">\n' + links + '\n      </ul>\n'
        '      <a class="stage-scenarios-all" href="blog.html?stage=' + slug + '">All ' + esc(STAGE_NAME[slug]) + ' field guides <span aria-hidden="true">→</span></a>'
        '</div>'
    )


def render_stage_reading(slug):
    sid = STAGE_QUICK_SCENARIO[slug]
    featured_slug = SCENARIO_GUIDE_SLUG[sid]
    question = esc(SCENARIO_BY_ID[sid]["title"])
    links = []
    guides = GUIDES_BY_STAGE[slug]
    for guide in guides:
        href = guide_url(guide)
        label = esc(guide["linkTitle"])
        if guide["slug"] == featured_slug:
            href += "#topic-" + sid
            label += '<small class="guide-question">' + question + '</small>'
        links.append(
            '<li><a href="' + href + '"><span class="guide-link-copy">' + label
            + '</span><span class="guide-link-arrow" aria-hidden="true">↗</span></a></li>'
        )

    if all(guide["slug"] != featured_slug for guide in guides):
        href = guide_url(GUIDE_BY_SLUG[featured_slug]) + "#topic-" + sid
        links.append(
            '<li><a href="' + href + '"><span class="guide-link-copy">' + question
            + '</span><span class="guide-link-arrow" aria-hidden="true">↗</span></a></li>'
        )

    return (
        '<div class="stage-scenarios">'
        '<h4 class="mini-label stage-reading-title">Field guides</h4>'
        '<ul class="guide-links">\n' + "\n".join(links) + '\n</ul>'
        '</div>'
    )


FAQ = [
    [
        "What is the difference between clamp-on debris forks and a root grapple?",
        "Clamp-on debris forks fit onto your existing bucket and work best for loose brush and light debris. A root grapple is a separate attachment for compact piles, roots and bulky material. Check bucket width and mount before choosing."
    ],
    [
        "Will a 12-ton log splitter handle an 18-inch log?",
        "Check length and diameter separately. Check the model. The GARVEE 12-ton two-speed and spring-return models list logs up to 18.7 inches long × 8 inches in diameter; the two log-cradle models list 18 × 8 inches. An 18-inch-diameter round exceeds the limits of the models with published dimensions in this comparison. A model with no published limit remains unconfirmed."
    ],
    [
        "How do I know if a clamp-on attachment fits my bucket?",
        "Compare the attachment's stated range to the inside bucket width, then check cutting-edge thickness and clamp clearance. The 42-inch model PAU_0HLGU4QH lists 42–48-inch buckets in the title and a 48-inch bucket in the description. Confirm your bucket width with GARVEE. Check the exact SKU for any other model. The attachment width alone does not establish which buckets it fits."
    ],
    [
        "What is the difference between static and dynamic capacity on log tongs?",
        "Static capacity is the load a tool can hold in place; dynamic capacity covers moving or dragging the load. GARVEE's 28-inch 4-claw log tongs list 5,500 lb static and 4,409 lb dynamic."
    ],
    [
        "Can I burn brush in my yard?",
        "Not always. Open burning may require a permit and can be banned during fire season or on air-quality alert days. Call your local fire department or environmental agency first. This is general information, not legal advice."
    ],
    [
        "A branch is touching a power line. Can I cut it myself?",
        "No. Stop and call your electric utility. Do not use a ladder, lift, pole or any tool near an overhead line. If a branch has already fallen across a line, stay well back and call the utility or emergency services."
    ],
    [
        "How do I know if a tree is under tension?",
        "Look for a trunk or limb that is bent, leaning into another tree, split, or holding a log. A tensioned tree can move without warning. Keep out of its path and call an experienced sawyer when the load is uncertain."
    ],
    [
        "I'm digging out a stump. Do I need to call 811 first?",
        "Yes. In the US, call 811 before you dig. The service locates buried utility lines; wait for the marks and follow your state's rules before a bucket enters the ground."
    ],
    [
        "Where can I check the rules that apply to my property?",
        "Start with your local fire department and state forestry office for burning, and your utility locator service for digging. The Safety & local rules section links six official starting points: OSHA's Logging eTool, 29 CFR 1910.266, Call 811, EPA Burn Wise, the National Association of State Foresters and Ready.gov: Wildfires. Rules vary by state, county and city and change over time."
    ],
    [
        "Which stage should I start with?",
        "Start with Stage 01 to check your machine, bucket and expected load. Then move through pruning, clearing, stumps, logs, splitting and season-end care. If you're already past clearing, jump to the stage that matches today's job."
    ],
    [
        "Do I need to buy a tool at every stage?",
        "No. Buy for the job you actually repeat. The stage picks now include pruning tools—pole saws, hedge trimmers, pruning shears, loppers and chainsaws. Season-end care has no product pick; it is mostly maintenance."
    ]
]

# --------------------------- main page helpers ---------------------------
USED_CODES = {c for s in STAGES for c, *_ in s["picks"]}
IMG = {c: data_uri(HERE / CATALOG[c]["image"]) for c in USED_CODES}
HERO_LOGS = data_uri(HERE / "assets" / "hero-logs.webp")
HERO_FIREWOOD = data_uri(HERE / "assets" / "hero-firewood.webp")


BUYING_GUIDES = {
    "prep": {
        "question": "How does the tool attach to your loader?",
        "paths": [
            ("prep-forks-43", "Keep the bucket on", "Compare clamp-on pallet forks"),
            ("prep-quick-tach", "Use the loader’s quick attach", "Check the pallet fork frame"),
            ("prep-bucket-protector", "Protect the bucket edge", "Check the edge thickness"),
        ],
        "check": "Identify the mount first. Measure the bucket edge for clamp-on tools and compare fork spread with the load you need to pick up.",
    },
    "prune": {
        "question": "What kind of cut are you making?",
        "paths": [
            ("prune-pole-saw", "Reach a higher limb", "Check the pole saw’s reach"),
            ("prune-hedge-tool", "Trim a hedge line", "View the hedge and pole-saw multi-tool"),
            ("prune-hand-shears", "Cut within easy reach", "Compare hand tools and ground-cut saws"),
        ],
        "check": "Match the tool to the branch size, working position and reach you actually need. The stage’s field guides cover access and overhead hazards.",
    },
    "clear": {
        "question": "What are you moving?",
        "paths": [
            ("clear-forks-42", "Loose branches and light brush", "Compare clamp-on debris forks"),
            ("clear-grapple-48", "Tangled piles and loose root balls", "Check grapple fit and availability"),
        ],
        "check": "Measure the bucket and the narrowest gate. Check the attachment interface and the full width of the mounted setup.",
    },
    "stumps": {
        "question": "Are you breaking ground or finishing the surface?",
        "paths": [
            ("stumps-tooth-bar-48", "Break up soil around the work", "Compare tooth bars by bucket width"),
            ("stumps-rear-blade", "Grade or crown a driveway", "Check the rear blade’s hitch"),
            ("stumps-harrow", "Finish loose gravel or soil", "Check the drag harrow"),
        ],
        "check": "Measure the bucket and cutting edge for tooth bars. Compare the rear hitch or tow connection separately for finish tools.",
    },
    "logs": {
        "question": "Do you need to move, turn or mill the log?",
        "paths": [
            ("logs-tongs-28", "Grip a log for moving", "Compare tong opening and ratings"),
            ("logs-cant-hook", "Roll a log or raise one end", "Compare a cant hook and timberjack"),
            ("logs-mill-rail", "Guide a milling cut", "Check rail length and availability"),
        ],
        "check": "Measure log diameter before comparing tongs and hand tools. For rails, check the usable travel needed for your cut.",
    },
    "split": {
        "question": "What size rounds are you splitting?",
        "paths": [
            ("split-manual-187", "Need more room for log length", "Compare the two 18.7″ models"),
            ("split-cradle-18", "Want a cradle on the beam", "Compare the two 18″ cradle models"),
        ],
        "check": "Measure the longest round and the widest diameter separately. Compare both figures with the exact model’s listed limits.",
    },
}

# Each entry uses the catalog SKU, so fit notes stay tied to the exact model.
BUYING_OPTIONS = {
    "PPG_33GFGFNF": ("prep-forks-43", "Pick up pallets with a narrower fork spread", "Clamp-on · listed spread 18–24″", "Measure the pallet openings and check the bucket edge."),
    "PPG_33GF4Q7T": ("prep-forks-60", "Pick up pallets with a wider fork spread", "Clamp-on · listed spread 24.5–40.5″", "Check the spread and the space you have for 60″ forks."),
    "PHO_132NA5B5": ("prep-quick-tach", "Use a loader-mounted fork frame", "Quick-tach mount · 48″ forks", "Match the loader’s mount to this frame before comparing ratings."),
    "PHO_0XQCGLKF": ("prep-bucket-protector", "Protect the bucket cutting edge", "Fits cutting edges up to 3″ thick", "Measure the cutting-edge thickness where each protector will attach."),
    "PPG_35RPMWYW": ("prep-bucket-protector-hook", "Compare a kit with a bucket hook", "Two edge protectors and a hook · edges under 2″", "Measure the edge at the mounting point. Check the listing for the included hardware."),
    "PPG_348QGGLV": ("prune-pole-saw", "Reach higher branches from a suitable position", "12″ bar · listed reach up to 16 ft", "Check the actual working position and the clearance around the limb."),
    "PPG_348Q6IV9": ("prune-pole-saw-43", "Compare another gas pole saw", "43cc gas · 12″ bar", "Compare assembled weight and listed reach for the work position."),
    "PPG_34EU7HCM": ("prune-hedge-tool", "Trim hedges and switch to a pole-saw head", "43cc multi-tool · hedge and pole-saw heads", "Check that the included heads match both jobs you plan to do."),
    "PPG_34EUF7HC": ("prune-hedge-24", "Compare a dedicated hedge trimmer", "26cc gas · 24″ blade", "Check the listed cutting capacity for the stems you need to trim."),
    "PPG_34FXAW35": ("prune-hand-shears", "Make small, close hand cuts", "8″ bypass pruners · two-pack", "The 8″ figure describes the tool. Check the listed cutting capacity for your stems."),
    "PPG_345LAOSQ": ("prune-ground-saw", "Compare a larger gas saw for ground work", "20″ bar · 52cc gas", "Compare bar length, saw weight and the cut you need to make."),
    "PLS_3387XU9G": ("prune-cordless-saw", "Cut smaller branches with a cordless saw", "6″ and 8″ bars · two listed batteries", "Check the bar and battery setup in the listing for the model you select."),
    "PAU_0HLGU4QH": ("clear-forks-42", "Loose brush", "Clamp-on · confirm bucket fit", "The title states 42–48″ buckets. The description mentions a 48″ bucket. Ask GARVEE to confirm fit."),
    "PPG_33GFPE2J": ("clear-forks-58", "58″ attachment for loose brush", "Clamp-on · confirm bucket fit for this model", "The 58″ figure is attachment width. Confirm the bucket dimensions with the listing."),
    "PHO_155TBLQL": ("clear-grapple-48", "Tangled brush and loose root balls", "Skid-steer quick attach (SSQA) and auxiliary hydraulics", "The listing gives two attachment weights. Confirm the weight before matching it to your loader."),
    "PHO_15L8ZVW9": ("stumps-tooth-bar-48", "Add teeth to a narrower bucket", "48″ bar · cutting edges up to ½″", "Check inside bucket width and cutting-edge thickness."),
    "PHO_15L84NOT": ("stumps-tooth-bar-60", "Compare a wider tooth bar", "60″ model · bolt-on design", "Confirm the compatible inside bucket width and edge thickness before ordering."),
    "PHO_15L82IMF": ("stumps-tooth-bar-72", "Confirm fit before buying", "Bucket fit unconfirmed", "The 72″ title and bucket-width description differ. Ask GARVEE to confirm both bucket width and cutting-edge thickness."),
    "PHO_119VZ8VK": ("stumps-rear-blade", "Level or crown a gravel driveway", "52″ rear blade · Cat 0 / Cat 1 three-point hitch", "Check hitch class and the grading width you need."),
    "PHO_15EYKU5K": ("stumps-harrow", "Finish loose gravel or soil", "4 ft working width · towed harrow", "Confirm the tow connection and available turning space."),
    "PHO_0ZJ3Q0XK": ("logs-tongs-28", "Compare tongs for a smaller log diameter", "For logs up to 28″ in diameter · 32″ listed opening", "Compare the listed static and dynamic ratings separately."),
    "PHO_0ZJ3HK1R": ("logs-tongs-36", "Compare tongs with a wider opening", "36″ listed opening", "Check the log diameter and the moving-load rating for the full setup."),
    "PHO_0ZJ84PP4": ("logs-cant-hook", "Turn a log by hand", "60″ handle · adjustable hook", "Use the listing to confirm the tip design and suitable log diameter."),
    "PPG_35U7SY4E": ("logs-timberjack", "Raise one end of a log", "46″ handle · logs up to 19″ in diameter", "The listing gives a diameter limit. Confirm any separate load or lift-height limit you need."),
    "PHO_12AI01SC": ("logs-mill-rail", "Guide a chainsaw milling cut", "9 ft rail · three listed crossbar kits", "Check usable cutting travel and mill compatibility before ordering."),
    "PHO_33VU45B3": ("split-manual-187", "Compare a basic two-speed manual splitter", "Listed maximum 18.7″ long × 8″ diameter", "Compare both log dimensions and the listed features."),
    "PHO_33VUEB66": ("split-spring-return", "Compare the spring-return model with more handle reach", "Listed maximum 18.7″ long × 8″ diameter", "Both 18.7″ listings mention spring-assisted return. Compare the handle and cradle details on the listings."),
    "PTH_33PCIC5K": ("split-cradle-18", "Support shorter rounds with a built-in cradle", "Listed maximum 18″ long × 8″ diameter", "Check the longest rounds you plan to load onto the beam."),
    "PTH_33PCZPEJ": ("split-cradle-return", "Compare cradle and return features on an 18″ model", "Listed maximum 18″ long × 8″ diameter", "Compare the features of the two cradle models before picking one."),
    "PPG_36BXJA5H": ("split-storage-rack-6", "Stack split wood with a separate carrier", "6 ft rack · log carrier included", "Check the space for the rack and whether you need a cover for the stack."),
    "PHO_10ISA0BQ": ("split-storage-rack-85", "Compare a longer rack with a cover", "8.5 ft rack · cover included", "Check the listed footprint and clearance around the rack."),
}


def render_buying_intro(guide):
    paths = "\n".join(
        '<a href="#' + anchor + '"><strong>' + esc(label) + '</strong><span>'
        + esc(action) + ' <span aria-hidden="true">→</span></span></a>'
        for anchor, label, action in guide["paths"]
    )
    return (
        '<div class="stage-buying-intro">\n'
        '  <h4>' + esc(guide["question"]) + '</h4>\n'
        '  <div class="stage-buying-paths">\n' + paths + '\n  </div>\n'
        '  <p class="stage-buying-check"><strong>Before you buy</strong> ' + esc(guide["check"]) + '</p>\n'
        '</div>\n'
    )


def stock_label(product):
    return {True: "In stock online", False: "Check availability"}.get(
        product.get("available"), "Currently unavailable",
    )


def render_buying_comparison(stage):
    rows = []
    for code, name, _, _ in stage["picks"]:
        anchor, _, fit, _ = BUYING_OPTIONS[code]
        product = CATALOG[code]
        rows.append(
            '<tr><th scope="row"><a href="#' + anchor + '">' + esc(name) + '</a></th>'
            '<td>' + esc(fit) + '</td>'
            '<td>' + usd(product["priceCents"]) + '</td><td>' + stock_label(product) + '</td></tr>'
        )
    return (
        '<details class="stage-buying-compare" id="' + stage["slug"] + '-compare">\n'
        '<summary>Compare fit, price and availability</summary>\n'
        '<div class="stage-buying-compare-scroll" role="region" aria-label="' + esc(stage["name"])
        + ' product comparison" tabindex="0">'
        '<table><thead><tr><th scope="col">Tool</th><th scope="col">Fit</th><th scope="col">Price</th>'
        '<th scope="col">Availability</th></tr></thead><tbody>\n'
        + "\n".join(rows) + '\n</tbody></table></div>\n'
        '<p>Prices and availability reflect the catalog snapshot. Confirm current details on the product page.</p>\n'
        '</details>'
    )

def render_pick(code, name, reason, spec, *, buying_option=None):
    p = CATALOG[code]
    url = esc(p["url"])
    avail = p.get("available")
    stock_cls = "in" if avail is True else "out"
    stock = stock_label(p)
    alt = ''
    if avail is False:
        alt = '<a class="pick-alt" href="products.html?stage=' + p["stage"] + '&instock=1#catalog">See in-stock ' + esc(STAGE_NAME[p["stage"]]) + ' tools <span aria-hidden="true">→</span></a>'
    anchor = ''
    fit = ''
    action = "Shop this tool"
    if buying_option:
        target_id, reason, compatibility, check = buying_option
        anchor = ' id="' + target_id + '" tabindex="-1"'
        fit = (
            '    <p class="pick-fit"><strong>Fit</strong> ' + esc(compatibility) + '</p>\n'
            '    <p class="pick-fit-check">' + esc(check) + '</p>\n'
        )
        action = "View product" if avail is True else "Check availability"
    return (
        '<article class="pick-card"' + anchor + ' data-code="' + esc(code) + '" data-fit="' + ' '.join(FIT_BY_CODE.get(code, [])) + '">\n'
        '  <a class="pick-media" href="' + url + '" target="_blank" rel="noopener noreferrer" aria-label="View ' + esc(name) + ' on GARVEE">\n'
        '    <img src="' + IMG[code] + '" width="520" height="520" alt="' + esc(name) + '">\n'
        '  </a>\n'
        '  <div class="pick-body">\n'
        '    <div class="pick-top"><span class="pick-reason">' + esc(reason) + '</span><span class="stock ' + stock_cls + '"><i></i>' + stock + '</span></div>\n'
        '    <h4 class="pick-name"><a href="' + url + '" target="_blank" rel="noopener noreferrer">' + esc(name) + '</a></h4>\n'
        + fit +
        '    <p class="pick-spec">' + ''.join('<span>' + esc(_part.strip()) + '</span>' for _part in spec.split('·') if _part.strip()) + '</p>\n'
        '    <div class="pick-bottom"><span class="pick-price">' + usd(p["priceCents"]) + '</span><a class="pick-link" href="' + url + '" target="_blank" rel="noopener noreferrer">' + action + ' <span aria-hidden="true">→</span></a></div>\n' + ('    ' + alt + '\n' if alt else '')
        +         '  </div>\n'
        '</article>'
    )


def render_alerts(alerts):
    items = []
    for a in alerts:
        kind = a["kind"]
        label = ALERT_LABEL[kind]
        items.append(
            '<aside class="alert ' + kind + '" role="note" aria-label="' + esc(label) + '">\n'
            '  <p class="alert-label">' + esc(label) + '</p>\n'
            '  <p class="alert-title">' + esc(a["title"]) + '</p>\n'
            '  <p class="alert-text">' + esc(a["text"]) + '</p>\n'
            '</aside>'
        )
    return '<div class="stage-alerts">\n' + "\n".join(items) + '\n</div>'


def render_stage_tab(stage, index):
    active = index == 0
    return (
        '<button class="stage-tab' + (' is-active' if active else '') + '" type="button" role="tab"'
        ' id="stab-' + stage["slug"] + '" aria-controls="spanel-' + stage["slug"] + '"'
        ' aria-selected="' + ('true' if active else 'false') + '"'
        ' tabindex="' + ('0' if active else '-1') + '" data-stage="' + stage["slug"] + '">'
        '<span class="stage-num">' + stage["num"] + '</span>'
        '<span class="stage-tab-name">' + esc(stage["name"]) + '</span>'
        '</button>'
    )


def render_fit_chooser(stage):
    opts = STAGE_FIT.get(stage["slug"]) or []
    if not opts:
        return ""
    n = len(stage["picks"])
    buttons = ['<button type="button" class="fit-option is-active" data-fit-option="all" aria-pressed="true">All ' + str(n) + '</button>']
    for o in opts:
        buttons.append('<button type="button" class="fit-option" data-fit-option="' + esc(o["id"]) + '" data-fit-message="' + esc(o["note"]) + '" aria-pressed="false">' + esc(o["label"]) + '</button>')
    default_note = "Choose your job to narrow the picks below."
    return (
        '<div class="fit-chooser" data-fit-chooser="' + stage["slug"] + '" data-default-note="' + esc(default_note) + '">\n'
        '  <div class="fit-chooser-head"><p class="mini-label">Start with your job</p><span class="fit-count" data-fit-count aria-live="polite">' + str(n) + ' tools</span></div>\n'
        '  <div class="fit-options" role="group" aria-label="Narrow picks by job">\n    ' + "\n    ".join(buttons) + '\n  </div>\n'
        '  <p class="fit-note" data-fit-note>' + esc(default_note) + '</p>\n'
        '</div>'
    )


def render_quick_question(slug):
    sid = STAGE_QUICK_SCENARIO[slug]
    sc = SCENARIO_BY_ID[sid]
    href = "blog/" + SCENARIO_GUIDE_SLUG[sid] + ".html#topic-" + sid
    return (
        '<div class="stage-quick"><p class="mini-label">Answer this before you compare</p>'
        '<a href="' + href + '">' + esc(sc["title"]) + ' <span aria-hidden="true">→</span></a></div>'
    )


def render_stage_panel(stage, index, *, show_extras):
    slug = stage["slug"]
    active = index == 0
    buying_guide = BUYING_GUIDES.get(slug) if not show_extras else None
    maintenance = not show_extras and not stage["picks"]
    if stage["picks"]:
        picks_html = "\n".join(
            render_pick(c, n, r, sp, buying_option=BUYING_OPTIONS[c] if buying_guide else None)
            for c, n, r, sp in stage["picks"]
        )
        picks_block = (
            '<div class="picks-head"><p class="mini-label">' + esc(stage["picksLabel"]) + '</p>'
            '<span class="picks-count">' + str(len(stage["picks"])) + ' picks</span></div>\n'
            + (render_buying_comparison(stage) + '\n' if buying_guide else '') +
            '<div class="pick-list">\n' + picks_html + '\n</div>\n'
            '<div class="picks-more"><a href="products.html?stage=' + slug + '#catalog">See all ' + str(STAGE_TOTALS[slug]) + ' products for this stage <span aria-hidden="true">→</span></a></div>'
        )
    elif maintenance:
        picks_block = ""
    else:
        np = stage["noPicks"]
        picks_block = (
            '<div class="no-picks">'
            '<p class="no-picks-title">' + esc(np["title"]) + '</p>'
            '<p class="no-picks-copy">' + esc(np["copy"]) + '</p>'
            '<button class="text-button" type="button" data-go-stage="' + np["stage"] + '">' + esc(np["label"]) + ' <span aria-hidden="true">→</span></button>'
            '</div>'
        )

    chooser = render_fit_chooser(stage) + '\n' if show_extras else ''
    quick_question = render_quick_question(slug) + '\n' if show_extras else ''
    reading = render_stage_scenarios(slug) if show_extras else render_stage_reading(slug)
    safety = ''
    if show_extras:
        safety = (
            '  <div class="stage-safety-block">\n'
            '    <p class="mini-label">Safety notes</p>\n'
            + render_alerts(stage["alerts"]) + '\n'
            '  </div>\n'
        )

    checklist = "\n".join('        <li>' + esc(check) + '</li>' for check in stage["checks"])
    if buying_guide:
        checks = render_buying_intro(buying_guide)
    elif maintenance:
        checks = (
            '<div class="stage-buying-intro stage-maintenance">\n'
            '  <h4>Get your tools ready for storage</h4>\n'
            '  <ul class="checklist">\n' + checklist + '\n  </ul>\n'
            '</div>\n'
        )
    else:
        checks = (
            '  <details class="stage-checks-fold" open>\n'
            '    <summary class="stage-checks-summary"><span class="mini-label">What to check</span><span class="stage-checks-count">' + str(len(stage["checks"])) + ' checks <span aria-hidden="true">+</span></span></summary>\n'
            '    <div class="stage-checks-block">\n'
            '      <ul class="checklist">\n' + checklist + '\n      </ul>\n'
            '    </div>\n'
            '  </details>\n'
        )

    picks_html = '  <div class="panel-picks">\n' + picks_block + '\n  </div>\n' if picks_block else ''
    body = (
        '<section class="stage-panel' + (' has-buying-guide' if buying_guide or maintenance else '') + (' is-active' if active else '') + '" id="spanel-' + slug + '" role="tabpanel" aria-labelledby="stab-' + slug + '" data-stage="' + slug + '"' + ('' if active else ' hidden') + ' tabindex="0">\n'
        '  <div class="panel-top">\n'
        '    <p class="stage-kicker">Stage ' + stage["num"] + '</p>\n'
        '    <h3 class="stage-headline">' + esc(stage["name"]) + '</h3>\n'
        '    <p class="stage-lede">' + esc(stage["lede"]) + '</p>\n'
        '  </div>\n'
        + chooser + checks + quick_question + picks_html +
        '  ' + reading + '\n'
        + safety +
        '  <div class="panel-nav">\n'
    )
    if index > 0:
        prev_stage = STAGES[index - 1]
        body += '    <button class="stage-step is-back" type="button" data-go-stage="' + prev_stage["slug"] + '"><span aria-hidden="true">←</span> ' + esc(prev_stage["name"]) + '</button>\n'
    if index < len(STAGES) - 1:
        next_stage = STAGES[index + 1]
        body += '    <button class="stage-step is-next" type="button" data-go-stage="' + next_stage["slug"] + '">Next: ' + esc(next_stage["name"]) + ' <span aria-hidden="true">→</span></button>\n'
    else:
        body += '    <button class="stage-step is-next" type="button" data-go-stage="prep">Back to Stage 01 <span aria-hidden="true">↺</span></button>\n'
    body += (
        '  </div>\n'
        '</section>'
    )
    return body


def render_stage_menu():
    links = "\n".join(
        '<a href="#spanel-' + s["slug"] + '" data-go-stage="' + s["slug"] + '"><span>' + s["num"] + '</span>' + esc(s["name"]) + '</a>'
        for s in STAGES
    )
    return (
        '<details class="stage-all"><summary>All 7 stages <span aria-hidden="true">▾</span></summary>'
        '<div class="stage-all-list">\n' + links + '\n</div></details>'
    )


stage_menu = render_stage_menu()
stage_tabs = "\n".join(render_stage_tab(s, i) for i, s in enumerate(STAGES))
stage_panels = "\n".join(render_stage_panel(s, i, show_extras=False) for i, s in enumerate(STAGES))
loop_stage_panels = "\n".join(render_stage_panel(s, i, show_extras=True) for i, s in enumerate(STAGES))

faq_items = []
for i, (q, a) in enumerate(FAQ):
    faq_items.append(
        '<details class="faq-item">'
        '<summary><h3 class="faq-q">' + esc(q) + '</h3><span class="faq-plus" aria-hidden="true">+</span></summary>'
        '<div class="faq-a"><p>' + esc(a) + '</p></div>'
        '</details>'
    )
FAQ_ITEMS = "\n".join(faq_items)

safety_html = (CONTENT / "safety.html").read_text(encoding="utf-8")

stage_safety_items = "\n".join(
    '<details class="faq-item"><summary><h3 class="faq-q">' + esc(stage["name"])
    + '</h3><span class="faq-plus" aria-hidden="true">+</span></summary>'
    + '<div class="faq-a">' + render_alerts(stage["alerts"]) + '</div></details>'
    for stage in STAGES if stage["alerts"]
)
guide_safety_html = safety_html.replace(
    '    <div class="safety-foot">',
    '    <div class="stage-safety-block">\n'
    '      <h3 class="mini-label">Safety notes by stage</h3>\n'
    '      <div class="faq-list">\n' + stage_safety_items + '\n      </div>\n'
    '    </div>\n'
    '    <div class="safety-foot">',
    1,
)

# ------------------------------ JSON-LD ------------------------------
picked_codes = [c for s in STAGES for c, *_ in s["picks"]]
howto_steps = []
for i, s in enumerate(STAGES, 1):
    safety_text = " ".join(a["text"] for a in s["alerts"])
    howto_steps.append({
        "@type": "HowToStep",
        "position": i,
        "name": s["num"] + " " + s["name"],
        "text": s["lede"] + " " + safety_text,
    })

graph = [
    {"@type": "Organization", "@id": "#org", "name": "GARVEE Woodland Solutions", "url": "https://www.garvee.com/"},
    {"@type": "WebSite", "@id": "#website", "name": "GARVEE", "url": "https://www.garvee.com/", "publisher": {"@id": "#org"}},
    {"@type": "WebPage", "@id": "#webpage", "name": "Brush & Log Clearing Guide: 7 Stages, Tools & Safety", "description": "A practical 7-stage GARVEE guide to brush and log clearing: what to check, which debris forks, grapple, splitter or log tool fits, safety notes and original field guides.", "inLanguage": "en-US", "dateModified": "2026-12-15", "isPartOf": {"@id": "#website"}, "about": {"@id": "#howto"}},
    {"@type": "HowTo", "@id": "#howto", "name": "How to choose GARVEE tools for brush and log clearing", "description": "Seven stages: prepare and fit, prune and shape, clear and haul, stumps and grading, logs and milling, split and store, season-end care.", "step": howto_steps},
    {"@type": "FAQPage", "@id": "#faq", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ
    ]},
    {"@type": "ItemList", "@id": "#picks", "name": "GARVEE clearing guide picks", "numberOfItems": len(picked_codes), "itemListElement": [
        {"@type": "ListItem", "position": i, "name": CATALOG[c]["name"], "url": CATALOG[c]["url"]} for i, c in enumerate(picked_codes, 1)
    ]},
]
JSON_LD = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")

# --------------------------- products page ---------------------------
STAGE_OPTIONS = [
    ("prep", "01 · Prepare & fit"), ("prune", "02 · Prune & shape"), ("clear", "03 · Clear & haul"),
    ("stumps", "04 · Stumps & grading"), ("logs", "05 · Logs & milling"), ("split", "06 · Split & store"),
]
FAMILY_ORDER = ["Bucket protection", "Pallet forks", "Debris forks", "Root grapples", "Tooth bars", "Grading & raking", "Log tongs & hooks", "Mill & rail guides", "Log splitters", "Pole saws", "Hedge trimmers", "Pruning hand tools", "Chainsaws"]
assert set(FAMILY_ORDER) == set(FAMILY_COUNTS), (set(FAMILY_ORDER) ^ set(FAMILY_COUNTS))
FAMILY_OPTIONS = "\n".join('            <option value="' + esc(f) + '">' + esc(f) + ' (' + str(FAMILY_COUNTS[f]) + ')</option>' for f in FAMILY_ORDER)
STAGE_OPTIONS_HTML = "\n".join('            <option value="' + s + '">' + esc(label) + '</option>' for s, label in STAGE_OPTIONS)

def build_card(p):
    name = p["name"]
    fam = p["family"]
    stage = p["stage"]
    price = p["priceCents"]
    avail = p.get("available")
    if avail is True:
        stock_cls, stock = "in", "In stock online"
    elif avail is False:
        stock_cls, stock = "out", "Check availability"
    else:
        stock_cls, stock = "out", "Currently unavailable"
    rating = p.get("rating")
    reviews = p.get("reviews") or 0
    rating_html = ('<span class="card-rating" aria-label="Rated ' + str(rating) + ' out of 5 from ' + str(reviews) + ' reviews">★ ' + ("%.1f" % rating) + ' <small>(' + str(reviews) + ')</small></span>' if rating else '')
    url = p.get("url") or ""
    if url:
        img_link = '<a class="card-media" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" aria-label="View ' + esc(name) + ' on GARVEE">'
        name_html = '<h3 class="card-name"><a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + esc(name) + '</a></h3>'
        view = '<a class="card-view" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">View product <span aria-hidden="true">↗</span></a>'
    else:
        img_link = '<span class="card-media">'
        name_html = '<h3 class="card-name">' + esc(name) + '</h3>'
        view = '<span class="card-view muted">Listing unavailable</span>'
    body = ''
    if price is not None:
        body = '<span class="card-price">' + usd(price) + '</span>'
    # searchable specs only: skip shipping/policy noise
    skip = ('fulfillment', 'return policy', 'regional scope', 'tax & customs', 'package quantity', 'included components')
    specs = [x for x in (p.get('specs') or []) if not any(k in x['name'].lower() for k in skip)]
    search = ' '.join([name, p.get('fullName',''), fam, STAGE_NAME.get(stage,''), p.get('coreKeyword','')] + [x['name']+' '+x['value'] for x in specs])
    return (
        '<article class="card" data-family="' + esc(fam) + '" data-stage="' + esc(stage) + '"'
        ' data-price="' + ('' if price is None else str(price)) + '" data-rating="' + ('' if not rating else str(rating)) + '"'
        ' data-reviews="' + str(reviews) + '" data-stock="' + ('1' if avail is True else '0') + '"'
        ' data-name="' + esc(name.lower()) + '" data-search="' + esc(search.lower()[:1000]) + '">\n'
        '  ' + img_link + '<img loading="lazy" src="' + esc(p['image']) + '" width="420" height="420" alt="' + esc(name) + '"></' + ('a' if url else 'span') + '>\n'
        '  <div class="card-body">\n'
        '    <p class="card-family">' + esc(fam) + '</p>\n'
        '    ' + name_html + '\n'
        '    <div class="card-mid">' + body + rating_html + '</div>\n'
        '    <div class="card-bottom"><span class="stock ' + stock_cls + '"><i></i>' + stock + '</span>' + view + '</div>\n'
        '  </div>\n'
        '</article>'
    )

cards = "\n".join(build_card(p) for p in CATALOG.values())
PAGE_TITLE = "Brush & Log Clearing Guide: 7 Stages, Tools & Safety | GARVEE"
PAGE_DESC = "A practical 7-stage GARVEE guide to brush and log clearing: what to check, which debris forks, grapple, splitter or log tool fits, safety notes and original field guides."
PRODUCTS_TITLE = "Brush & Log Clearing Products: Compare 169 GARVEE Tools"
PRODUCTS_DESC = "Browse every GARVEE brush and log clearing product: debris forks, root grapples, pallet forks, tooth bars, log tongs, log splitters and more. Filter by stage and family."

prod_json = {"@context": "https://schema.org", "@type": "ItemList", "name": "GARVEE brush and log clearing products", "numberOfItems": sum(1 for p in CATALOG.values() if p.get("url")), "itemListElement": [
    {"@type": "ListItem", "position": i, "name": p["name"], "url": p["url"]}
    for i, p in enumerate(CATALOG.values(), 1) if p.get("url")
]}
PRODUCT_JSON_LD = json.dumps(prod_json, ensure_ascii=False, indent=1).replace("</", "<\\/")

font_files = {
    "__FONT_B400__": "barlow-400.woff2", "__FONT_B500__": "barlow-500.woff2",
    "__FONT_B600__": "barlow-600.woff2", "__FONT_B700__": "barlow-700.woff2",
    "__FONT_B800__": "barlow-800.woff2", "__FONT_BC600__": "barlow-condensed-600.woff2",
    "__FONT_BC700__": "barlow-condensed-700.woff2", "__FONT_BC800__": "barlow-condensed-800.woff2",
}


# ---- guide-page "loop" journey sections (Step 1, 3, 4, 5, 6, 7, closing loop) ----
LOOP_STORY_PHOTOS = {
    "pruning-cuts-and-tree-health": ("assets/hero-pruning.webp", "A pruning crew lifted into a mature street tree with cut branches below."),
    "storm-cleanup-sort-and-stop": ("assets/hero-logs.webp", "Freshly cut logs stacked along a woodland edge."),
    "after-the-last-split": ("assets/hero-firewood.webp", "A tightly stacked pile of split firewood."),
}


def loop_open_html():
    stops = []
    for st in STAGES:
        stops.append(
            '<li><a class="loop-stop" href="#guide" data-go-stage="' + st["slug"] + '">'
            '<span class="loop-stop-num">' + st["num"] + '</span>'
            '<span class="loop-stop-name">' + esc(st["name"]) + '</span></a></li>'
        )
    return (
        '<section class="loop-start" id="loop" aria-labelledby="loop-title">\n'
        '  <div class="wrap">\n'
        '    <div class="loop-start-head">\n'
        '      <div><p class="eyebrow">The work comes back around</p><h2 id="loop-title">One job. Seven stops. Then next season.</h2></div>\n'
        '      <div class="loop-start-copy"><p>The limb has to come down, the brush has to leave, and the wood has to be split, stacked and dry. Follow the loop once through — then let care take you back to the start.</p><a class="text-link" href="#loop-jobs">Start with your job <span aria-hidden="true">↓</span></a></div>\n'
        '    </div>\n'
        '    <div class="loop-track-scroll" role="region" aria-label="Seven connected stops in the work loop" tabindex="0">\n'
        '      <ol class="loop-track">\n        ' + "\n        ".join(stops) + '\n      </ol>\n'
        '    </div>\n'
        '    <p class="loop-track-note"><span aria-hidden="true">↺</span> After <strong>07 Season-end care</strong>, next season starts at <a href="#guide" data-go-stage="prep">01 Prepare &amp; fit</a>.</p>\n'
        '  </div>\n'
        '</section>\n\n'
        '<section class="loop-jobs" id="loop-jobs" aria-labelledby="loop-jobs-title">\n'
        '  <div class="wrap">\n'
        '    <div class="loop-head"><div><p class="eyebrow">Step 1 · Choose your project</p><h2 id="loop-jobs-title">What are you actually trying to get done?</h2></div>'
        '<p class="loop-intro">Start with the outcome, not the tool. Three common jobs; each one opens the stop where that work begins. The other stops are in the loop above.</p></div>\n'
        '    <div class="loop-job-grid">\n'
        '      <a class="loop-job" href="#guide" data-go-stage="clear"><span class="loop-job-media"><img src="assets/scene-clear-brush.webp" width="1594" height="986" alt="Tractor bucket with clamp-on debris forks holding a cut branch."></span><span class="loop-job-body"><span class="loop-job-kicker">Clear &amp; haul</span><span class="loop-job-title">Clear a fence line</span><span class="loop-job-copy">Cut loose limbs, carry the brush and get the gate back in use without a dump trailer.</span><span class="loop-job-cta">Start at Stage 03 <span aria-hidden="true">→</span></span></span></a>\n'
        '      <a class="loop-job" href="#guide" data-go-stage="split"><span class="loop-job-media"><img src="assets/scene-split-firewood.webp" width="1150" height="565" alt="A hydraulic log splitter biting into a pine round in a grassy clearing."></span><span class="loop-job-body"><span class="loop-job-kicker">Firewood</span><span class="loop-job-title">Make the winter wood</span><span class="loop-job-copy">Measure the round, check the splitter opening, then stack the split wood off the ground.</span><span class="loop-job-cta">Start at Stage 06 <span aria-hidden="true">→</span></span></span></a>\n'
        '      <a class="loop-job" href="#guide" data-go-stage="logs"><span class="loop-job-media"><img src="assets/scene-roll-logs.webp" width="1000" height="810" alt="A red cant hook gripping a pine log on the forest floor."></span><span class="loop-job-body"><span class="loop-job-kicker">Logs &amp; milling</span><span class="loop-job-title">Mill a log into boards</span><span class="loop-job-copy">Roll, lift and support the log before the first cut — and decide what is worth milling.</span><span class="loop-job-cta">Start at Stage 05 <span aria-hidden="true">→</span></span></span></a>\n'
        '    </div>\n'
        '  </div>\n'
        '</section>\n'
    )


def loop_product_link(code, alt=''):
    p = CATALOG[code]
    return (
        '<a class="loop-kit-product" href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer">'
        '<span class="loop-kit-thumb"><img src="' + esc(p["image"]) + '" width="520" height="520" alt="' + esc(alt) + '"></span>'
        '<span class="loop-kit-name">' + esc(p["name"]) + '</span>'
        '<span class="loop-kit-price">' + usd(p["priceCents"]) + '</span></a>'
    )


def loop_after_guide_html():
    kits = [
        ("01", "Clear & haul", "Cut the limb. Carry the brush.", "For the brush lane: cut the stem, then carry the limb.",
         ("PPG_345LAOSQ", "PAU_0HLGU4QH"),
         "The 42 in. debris-fork title says it fits 42–48 in. buckets; the description says 48 in. Measure the bucket, then confirm the 2,500 lb limit.",
         "clear", "Start at Stage 03 · Clear & haul"),
        ("02", "Firewood", "Split the round. Stack it dry.", "For rounds inside the splitter's listed opening and light enough to handle.",
         ("PHO_33VU45B3", "PPG_35U7SY4E"),
         "The splitter lists a maximum log size of 18.7 × 8 in. The 46 in. timberjack lists logs up to 19 in. in diameter.",
         "split", "Start at Stage 06 · Split & store"),
        ("03", "Logs & milling", "Turn the log. Lift the end.", "For a log that has to be rolled or lifted before it can be cut.",
         ("PHO_0ZJ3Q0XK", "PHO_0ZJ84PP4"),
         "The 28 in. tongs list 5,500 lb static / 4,409 lb dynamic capacity. The cant hook's “Weight Limit: 35 Pounds” field is unexplained; ask before treating it as a load rating.",
         "logs", "Start at Stage 05 · Logs & milling"),
    ]
    kit_html = []
    for idx, tag, title, forline, codes, check, stage, cta in kits:
        p1, p2 = [loop_product_link(c, '') for c in codes]
        total = sum(CATALOG[c]["priceCents"] for c in codes)
        kit_html.append(
            '<article class="loop-kit"><div class="loop-kit-top"><span class="loop-kit-index">' + idx + '</span><p class="loop-kit-tag">' + esc(tag) + '</p></div>'
            '<h3>' + esc(title) + '</h3><p class="loop-kit-for">' + esc(forline) + '</p>'
            '<div class="loop-kit-pair">' + p1 + '<span class="loop-kit-plus" aria-hidden="true">+</span>' + p2 + '</div>'
            '<p class="loop-kit-check"><strong>Check first:</strong> ' + esc(check) + '</p>'
            '<div class="loop-kit-foot"><span class="loop-kit-total">At listed prices <strong>' + usd(total) + '</strong></span>'
            '<a class="loop-kit-link" href="#guide" data-go-stage="' + stage + '">' + esc(cta) + ' <span aria-hidden="true">→</span></a></div></article>'
        )
    fits = [
        ("01", "Your machine", "Mount + lift", "Pin-on bucket or a quick-attach loader? A clamp-on fork is not an SSQA conversion. Measure the bucket, the edge and the hitch — then compare the attachment limit with the loader's lift.", "prep", "Stage 01 · Prepare &amp; fit"),
        ("02", "Your wood", "Length × diameter", "Tonnage does not widen the opening. In this 12-ton manual range the largest listed log size is 18.7 × 8 in.; a 24 in. oak round is a no-fit.", "split", "Stage 06 · Split &amp; store"),
        ("03", "Your ground", "Slope + route", "Wet soil, a side slope or a narrow gate can stop the job before the tool does. Check the traction, the load and the way out. If the load shifts, stop.", "logs", "Stage 05 · Logs &amp; milling"),
    ]
    fit_html = []
    for num, title, kicker, body, slug, cta in fits:
        fit_html.append('<a class="loop-fit-card" href="#guide" data-go-stage="' + slug + '"><span class="loop-fit-num">' + num + '</span><h3>' + esc(title) + '</h3><p class="loop-fit-kicker">' + esc(kicker) + '</p><p class="loop-fit-body">' + esc(body) + '</p><span class="loop-fit-cta">' + cta + ' <span aria-hidden="true">→</span></span></a>')
    stories = []
    for slug, kicker in [("pruning-cuts-and-tree-health", "Prune & shape"), ("storm-cleanup-sort-and-stop", "Storm cleanup"), ("after-the-last-split", "Season-end care")]:
        g = GUIDE_BY_SLUG[slug]
        src, alt = LOOP_STORY_PHOTOS[slug]
        stories.append('<a class="loop-story" href="blog/' + slug + '.html"><span class="loop-story-media"><img src="' + src + '" width="800" height="600" alt="' + esc(alt) + '"><span class="loop-story-tag">' + esc(kicker) + '</span></span><span class="loop-story-body"><span class="loop-story-title">' + esc(g["title"]) + '</span><span class="loop-story-copy">' + esc(g["dek"]) + '</span><span class="loop-story-cta">Read the field guide <span aria-hidden="true">→</span></span></span></a>')
    guides = [
        ("loader-attachments-fit-and-buy", "Loader attachments", "Fit it, lift it, protect it", "Mount, bucket width, rated lift — and when a grapple is worth the money."),
        ("choosing-a-log-splitter", "Log splitters", "What fits, and what the 12-ton class cannot do", "Maximum log size, handle, cradle and the listings with no size at all."),
        ("logs-to-lumber-mill-buck-and-dry", "Logs & milling", "From log to lumber", "Which logs are worth milling, how long the rail should be and how drying works."),
        ("after-the-last-split", "After the split", "Season it. Stack it. Put it away.", "Drying time, storage, and the end-of-season care that starts the loop again."),
    ]
    guide_html = []
    for slug, kicker, title, desc in guides:
        guide_html.append('<a class="loop-guide-card" href="blog/' + slug + '.html"><span class="loop-guide-kicker">' + esc(kicker) + '</span><span class="loop-guide-title">' + esc(title) + '</span><span class="loop-guide-desc">' + esc(desc) + '</span><span class="loop-guide-cta">Read the field guide <span aria-hidden="true">→</span></span></a>')
    return (
        '<section class="loop-section loop-kits" id="loop-setup" aria-labelledby="loop-kits-title">\n  <div class="wrap">\n'
        '    <div class="loop-head"><div><p class="eyebrow">Step 3 · Build a setup</p><h2 id="loop-kits-title">Build around the job.<br> Not around a wish list.</h2></div>'
        '<p class="loop-intro">Three starting pairings from the GARVEE range. Prices are listed separately; there is no bundle discount. Skip what you already own, then run the fit checks before you order.</p></div>\n'
        '    <div class="loop-kit-grid">\n      ' + "\n      ".join(kit_html) + '\n    </div>\n  </div>\n</section>\n\n'
        '<section class="loop-section loop-fit" id="loop-fit" aria-labelledby="loop-fit-title">\n  <div class="wrap">\n'
        '    <div class="loop-head"><div><p class="eyebrow">Step 4 · Check the fit</p><h2 id="loop-fit-title">Three conditions, before the cart.</h2></div>'
        '<p class="loop-intro">A low price is not a compatibility check. Start with the machine; the wood and the ground can turn a maybe into a stop.</p></div>\n'
        '    <div class="loop-fit-grid">\n      ' + "\n      ".join(fit_html) + '\n    </div>\n  </div>\n</section>\n\n'
        '<section class="loop-section loop-stories" id="loop-stories" aria-labelledby="loop-stories-title">\n  <div class="wrap">\n'
        '    <div class="loop-head"><div><p class="eyebrow">Step 5 · Real work</p><h2 id="loop-stories-title">Read the question before the product.</h2></div>'
        '<p class="loop-intro">Published field guides are written from the questions owners bring to the woodpile. Start with the one that matches the job in front of you.</p></div>\n'
        '    <div class="loop-story-grid">\n      ' + "\n      ".join(stories) + '\n    </div>\n  </div>\n</section>\n\n'
        '<section class="loop-section loop-guides" id="loop-guides" aria-labelledby="loop-guides-title">\n  <div class="wrap">\n'
        '    <div class="loop-head"><div><p class="eyebrow">Step 6 · Go deeper</p><h2 id="loop-guides-title">The guides behind the calls.</h2></div>'
        '<p class="loop-intro">Four places to check the detail you are about to need — before the first fit, the first cut or the last split.</p></div>\n'
        '    <div class="loop-guide-grid">\n      ' + "\n      ".join(guide_html) + '\n    </div>\n'
        '    <p class="loop-all-link"><a class="text-link" href="blog.html">All 12 field guides <span aria-hidden="true">→</span></a></p>\n  </div>\n</section>\n'
    )


def loop_support_html():
    cards = [
        ('#guide', 'Fit &amp; selection', 'Go back to the stage checks and the lift numbers.', ''),
        ('#safety', 'Safety &amp; local rules', 'Read the rules before you cut, lift or burn.', ''),
        ('#guide', 'Season-end care', 'Clean, inspect, store — the loop closes here.', 'care'),
        ('products.html', 'Next tool', 'Browse all ' + str(N_PRODUCTS) + ' GARVEE products by stage or family.', ''),
    ]
    out = []
    for href, title, desc, stage in cards:
        extra = ' data-go-stage="' + stage + '"' if stage else ''
        out.append('<a class="loop-support-card" href="' + href + '"' + extra + '><span class="loop-support-title">' + title + '</span><span class="loop-support-copy">' + desc + '</span><span class="loop-support-arrow" aria-hidden="true">→</span></a>')
    return '    <div class="loop-support-grid" aria-label="Where to get help">\n      ' + "\n      ".join(out) + '\n    </div>\n'


def loop_close_html():
    return (
        '<section class="loop-close" aria-labelledby="loop-close-title">\n  <div class="wrap">\n'
        '    <div class="loop-close-inner"><p class="eyebrow">After 07 · Season-end care</p>'
        '<h2 id="loop-close-title">The end of the job is the start of next year.</h2>'
        '<p>Store the wood dry, cover the splitter, oil the forks. When the first job comes round again, the loop starts at Prepare &amp; fit. <span aria-hidden="true">↺</span></p>'
        '<div class="loop-close-actions"><a class="btn loop-close-primary" href="#guide" data-go-stage="care">Go to Season-end care <span aria-hidden="true">→</span></a>'
        '<a class="loop-close-link" href="#guide" data-go-stage="prep">Back to Prepare &amp; fit <span aria-hidden="true">↺</span></a></div></div>\n'
        '  </div>\n</section>\n'
    )


LOOP_OPEN_HTML = loop_open_html()
LOOP_AFTER_GUIDE_HTML = loop_after_guide_html()
LOOP_SUPPORT_HTML = loop_support_html()
LOOP_CLOSE_HTML = loop_close_html()


tokens = {
    "__HERO_LOGS__": HERO_LOGS, "__HERO_FIREWOOD__": HERO_FIREWOOD,
        "__LOOP_OPEN__": LOOP_OPEN_HTML,
        "__LOOP_AFTER_GUIDE__": LOOP_AFTER_GUIDE_HTML,
        "__LOOP_SUPPORT__": LOOP_SUPPORT_HTML,
        "__LOOP_CLOSE__": LOOP_CLOSE_HTML,
    "__STAGE_MENU__": stage_menu, "__STAGE_TABS__": stage_tabs, "__STAGE_PANELS__": stage_panels,
    "__FAQ_ITEMS__": FAQ_ITEMS, "__SAFETY_SECTION__": safety_html,
    "__JSON_LD__": JSON_LD, "__CHECKED__": CHECKED,
    "__N_STAGES__": str(len(STAGES)), "__N_PRODUCTS__": str(N_PRODUCTS),
    "__N_FAMILIES__": str(N_FAMILIES), "__N_GUIDES__": str(len(SCENARIOS)),
    "__PAGE_TITLE__": PAGE_TITLE, "__PAGE_DESC__": PAGE_DESC,
    "__PRODUCT_CARDS__": cards, "__FAMILY_OPTIONS__": FAMILY_OPTIONS,
    "__STAGE_OPTIONS__": STAGE_OPTIONS_HTML,
    "__PRODUCT_JSON_LD__": PRODUCT_JSON_LD, "__PRODUCTS_TITLE__": PRODUCTS_TITLE, "__PRODUCTS_DESC__": PRODUCTS_DESC,
}
for token, filename in font_files.items():
    tokens[token] = base64.b64encode((FONTS / filename).read_bytes()).decode("ascii")

for template_path, out_path in [(TEMPLATE, OUT), (TEMPLATE_PRODUCTS, PRODUCTS_OUT), (TEMPLATE_LOOP, LOOP_OUT)]:
    text = template_path.read_text(encoding="utf-8")
    page_tokens = tokens
    if template_path == TEMPLATE:
        page_tokens = {**tokens, "__SAFETY_SECTION__": guide_safety_html}
    elif template_path == TEMPLATE_LOOP:
        page_tokens = {**tokens, "__STAGE_PANELS__": loop_stage_panels}
    for key, value in page_tokens.items():
        text = text.replace(key, value)
    leftover = sorted(set(re.findall(r"__[A-Z0-9_]+__", text)))
    if leftover:
        raise SystemExit("Unresolved placeholders in " + template_path.name + ": " + repr(leftover))
    out_path.write_text(text, encoding="utf-8")
    print("built", out_path.name, "%.1f KB" % (out_path.stat().st_size / 1024))



# ===================== merged field guides (12 guides from 38 scenarios) =====================
OLD_PRODUCTS = json.loads((HERE / "products.json").read_text(encoding="utf-8"))["products"]
OLD_SPEC = {c: p.get("spec", "") for c, p in OLD_PRODUCTS.items()}

# Photos and cover art for guide cards/articles (sources credited in the article caption)
PHOTO_COVERS = {
    "pruning-cuts-and-tree-health": {
        "src": "assets/hero-pruning.webp", "kind": "photo",
        "alt": "A pruning crew lifted into a mature street tree, with cut branches gathered on the ground below.",
        "credit_html": 'Photo: Sarbjit Bahga, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener noreferrer">CC BY-SA 4.0</a>, via <a href="https://commons.wikimedia.org/wiki/File:Pruning_of_trees_in_Chandigarh.jpg" target="_blank" rel="noopener noreferrer">Wikimedia Commons</a>.',
    },
    "power-lines-hedges-and-brush-disposal": {
        "src": "assets/hero-tree-trimming.webp", "kind": "photo",
        "alt": "A tree-trimming crew with a chipper and bucket truck beside a wooded lot.",
        "credit_html": 'Photo: Connor Williams, <a href="https://creativecommons.org/licenses/by/2.0/" target="_blank" rel="noopener noreferrer">CC BY 2.0</a>, via <a href="https://commons.wikimedia.org/wiki/File:Tree_Trimming_Crew.jpg" target="_blank" rel="noopener noreferrer">Wikimedia Commons</a>.',
    },
    "clear-brush-without-a-dump-trailer": {
        "src": "assets/scene-clear-brush.webp", "kind": "photo",
        "alt": "A tractor bucket before and after fitting clamp-on debris forks, with a cut branch in the forks.",
        "credit_html": "Cover image from the GARVEE woodland guide reference.",
    },
    "storm-cleanup-sort-and-stop": {
        "src": "assets/hero-logs.webp", "kind": "photo",
        "alt": "Freshly cut logs stacked along a woodland edge.",
        "credit_html": "GARVEE illustrative photo.",
    },
    "loading-logs-and-hand-tools": {
        "src": "assets/scene-roll-logs.webp", "kind": "photo",
        "alt": "A red cant hook gripping a pine log on the forest floor.",
        "credit_html": "Cover image from the GARVEE woodland guide reference.",
    },
    "choosing-a-log-splitter": {
        "src": "assets/scene-split-firewood.webp", "kind": "photo",
        "alt": "A hydraulic log splitter biting into a pine round in a grassy clearing.",
        "credit_html": "Cover image from the GARVEE woodland guide reference.",
    },
    "after-the-last-split": {
        "src": "assets/hero-firewood.webp", "kind": "photo",
        "alt": "A tightly stacked pile of split firewood.",
        "credit_html": "GARVEE illustrative photo.",
    },
}
PRODUCT_COVER_CODE = {"from-stump-to-grade": "PHO_119VZ8VK", "logs-to-lumber-mill-buck-and-dry": "PHO_12AI01SC"}


def guide_cover(g):
    if g["slug"] in PHOTO_COVERS:
        return dict(PHOTO_COVERS[g["slug"]])
    code = PRODUCT_COVER_CODE.get(g["slug"]) or (g["skus"][0] if g["skus"] else None)
    assert code in CATALOG, (g["slug"], code)
    p = CATALOG[code]
    return {"src": p["image"], "kind": "product", "alt": p["name"], "credit_html": "GARVEE product image.", "code": code}


for _g in BLOG_GROUPS:
    _g["cover"] = guide_cover(_g)
BLOG_OUT = HERE / "blog.html"
BLOG_DIR = HERE / "blog"
BLOG_DIR.mkdir(exist_ok=True)
for _old in BLOG_DIR.glob("*.html"):
    _old.unlink()

# Reuse the main Safety & local rules content so the blog carries the same source text.
SAFETY_RULE_BLOCKS = re.findall(r'<article class="safety-rule[^>]*>.*?</article>', safety_html, re.S)
SAFETY_LEDE_HTML = re.search(r'<p class="safety-lede">.*?</p>', safety_html, re.S).group(0)
SAFETY_BOX_HTML = re.search(r'<p class="safety-disclaimer-box">.*?</p>', safety_html, re.S).group(0)
SAFETY_SOURCES_HTML = re.search(r'<p class="safety-sources">.*?</p>', safety_html, re.S).group(0)
SAFETY_DISCLAIMER_HTML = re.search(r'<p class="safety-disclaimer">.*?</p>', safety_html, re.S).group(0)
assert len(SAFETY_RULE_BLOCKS) == 4, len(SAFETY_RULE_BLOCKS)


def clip_text(text, n=156):
    if len(text) <= n:
        return text
    return text[:n].rsplit(" ", 1)[0].rstrip(" ,;.") + "…"


def ld_json(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1).replace("</", "<\\/")


def render_blog_filters():
    out = ['          <button class="filter-btn is-active" type="button" data-stage="all" aria-pressed="true">All guides <span class="fcount">' + str(len(BLOG_GROUPS)) + '</span></button>']
    for st in STAGES:
        n = len(GUIDES_BY_STAGE[st["slug"]])
        out.append(
            '          <button class="filter-btn" type="button" data-stage="' + st["slug"] + '" aria-pressed="false">'
            '<span class="fnum">' + st["num"] + '</span> ' + esc(st["name"]) + ' <span class="fcount">' + str(n) + '</span></button>'
        )
    return "\n".join(out)


def story_card(g):
    count = g["productCount"]
    pcount = "no product pick" if count == 0 else (str(count) + " GARVEE tool" + ("" if count == 1 else "s"))
    href = guide_url(g)
    cov = g["cover"]
    return (
        '<article class="story-card" data-stages="' + " ".join(g["stages"]) + '" data-order="' + str(g["order"]) + '">\n'
        '  <a class="story-media ' + ("photo" if cov["kind"] == "photo" else "product") + '" href="' + href + '" tabindex="-1" aria-hidden="true">'
        '<img src="' + esc(cov["src"]) + '" width="800" height="500" loading="lazy" alt="' + esc(cov["alt"]) + '"></a>\n'
        '  <div class="story-body">\n'
        '    <p class="story-stage">' + esc(g["stageKicker"]) + '</p>\n'
        '    <h2><a href="' + href + '">' + esc(g["title"]) + '</a></h2>\n'
        '    <p class="story-dek">' + esc(g["dek"]) + '</p>\n'
        '    <div class="story-meta"><span>' + str(g["scenarioCount"]) + ' questions · ' + pcount + '</span>'
        '<a class="read" href="' + href + '">Read field guide <span aria-hidden="true">→</span></a></div>\n'
        '  </div>\n'
        '</article>'
    )

def article_products(g):
    if not g["skus"]:
        return (
            '<section class="rec-section" id="tools" aria-labelledby="tools-heading">\n'
            '  <div class="rec-heading"><h2 id="tools-heading">Tools for this guide</h2></div>\n'
            '  <p class="no-rec">No direct GARVEE tool pick for these questions—this guide is about method and judgment. '
            '<a href="../products.html#catalog">Browse the GARVEE clearing catalog →</a></p>\n'
            '</section>'
        )
    cards = []
    for code in g["skus"]:
        p = CATALOG[code]
        avail = p.get("available")
        if avail is True:
            stock = '<span class="rec-stock in">In stock online</span>'
        elif avail is False:
            stock = '<span class="rec-stock out">Check availability</span>'
        else:
            stock = '<span class="rec-stock out">Currently unavailable</span>'
        spec = OLD_SPEC.get(code) or p.get("shortSpec", "")
        rec_alt = ''
        if avail is False:
            rec_alt = '<a class="rec-alt" href="../products.html?stage=' + p["stage"] + '&instock=1#catalog">See in-stock ' + esc(STAGE_NAME[p["stage"]]) + ' options →</a>'
        cards.append(
            '<article class="rec-card" id="tool-' + code + '">\n'
            '  <a class="rec-media" href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer" aria-label="View ' + esc(p["name"]) + ' on GARVEE">'
            '<img src="../assets/products/' + p["image"].split("/")[-1] + '" width="420" height="420" loading="lazy" alt="' + esc(p["name"]) + '"></a>\n'
            '  <div class="rec-body">\n'
            '    <p class="rec-family">' + esc(p["family"]) + '</p>\n'
            '    <h3 class="rec-name"><a href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer">' + esc(p["name"]) + '</a></h3>\n'
            '    <p class="rec-spec">' + esc(spec) + '</p>' + rec_alt + '\n'
            '    <div class="rec-bottom"><span class="rec-price">' + usd(p["priceCents"]) + '</span>'
            '<a class="rec-mini" href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer" aria-label="View ' + esc(p["name"]) + ' on GARVEE"><strong>View product ↗</strong>' + stock + '</a></div>\n'
            '  </div>\n'
            '</article>'
        )
    count = len(g["skus"])
    return (
        '<section class="rec-section" id="tools" aria-labelledby="tools-heading">\n'
        '  <div class="rec-heading"><h2 id="tools-heading">Tools for this guide</h2><span>' + str(count) + ' GARVEE ' + ('tool' if count == 1 else 'tools') + '</span></div>\n'
        '  <div class="rec-grid">\n' + "\n".join(cards) + '\n  </div>\n'
        '  <p class="rec-note">Fit depends on your bucket, mount and load. Confirm the current specification and availability on the product page.</p>\n'
        '</section>'
    )


def article_topic_html(sc):
    checks_html = "\n".join('        <li>' + esc(x) + '</li>' for x in sc["checks"])
    details_html = "\n".join('      <p>' + esc(x) + '</p>' for x in sc["details"])
    pick_html = ''
    if sc["skus"]:
        picks = "\n".join(
            '    <a class="topic-pick" href="#tool-' + c + '">'
            '<span class="topic-pick-name">' + esc(CATALOG[c]["name"]) + '</span></a>'
            for c in sc["skus"]
        )
        pick_html = '\n    <div class="topic-picks"><p class="topic-picks-label">Tools for this question</p>\n' + picks + '\n    </div>'
    return (
        '<section class="topic-block" id="topic-' + sc["id"] + '" aria-labelledby="topic-title-' + sc["id"] + '">\n'
        '  <h3 id="topic-title-' + sc["id"] + '">' + esc(sc["title"]) + '</h3>\n'
        '  <div class="answer-box">\n'
        '    <p>' + esc(sc["answer"]) + '</p>\n'
        '  </div>\n'
        '  <div class="topic-detail">\n' + details_html + '\n  </div>\n'
        '  <h4>What to check</h4>\n'
        '  <ul class="article-checks">\n' + checks_html + '\n  </ul>' + pick_html + '\n'
        '</section>'
    )

def article_topics_html(g):
    return "\n\n".join(article_topic_html(sc) for sc in g["scenarioObjs"])


def article_toc_html(g):
    links = "\n".join(
        '    <li><a href="#topic-' + sc["id"] + '">' + esc(sc["title"]) + '</a></li>'
        for sc in g["scenarioObjs"]
    )
    return (
        '<nav class="article-toc" aria-label="In this guide">\n'
        '  <div class="article-jumps"><a href="#situations">Start with your situation</a>'
        '<a href="#article-compare">Compare products</a>'
        '<a href="#field-questions">Field questions</a>'
        '<a href="#so-sources">Sources</a></div>\n'
        '  <details class="article-question-index"><summary>Jump to a question</summary>'
        '<ol>\n' + links + '\n  </ol></details>\n'
        '</nav>'
    )


def article_situations_html(g):
    pairs = "\n".join(
        '    <div><dt>' + esc(condition) + '</dt><dd>' + esc(decision)
        + ' <a href="#topic-' + esc(topic) + '">' + esc(link_text) + '</a></dd></div>'
        for condition, decision, topic, link_text in g["situations"]
    )
    return (
        '<section class="article-situations" aria-labelledby="situations">\n'
        '<h2 id="situations">Start with your situation</h2>\n'
        '<dl>\n' + pairs + '\n</dl></section>'
    )


def article_intro_html(g):
    return "\n".join('      <p>' + esc(x) + '</p>' for x in g["intro"])


def article_related(g):
    pool = [x for x in GUIDES_BY_STAGE[g["stage"]] if x["slug"] != g["slug"]][:3]
    if not pool:
        return ""
    links = "\n".join(
        '        <a href="' + x["slug"] + '.html">' + esc(x["linkTitle"]) + '</a>'
        for x in pool
    )
    return (
        '\n        <div class="rail-related"><p class="eyebrow">More in this stage</p>\n' + links + '\n        </div>\n'
    )


def article_safety_html(g):
    alerts = []
    seen = set()
    for slug in g["stages"]:
        for a in STAGE_BY_SLUG[slug]["alerts"]:
            if a["title"] not in seen:
                seen.add(a["title"])
                alerts.append(a)
    alert_block = ''
    if alerts:
        alert_block = '\n  <h3 class="safety-subhead">Stage-specific notes</h3>\n' + render_alerts(alerts) + '\n'
    rules_html = "\n".join(SAFETY_RULE_BLOCKS)
    return (
        '<section class="article-safety" aria-labelledby="safety-heading">\n'
        '  <p class="eyebrow">Before you cut, dig or burn</p>\n'
        '  <h2 id="safety-heading">Safety &amp; local rules.</h2>\n'
        '  ' + SAFETY_LEDE_HTML + '\n'
        '  <details class="article-safety-primer"><summary>General safety and local rules</summary>'
        '<div class="safety-rules safety-primer">\n' + rules_html + '\n  </div></details>\n'
        '  ' + SAFETY_BOX_HTML + '\n'
        + alert_block +
        '  ' + SAFETY_SOURCES_HTML + '\n'
        '  ' + SAFETY_DISCLAIMER_HTML + '\n'
        '  <p class="safety-more">Looking for the main section? <a href="../index.html#safety">Open Safety &amp; local rules in the guide →</a> · <a href="../index.html#faq">safety answers in the FAQ →</a></p>\n'
        '</section>'
    )


def article_words(g):
    parts = [g["searchTitle"], g["dek"], g["takeaway"], g["decisionLimit"]["text"]] + g["intro"]
    for condition, decision, _, _ in g["situations"]:
        parts += [condition, decision]
    for sc in g["scenarioObjs"]:
        parts += [sc["title"], sc["answer"], " ".join(sc["checks"]), " ".join(sc["details"])]
    for slug in g["stages"]:
        parts += [a["text"] for a in STAGE_BY_SLUG[slug]["alerts"]]
    return len(" ".join(parts).split())


def article_json(g):
    sections = " / ".join(STAGE_NAME[s] for s in g["stages"])
    return {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": g["searchTitle"],
        "description": clip_text(g["description"], 280),
        "datePublished": "2026-12-15",
        "dateModified": "2026-12-15",
        "inLanguage": "en-US",
        "author": {"@type": "Organization", "name": "GARVEE Editorial Team"},
        "publisher": {"@type": "Organization", "name": "GARVEE", "url": "https://www.garvee.com/"},
        "articleSection": sections,
        "wordCount": article_words(g),
        "keywords": [STAGE_NAME[s] for s in g["stages"]] + ["brush clearing", "log handling", "GARVEE"],
    }


def article_cover_html(g):
    cov = g["cover"]
    if cov["kind"] == "photo":
        return (
            '<figure class="article-cover article-cover-photo">'
            '<img src="../' + cov["src"] + '" width="1600" height="900" fetchpriority="high" alt="' + esc(cov["alt"]) + '">'
            '<figcaption>' + cov["credit_html"] + '</figcaption></figure>'
        )
    first = PRODUCT_COVER_CODE.get(g["slug"]) or g["skus"][0]
    codes = [first] + [c for c in g["skus"] if c != first][:2]
    imgs = "\n".join(
        '<img src="../' + CATALOG[c]["image"] + '" width="520" height="360" loading="eager" alt="' + esc(CATALOG[c]["name"]) + '">'
        for c in codes
    )
    return (
        '<figure class="article-cover article-cover-products">'
        '<div class="article-cover-grid count-' + str(len(codes)) + '">' + imgs + '</div>'
        '<figcaption>GARVEE tools for this guide. Product photos from garvee.com.</figcaption></figure>'
    )


def blog_feature_html():
    g = next(x for x in BLOG_GROUPS if x["slug"] == "clear-brush-without-a-dump-trailer")
    cov = g["cover"]
    return (
        '<a class="blog-feature" href="' + guide_url(g) + '">'
        '<img src="' + esc(cov["src"]) + '" width="900" height="560" fetchpriority="high" alt="' + esc(cov["alt"]) + '">'
        '<span class="blog-feature-copy"><span class="blog-feature-label">Featured field guide</span>'
        '<span class="blog-feature-title">' + esc(g["title"]) + '</span>'
        '<span class="blog-feature-meta">' + str(g["scenarioCount"]) + ' questions · read the guide <span aria-hidden="true">→</span></span></span>'
        '</a>'
    )


blog_filters_html = render_blog_filters()
blog_cards_html = "\n".join(story_card(g) for g in BLOG_GROUPS)
BLOG_TITLE = "Brush & Log Clearing Field Guides by Stage | GARVEE Blog"
BLOG_DESC = "Practical field guides for brush and log clearing: fitting attachments, pruning, storm cleanup, stumps, moving logs, splitting wood and firewood storage."
BLOG_JSON_LD = ld_json({
    "@context": "https://schema.org", "@type": "Blog",
    "name": "GARVEE Brush & Log Clearing Field Guides",
    "description": BLOG_DESC, "inLanguage": "en-US",
    "publisher": {"@type": "Organization", "name": "GARVEE", "url": "https://www.garvee.com/"},
    "blogPost": [
        {"@type": "BlogPosting", "headline": g["searchTitle"], "description": g["description"], "url": guide_url(g)} for g in BLOG_GROUPS
    ],
})
blog_tokens = {
    "__ROOT__": "", "__BLOG_TITLE__": esc(BLOG_TITLE), "__BLOG_DESC__": esc(BLOG_DESC),
    "__BLOG_JSON_LD__": BLOG_JSON_LD, "__BLOG_FILTERS__": blog_filters_html,
    "__BLOG_CARDS__": blog_cards_html, "__N_GUIDES__": str(len(BLOG_GROUPS)),
    "__BLOG_FEATURE__": blog_feature_html(),
}
blog_text = (HERE / "template-blog.html").read_text(encoding="utf-8")
for k, v in blog_tokens.items():
    blog_text = blog_text.replace(k, v)
left = sorted(set(re.findall(r"__[A-Z0-9_]+__", blog_text)))
if left:
    raise SystemExit("Unresolved in blog index: " + repr(left))
BLOG_OUT.write_text(blog_text, encoding="utf-8")
print("built", BLOG_OUT.name, "%.1f KB" % (BLOG_OUT.stat().st_size / 1024))

article_tpl = (HERE / "template-article.html").read_text(encoding="utf-8")
SO_BLOCK_DIR = CONTENT / "so-blocks"
SPLITTER_TABLE = {
    "PHO_33VU45B3": ("18.7 in", "8.0 in", "36.25 in"),
    "PHO_33VUEB66": ("18.7 in", "8.0 in", "37 in"),
    "PTH_33PC2DCI": ("18 in", "8.0 in", "37 in"),
    "PTH_33PCIC5K": ("18 in", "8.0 in", "37 in"),
    "PTH_33PCZPEJ": ("18 in", "8.0 in", "37 in"),
    "PTH_33PC9KZ2": ("17.7 in", "7.9 in", "37 in"),
    "PTH_33PCG6TD": ("17.7 in", "7.9 in", "37 in"),
    "PTH_33PCJ57Y": ("17.7 in", "7.9 in", "37 in"),
    "MPG_35B7TNR6": ("Not listed", "Not listed", "36.22 in"),
    "PHO_33VU7FVJ": ("Not listed", "Not listed", "37 in"),
}


SPLITTER_PICKS = [
    ("PHO_33VU45B3", "12-Ton Manual Log Splitter", "18.7 in. listed length limit", [
        "18.7 in. max log length × 8 in. max diameter",
        "36.25 in. handle · built-in log cradle · two-speed pump",
        "Spring-assisted return",
    ], "The lowest-priced listing that covers the full 18.7 × 8 in. envelope."),
    ("PHO_33VUEB66", "12-Ton Log Splitter, Spring Return", "More handle reach", [
        "Same 18.7 × 8 in. listed maximum",
        "37 in. handle — 0.75 in. longer than the $249.99 model",
        "Listing does not mention a log cradle",
    ], "Both descriptions mention spring-assisted return; the $2 step is about handle reach."),
    ("PTH_33PCIC5K", "12-Ton Log Splitter with Log Cradle", "18 in. listed length limit with cradle", [
        "18 in. max log length × 8 in. max diameter",
        "Built-in log cradle · 37 in. handle",
        "Two-speed pump · spring-loaded return",
    ], "Saves $4 versus the 18.7 in. pair; three listings share this 18 × 8 in. limit at $245.99."),
    ("PTH_33PC9KZ2", "12-Ton Manual Hydraulic, 17.7 in.", "Lowest price — smaller rounds only", [
        "17.7 in. max log length × 7.9 in. max diameter",
        "37 in. handle · dual-speed pump · spring-loaded return",
        "Tied for the lowest price at $242.99",
    ], "Only a fit if your largest round is 17.7 in. long and 7.9 in. across. Do not give those up without measuring."),
]


def splitter_picks_html():
    cards = []
    for code, display_name, tag, points, note in SPLITTER_PICKS:
        p = CATALOG[code]
        points_html = "".join('<li>' + esc(x) + '</li>' for x in points)
        cards.append(
            '<article class="so-pick" data-code="' + code + '">'
            '<a class="so-pick-media" href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer" aria-label="View ' + esc(display_name) + ' on GARVEE">'
            '<img src="../assets/products/' + code + '.webp" width="520" height="520" alt="' + esc(display_name) + '"></a>'
            '<div class="so-pick-body">'
            '<p class="so-pick-tag">' + esc(tag) + '</p>'
            '<h3><a href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer">' + esc(display_name) + '</a></h3>'
            '<p class="so-pick-price">' + usd(p["priceCents"]) + '</p>'
            '<ul class="so-pick-points">' + points_html + '</ul>'
            '<p class="so-pick-note">' + esc(note) + '</p>'
            '<a class="so-pick-link" href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer">View product <span aria-hidden="true">↗</span></a>'
            '</div></article>'
        )
    return '<div class="so-pick-grid">' + "".join(cards) + '</div>'


def splitter_table_html():
    rows = []
    for code in SPLITTER_TABLE:
        p = CATALOG[code]
        length, dia, handle = SPLITTER_TABLE[code]
        unk = ' class="so-unknown"' if length == "Not listed" or dia == "Not listed" else ''
        rows.append(
            '<tr data-code="' + code + '">'
            '<th scope="row"><a href="' + esc(p["url"]) + '" target="_blank" rel="noopener noreferrer">' + esc(p["name"]) + '</a>'
            '<span class="so-table-code">' + code + '</span></th>'
            '<td>' + usd(p["priceCents"]) + '</td>'
            '<td' + unk + '>' + esc(length) + '</td>'
            '<td' + unk + '>' + esc(dia) + '</td>'
            '<td>' + esc(handle) + '</td></tr>'
        )
    return (
        '<div class="so-table-wrap" role="region" aria-label="GARVEE 12-ton log splitter size and price comparison" tabindex="0">'
        '<table class="so-table"><caption>All ten GARVEE 12-ton manual log splitters, ordered by listed max log length. Not listed is not an unlimited size.</caption>'
        '<thead><tr><th scope="col">Model</th><th scope="col">Price</th><th scope="col">Max log length</th><th scope="col">Max diameter</th><th scope="col">Handle</th></tr></thead>'
        '<tbody>' + "\n".join(rows) + '</tbody></table></div>'
    )


def so_block_html(g):
    p = SO_BLOCK_DIR / (g["slug"] + ".html")
    if not p.exists():
        return ""
    html = p.read_text(encoding="utf-8")
    if "{{SPLITTER_TABLE}}" in html:
        html = html.replace("{{SPLITTER_TABLE}}", splitter_table_html())
    if "{{SPLITTER_PICKS}}" in html:
        html = html.replace("{{SPLITTER_PICKS}}", splitter_picks_html())
    markers = set(re.findall(r"<!--\s*claim:([A-Za-z0-9_]+)\s*-->", html))
    if markers:
        ledger = json.loads(p.with_suffix(".claims.json").read_text(encoding="utf-8"))
        confirmed = {
            claim["id"] for claim in ledger["claims"]
            if claim.get("verification", {}).get("status") == "confirmed"
        }
        if markers - confirmed:
            raise ValueError(f"{g['slug']}: unpublished or unverified claims: {sorted(markers - confirmed)}")
    # Keep per-article comparison IDs available to existing deep links.
    return html.replace('<div class="so-compare-head">', '<div class="so-compare-head" id="article-compare">', 1)


for g in BLOG_GROUPS:
    st = STAGE_BY_SLUG[g["stage"]]
    limit = g["decisionLimit"]
    atokens = {
        "__ROOT__": "../",
        "__TITLE_TAG__": esc(g["searchTitle"] + " | GARVEE"),
        "__META_DESC__": esc(clip_text(g["description"], 156)),
        "__JSON_LD__": ld_json(article_json(g)),
        "__STAGE_KICKER__": esc(g["stageKicker"]),
        "__STAGE_CRUMB__": esc("Stage " + st["num"] + " · " + st["name"]),
        "__STAGE_NUM__": st["num"], "__STAGE_NAME__": esc(st["name"]), "__STAGE_SLUG__": st["slug"],
        "__STAGE_LEDE__": esc(st["lede"]),
        "__STAGE_GUIDE_COUNT__": str(len(GUIDES_BY_STAGE[st["slug"]])),
        "__STAGE_PRODUCT_COUNT__": str(STAGE_TOTALS[st["slug"]]),
        "__H1__": esc(g["searchTitle"]), "__DEK__": esc(g["dek"]), "__TAKEAWAY__": esc(g["takeaway"]),
        "__DECISION_LIMIT__": esc(limit["text"]),
        "__LIMIT_SOURCE_ID__": esc(limit["source"]), "__LIMIT_SOURCE_LABEL__": esc(limit["label"]),
        "__COVER_HTML__": article_cover_html(g), "__INTRO_HTML__": article_intro_html(g), "__TOC_HTML__": article_toc_html(g),
        "__SITUATIONS_HTML__": article_situations_html(g),
        "__SO_BLOCK_HTML__": so_block_html(g),
        "__TOPICS_HTML__": article_topics_html(g), "__PRODUCTS_HTML__": article_products(g),
        "__SAFETY_HTML__": article_safety_html(g), "__RELATED_HTML__": article_related(g),
    }
    text = article_tpl
    for k, v in atokens.items():
        text = text.replace(k, v)
    left = sorted(set(re.findall(r"__[A-Z0-9_]+__", text)))
    if left:
        raise SystemExit("Unresolved in article " + g["slug"] + ": " + repr(left))
    (BLOG_DIR / (g["slug"] + ".html")).write_text(text, encoding="utf-8")
print("built", len(BLOG_GROUPS), "merged field guides in blog/")

# Independent five-step layout built from the existing catalog and field guides.
def five_step_image(ref):
    if ref in GUIDE_BY_SLUG:
        return GUIDE_BY_SLUG[ref]["cover"]
    product = CATALOG[ref]
    return {
        "src": product["image"], "kind": "product",
        "alt": product["name"], "credit_html": "GARVEE product photo.",
    }


def five_step_img(cover, *, decorative=False):
    kind = ' class="product-photo"' if cover["kind"] == "product" else ""
    alt = "" if decorative else cover["alt"]
    loading = "" if decorative else ' loading="lazy"'
    return '<img' + kind + loading + ' src="' + esc(cover["src"]) + '" alt="' + esc(alt) + '">'


GUIDE_CATALOG = {**CATALOG, **json.loads((CONTENT / "guide-products.json").read_text(encoding="utf-8"))}


def guide_price(product):
    cents = product.get("priceCents")
    return usd(cents) if cents is not None else "See listing"


def five_step_product(code, name, *, shortlist=False):
    product = GUIDE_CATALOG[code]
    _, _, spec, _ = BUYING_OPTIONS[code]
    url = esc(product["url"])
    action = "View product" if product.get("available") is True else "Check availability"
    save = ('<button type="button" class="save-button" data-save="' + esc(code)
            + '" aria-pressed="false">Save to shortlist</button>') if shortlist else ''
    return (
        '<article class="product" data-sku="' + esc(code) + '">'
        '<a class="product-media" href="' + url + '" aria-label="View ' + esc(name) + '">'
        '<img src="' + esc(product["image"]) + '" width="420" height="420" loading="lazy" alt=""></a>'
        '<div class="product-copy">'
        '<p class="product-name">' + esc(name) + '</p>'
        '<p class="product-spec">' + esc(spec) + '</p>'
        '<div class="product-bottom"><p class="product-price">' + guide_price(product) + '</p>'
        '<a class="product-action" href="' + url + '" aria-label="' + action + ': ' + esc(name) + '">'
        + action + ' <span aria-hidden="true">→</span></a></div>' + save + '</div></article>'
    )


def guide_product_names():
    names = {code: product["name"] for code, product in GUIDE_CATALOG.items()}
    names.update({code: name for stage in STAGES for code, name, _, _ in stage["picks"]})
    return names


def scene_sku_note(scene):
    if "skuNote" not in scene:
        return ""
    label, note = scene["skuNote"]
    return '<div class="sku-note"><strong>' + esc(label) + '</strong><p>' + esc(note) + '</p></div>'


def gallery_image_html(photo):
    return '<img loading="lazy" src="' + esc(photo["url"]) + '" alt="' + esc(photo["alt"]) + '">'


def gallery_credit_html(photo):
    return '<figcaption><a href="' + esc(photo["listing"]) + '">GARVEE product gallery</a></figcaption>'


def scene_video_link_html(video, *, thumbnail=False):
    if not video.get("link"):
        return ""
    poster = '<img loading="lazy" src="' + esc(video["poster"]) + '" alt="">' if thumbnail else ""
    return (
        '<a class="scene-video-link" href="' + esc(video["link"]) + '">'
        + poster + '<span>' + esc(video["title"]) + ' <span aria-hidden="true">↗</span></span></a>'
    )


def five_step_scene(scene, names, *, banner=False):
    codes = scene["products"]
    figure = ""
    if not banner:
        media = five_step_image(scene["image"])
        photo = scene["media"]["photo"]
        if photo.get("url"):
            figure = '<figure class="scene-image gallery-photo">' + gallery_image_html(photo) + gallery_credit_html(photo) + '</figure>'
        elif all(GUIDE_CATALOG[code]["image"] != media["src"] for code in codes):
            credit = media["credit_html"]
            caption = '<figcaption>' + credit + '</figcaption>' if '<a ' in credit else ''
            figure = '<figure class="scene-image">' + five_step_img(media) + caption + '</figure>'

    cards = "\n".join(five_step_product(code, names[code]) for code in codes)
    products = '<div class="products" aria-label="Tools to compare">\n' + cards + '\n</div>' if cards else ""
    notes = scene["checks"] + [[names[code], BUYING_OPTIONS[code][3]] for code in codes]
    checks = "\n".join(
        '<div><dt>' + esc(label) + '</dt><dd>' + esc(text) + '</dd></div>'
        for label, text in notes
    )
    related = "\n".join(
        '<a href="' + esc(guide_url(GUIDE_BY_SLUG[slug])) + '">'
        + esc(GUIDE_BY_SLUG[slug]["searchTitle"]) + ' <span aria-hidden="true">↗</span></a>'
        for slug in scene["guides"]
    )
    if scene.get("relatedStep"):
        related += '\n<a href="#step-' + esc(scene["relatedStep"]) + '">Review loader and attachment fit <span aria-hidden="true">→</span></a>'
    scene_media = scenario_media_html(scene, heading_level=5) if banner else scene_video_link_html(scene["media"]["video"])
    return (
        '<article class="scene">\n'
        '<div class="scene-header' + (' has-photo' if figure else '') + '">'
        '<div class="scene-copy">' + ('<h4>' + esc(scene["title"]) + '</h4>' if scene.get("title") else '')
        + '<p class="scene-intro">' + esc(scene["description"]) + '</p>'
        '<details class="fit-details"><summary>What to check</summary>\n'
        '<dl class="scene-checks">\n' + checks + '\n</dl></details></div>'
        + figure + '</div>\n' + products + scene_sku_note(scene)
        + scene_media + '\n'
        '<nav class="scene-guides" aria-label="Related field guides">\n' + related + '\n</nav>\n</article>'
    )


def build_five_step_guide(*, banner=False):
    steps = json.loads((CONTENT / "five-step-guide.json").read_text(encoding="utf-8"))
    names = guide_product_names()
    step_cards = []
    panels = []
    for number, step in enumerate(steps, 1):
        anchor = "step-" + esc(step["id"])
        label = str(number) + ". " + esc(step["name"])
        summary = '<p class="step-summary">' + esc(step["summary"]) + '</p>\n' if step.get("summary") else ''
        step_cards.append(
            '<a class="step-link" href="#' + anchor + '">'
            + five_step_img(five_step_image(step["image"]), decorative=True)
            + '<strong>' + label + '</strong></a>'
        )
        panels.append(
            '<section class="step-panel" id="' + anchor + '" aria-labelledby="' + anchor + '-title">'
            '<h3 id="' + anchor + '-title">' + label + '</h3>\n'
            + summary
            + "\n".join(five_step_scene(scene, names, banner=banner) for scene in step["scenes"]) + '\n</section>'
        )

    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Woodland clearing buying guide",
        "numberOfItems": len(steps),
        "itemListElement": [
            {"@type": "ListItem", "position": n, "name": step["name"], "url": "#step-" + step["id"]}
            for n, step in enumerate(steps, 1)
        ],
    }
    template = (HERE / "template-five-step.html").read_text(encoding="utf-8")
    if banner:
        slug = "five-step-guide-previous"
        route = "guide-five-step-previous.html"
        hero_copy = '    <h1 id="hero-title"><span>Clear the brush.</span> <span>Make more of every log.</span></h1>'
    else:
        slug = "five-step-guide"
        route = "guide-five-step.html"
        hero_copy = (
            '    <div class="hero-copy">\n'
            '      <h1 id="hero-title">Clear the brush. Make more of every log.</h1>\n'
            '      <a class="primary-action" href="#guide">Find your step <span aria-hidden="true">↓</span></a>\n'
            '    </div>'
        )
    html = (template.replace("__FIVE_SCHEMA__", ld_json(schema))
            .replace("__FIVE_STYLESHEET__", slug + ".css")
            .replace("__FIVE_HERO_COPY__", hero_copy)
            .replace("__CHECKED__", esc(CHECKED))
            .replace("__STEP_CARDS__", "\n".join(step_cards))
            .replace("__STEP_PANELS__", "\n\n".join(panels)))
    (HERE / route).write_text(html, encoding="utf-8")
    print("built " + route)


def scenario_media_html(scene, *, heading="Scene media", heading_level=4):
    media = scene["media"]
    photo = media["photo"]
    if photo.get("url"):
        visual = '<figure class="scenario-photo gallery-photo">' + gallery_image_html(photo) + gallery_credit_html(photo) + '</figure>'
    elif photo.get("source"):
        cover = five_step_image(photo["source"])
        credit = cover["credit_html"]
        caption = '<figcaption>' + credit + '</figcaption>' if '<a ' in credit else ''
        visual = '<figure class="scenario-photo">' + five_step_img(cover) + caption + '</figure>'
    else:
        visual = ('<div class="media-needed"><strong>Photo needed</strong><p>'
                  + esc(photo["needed"]) + '</p></div>')

    video = media["video"]
    if video.get("link"):
        visual += (
            '<figure class="scene-video">' + scene_video_link_html(video, thumbnail=True)
            + '<figcaption><a href="' + esc(video["listing"]) + '">GARVEE product video</a></figcaption></figure>'
        )
    elif video.get("source"):
        visual += ('<video class="scenario-video" controls preload="metadata" src="' + esc(video["source"]) + '">'
                   '<a href="' + esc(video["source"]) + '">Open video</a></video>')
    else:
        visual += ('<div class="media-needed"><strong>Video needed</strong><p>'
                   + esc(video["needed"]) + '</p></div>')
    return (
        '<section class="scenario-materials">'
        + f'<h{heading_level}>' + esc(heading) + f'</h{heading_level}>'
        '<div class="scenario-media-grid">' + visual + '</div></section>'
    )


build_five_step_guide()
build_five_step_guide(banner=True)


def scenario_reading_html(keys):
    links = []
    for key in keys:
        guide = GUIDE_BY_SLUG[key]
        links.append(
            '<a class="scenario-reading-card" href="' + esc(guide_url(guide)) + '">'
            '<strong>' + esc(guide["searchTitle"]) + '</strong>'
            '<span>' + esc(guide["dek"]) + '</span>'
            '<span class="scenario-read-action">Read guide <span aria-hidden="true">→</span></span></a>'
        )
    return (
        '<nav class="scenario-reading" aria-label="Related field guides">'
        '<h4>Related field guides</h4><div class="scenario-reading-grid">'
        + "\n".join(links) + '</div></nav>'
    )


def scenario_job_html(scene, scene_id, names):
    codes = scene["products"]
    options = "\n".join(five_step_product(code, names[code], shortlist=True) for code in codes)
    cards = '<div class="products" aria-label="Tools to compare">\n' + options + '\n</div>' if options else ""
    checks = scene["checks"] + [[names[code], BUYING_OPTIONS[code][3]] for code in codes]
    checks_html = "\n".join(
        '<div><dt>' + esc(label) + '</dt><dd>' + esc(value) + '</dd></div>'
        for label, value in checks
    )
    return (
        '<article class="job-scene" id="' + scene_id + '">'
        + ('<h3>' + esc(scene["title"]) + '</h3>' if scene.get("title") else '')
        + '<p>' + esc(scene["description"]) + '</p>'
        '<details class="scene-specification"><summary>Check fit and limits</summary><dl>' + checks_html + '</dl></details>'
        + cards + scene_sku_note(scene) + scenario_media_html(scene) + scenario_reading_html(scene["guides"]) + '</article>'
    )


def build_scenario_guide():
    steps = json.loads((CONTENT / "five-step-guide.json").read_text(encoding="utf-8"))
    names = guide_product_names()
    rail = []
    panels = []
    items = []
    for n, step in enumerate(steps, 1):
        step_id = "job-" + esc(step["id"])
        summary = '<p>' + esc(step["summary"]) + '</p>' if step.get("summary") else ''
        scene_ids = [step_id + "-" + str(i) for i in range(1, len(step["scenes"]) + 1)]
        next_id = "job-" + esc(steps[n]["id"]) + "-1" if n < len(steps) else "shortlist"
        label = str(n) + ". " + esc(step["name"])
        rail.append(
            '<a class="scenario-step-link" href="#' + scene_ids[0] + '" data-step="' + step_id + '">'
            + five_step_img(five_step_image(step["image"]), decorative=True) + '<span>' + label + '</span></a>'
        )
        scene_panels = "\n".join(
            scenario_job_html(scene, scene_id, names)
            for scene_id, scene in zip(scene_ids, step["scenes"])
        )
        next_label = "Next step" if n < len(steps) else "Review your shortlist"
        panels.append(
            '<section class="scenario-step" id="' + step_id + '" aria-labelledby="' + step_id + '-title">'
            '<h2 id="' + step_id + '-title">' + label + '</h2>' + summary
            + scene_panels
            + '<div class="scenario-next"><a href="#guide">Back to steps</a><a href="#' + next_id + '">' + next_label
            + ' <span aria-hidden="true">→</span></a></div></section>'
        )
        items.append({"@type": "ListItem", "position": n, "name": step["name"], "url": "#" + scene_ids[0]})

    faq = "\n".join(
        '<details><summary>' + esc(FAQ[i][0]) + '</summary><p>' + esc(FAQ[i][1]) + '</p></details>'
        for i in (2, 1, 9)
    )
    schema = {"@context": "https://schema.org", "@type": "ItemList",
              "name": "Woodland clearing by job", "numberOfItems": len(items), "itemListElement": items}
    template = (HERE / "template-scenario-guide.html").read_text(encoding="utf-8")
    html = (template.replace("__SCENARIO_SCHEMA__", ld_json(schema))
            .replace("__SCENARIO_NAV__", "\n".join(rail))
            .replace("__SCENARIO_PANELS__", "\n\n".join(panels))
            .replace("__SCENARIO_FAQ__", faq)
            .replace("__CHECKED__", esc(CHECKED)))
    (HERE / "guide-scenario.html").write_text(html, encoding="utf-8")
    print("built guide-scenario.html")


build_scenario_guide()

SHOP_CAUTION_CODES = {"PAU_0HLGU4QH", "PPG_33GFPE2J", "PHO_155TBLQL"}


def shop_card_html(code, name):
    product = GUIDE_CATALOG[code]
    _, use, spec, check = BUYING_OPTIONS[code]
    url = esc(product["url"])
    caution = '<p class="shop-caution">' + esc(check) + '</p>' if code in SHOP_CAUTION_CODES else ""
    action = "View product" if product.get("available") is True else "Check availability"
    return (
        '<article class="shop-card" data-sku="' + esc(code) + '">'
        '<a class="shop-card-image" href="' + url + '" aria-label="View ' + esc(name) + '">'
        '<img src="' + esc(product["image"]) + '" width="420" height="420" loading="lazy" alt=""></a>'
        '<div class="shop-card-body"><h3>' + esc(name) + '</h3><p class="shop-use">' + esc(use) + '</p>'
        '<p class="shop-spec">' + esc(spec) + '</p>' + caution
        + '<div class="shop-card-end"><p class="shop-price">' + guide_price(product) + '</p>'
        '<a href="' + url + '" aria-label="' + action + ': ' + esc(name) + '">'
        + action + ' <span aria-hidden="true">→</span></a></div></div></article>'
    )


def shop_grid_html(codes, names):
    return ('<div class="shop-products" aria-label="Tools to compare">\n'
            + "\n".join(shop_card_html(code, names[code]) for code in codes) + '\n</div>')


def shop_panel_html(step, scenes, names):
    codes = step["products"]
    checks = "\n".join('<dt>' + esc(key) + '</dt><dd>' + esc(value) + '</dd>' for key, value in step["checks"])
    products = shop_grid_html(codes[:3], names)
    if len(codes) > 3:
        products += (
            '<details class="shop-disclosure shop-more"><summary>Compare ' + str(len(codes) - 3)
            + ' more ' + ('option' if len(codes) == 4 else 'options') + '</summary>'
            + shop_grid_html(codes[3:], names) + '</details>'
        )
    fits = "\n".join(
        '<li><strong>' + esc(names[code]) + '</strong> ' + esc(BUYING_OPTIONS[code][3]) + '</li>'
        for code in codes if code not in SHOP_CAUTION_CODES
    )
    reading = "\n".join(
        '<a href="' + esc(guide_url(GUIDE_BY_SLUG[key])) + '">' + esc(GUIDE_BY_SLUG[key]["searchTitle"]) + '</a>'
        for key in step["guides"]
    )
    media = "\n".join(
        '<div class="shop-media-group">'
        + scenario_media_html(scene, heading=scene["media"].get("title") or scene["title"])
        + scene_sku_note(scene) + '</div>'
        for scene in scenes
    )
    media_label = "Scene media and SKU notes" if any("skuNote" in scene for scene in scenes) else "Scene photos and video briefs"
    anchor = "buy-" + esc(step["id"])
    return (
        '<section class="shop-stage" id="' + anchor + '" aria-labelledby="' + anchor + '-title">'
        '<div class="shop-decision"><div><h2 id="' + anchor + '-title">' + esc(step["title"]) + '</h2>'
        '<p>' + esc(step["answer"]) + '</p></div><dl class="shop-checks">' + checks + '</dl></div>\n'
        + products + '\n'
        '<details class="shop-disclosure"><summary>Fit notes by model</summary><ul class="shop-fit-list">'
        + fits + '</ul></details>\n'
        '<nav class="shop-reading" aria-label="Related field guides">' + reading + '</nav>\n'
        '<details class="shop-disclosure"><summary>' + media_label + '</summary>' + media
        + '</details></section>'
    )


def build_shop_guide():
    steps = json.loads((CONTENT / "shop-guide.json").read_text(encoding="utf-8"))
    scenes = {step["id"]: step["scenes"] for step in json.loads((CONTENT / "five-step-guide.json").read_text(encoding="utf-8"))}
    names = guide_product_names()
    nav = "\n".join(
        '<a href="#buy-' + esc(step["id"]) + '"><span>' + str(n) + '</span>' + esc(step["label"]) + '</a>'
        for n, step in enumerate(steps, 1)
    )
    panels = "\n\n".join(shop_panel_html(step, scenes[step["id"]], names) for step in steps)
    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Woodland tool buying guide",
        "numberOfItems": len(steps),
        "itemListElement": [
            {"@type": "ListItem", "position": n, "name": step["label"], "url": "#buy-" + step["id"]}
            for n, step in enumerate(steps, 1)
        ],
    }
    template = (HERE / "template-shop-guide.html").read_text(encoding="utf-8")
    html = (template.replace("__SHOP_SCHEMA__", ld_json(schema))
            .replace("__SHOP_NAV__", nav).replace("__SHOP_PANELS__", panels)
            .replace("__CHECKED__", esc(CHECKED)))
    (HERE / "guide-buying.html").write_text(html, encoding="utf-8")
    print("built guide-buying.html")


build_shop_guide()

print(json.dumps({
    "stages": len(STAGES), "products": N_PRODUCTS, "families": N_FAMILIES,
    "picks": sum(len(s["picks"]) for s in STAGES),
    "unique_picks": len(USED_CODES), "scenarios": len(SCENARIOS), "faqs": len(FAQ),
    "blog_articles": len(BLOG_GROUPS),
    "stage_guides": {s: len(GUIDES_BY_STAGE[s]) for s in STAGE_SEQ},
    "stage_totals": STAGE_TOTALS,
}, ensure_ascii=False, indent=2, default=dict))
