# GARVEE Woodland Solutions — stage guide + merged field guides (3.2)

**Live preview:** [Closed-loop guide](https://starmerx-zhouguoquan.github.io/garvee-woodland-loop/guide-loop.html) · [Original guide](https://starmerx-zhouguoquan.github.io/garvee-woodland-loop/)


Open [index.html](index.html), [blog.html](blog.html) and [products.html](products.html) from this folder.

## What changed in 3.2 — original guide restored, loop kept separate

- Restored the pre-loop guide at **index.html** exactly by reverting template.html: the hero CTA is again "Find your stage", the section is "Shop by stage / What are you working on?", the seven-stage tab panel is followed by FAQ, safety and catalog CTA; no loop sections or loop CSS are in the default page.
- Preserved the closed-loop version at **guide-loop.html** with its own **template-loop.html**. build.py now writes both: index.html (original) and guide-loop.html (loop).
- QA was split accordingly: original-page expectations run against index.html (mobile first-card top again 552, first CTA 776–820); loop assertions run against guide-loop.html (7 stops, 3 projects, 3 kits/6 products, 3 fit checks, 3 story cards, 4 guide cards, 4 support cards, clicks land on the right stage, 390px track scrolls). Both pass in the same run: **EXIT 0, 0 console errors**.
- Saved QA report: qa/report.json. Loop variant screenshots remain qa/loop-*.png; original screenshots are qa/main-*.png.
- Cleaned the accidental replacement of the original page; the loop is an optional second page, not the default.

## What changed in 3.1 — loop version (now preserved separately; the default index was restored in 3.2)

The former "Shop by stage" block was one isolated step. The guide page now follows the user's second reference image: one connected loop from a job through tools, fit, reading, help and back to the start.

- Added the loop track above Step 1: 01 Prepare & fit → 02 Prune & shape → 03 Clear & haul → 04 Stumps & grading → 05 Logs & milling → 06 Split & store → 07 Season-end care; the note and closing band both link 07 back to 01.
- Step 1 · Choose your project: three photographic entry cards (Clear a fence line → Stage 03; Make the winter wood → Stage 06; Mill a log into boards → Stage 05), not generic category links.
- Step 2 is now the existing seven-panel stage chooser, relabelled "Step 2 · Follow the loop"; all keyboard/next-prev/hash/fit-chooser behaviour is unchanged.
- Step 3 · Build a setup: three tool pairings, real names/images/prices from the catalog: chainsaw + 42″ debris forks $305.98; 12-ton manual splitter + 46″ timberjack $316.98; 28″ log tongs + 60″ cant hook $182.98. Each says "at listed prices" (not a bundle offer) and carries a fit warning (bucket width conflict, 18.7 × 8 in. opening, static/dynamic ratings).
- Step 4 · Check the fit: three condition cards for your machine, your wood and your ground.
- Step 5 · Real work: three photographic field-guide cards (pruning, storm cleanup, after the last split).
- Step 6 · Go deeper: four guide cards plus All 12 field guides; Step 7 is the FAQ/safety/support area with four support cards (Fit & selection, Safety & local rules, Season-end care, Next tool).
- Closing loop band: navy section "The end of the job is the start of next year" with a direct Back to Prepare & fit action. Hero CTA now enters Step 1 (#loop-jobs) and "See the whole loop" jumps to the track.
- QA: new loop assertions cover track order = seven stages, stage-link validity, 3 projects / 3 kits / 6 products / 3 fit cards / 3 stories / 4 guides / 4 support links, project-click lands on clear stage, stop-click lands on logs, and the 390px track scrolls horizontally. The mobile first-screen density check now lands on #guide first because Step 1 precedes it. EXIT:0, 0 console errors, 0 page overflow at 1440/1024/768/390/320.
- Page height: 8,292px at 1440 (13,198px at 390); all images loaded; no duplicate ids; all hash targets resolve; the old "seven stages" count-led copy guard still passes (copy says "seven stops").

## What changed in 3.0 — all 12 guides have the SO editorial block

- Rolled the editorial SO block out to the remaining 11 guides: loader attachments; pruning; power lines/hedges; clear brush; storm cleanup; stump to grade; moving logs; loading logs; logs to lumber; big rounds; after the last split.
- All 12 now have: a narrative headline/dek, what-we-found bullets, 3–5 photo pick cards, an honest comparison table, 4–5 buyer-question cards, a quoted evidence pull-quote, numbered sources and a methodology note. Totals: 50 photo picks, 71 comparison rows, 78 source-list entries.
- Whole-site claims: **163 ledger claims / 163 HTML markers**, 160 confirmed + 3 pending; every HTML marker id matches a ledger id. The 3 pending claims are the SO semantic tonnage claims from the splitter guide (never marked confirmed, never presented as manufacturer specs).
- Sources used on the new guides include USDA/UMass/Iowa State/Washington State/Penn State/MU/UMD/OSU/Clemson extension publications, OSHA, state environmental agencies, and manufacturer manuals. Data conflicts found during research are disclosed in the blocks (grapple weight 390 vs 464 lb; 42-inch debris-fork bucket wording; 60-inch clamp-on fork missing bucket range; 12-ton splitter listings have no log lift or vertical mode; missing tongs/cant-hook ratings).
- The new content blocks stay within the guide's existing SKU scope; where a scope had only 1–2 products, the table deliberately widens to same-stage comparable SKUs and says so (e.g. tongs / hand tools / rails / splitter family). Products marked unavailable are labelled, not hidden.
- QA additions: all 12 blocks present, picks >=3, table rows >=3, sources >=2, 8+ claim markers, and exact marker↔ledger id match. QA also now scroll-sweeps lazy images after the taller pages before the images-loaded assertion. **EXIT:0**, console errors 0, no page overflow at 1440 or 390; tables scroll in their wrappers.
- SO audit is materially better but NOT passing: claim binding **163/252 = 64.7%**, evidence **160/252 = 63.5%**; 89 judgment units have no marker, 3 claims pending. Structure and question coverage 100%; condition clue 84.7%; numeric support 42/42. Status **needs_review**.
- Files: content/so-blocks/<slug>.html + .claims.json for all 12; content/SO-BLOCK-STANDARD.md; screenshots qa/so-rollout-*.png.

## What changed in 2.9 — editorial pass after comparing real blogs

- Compared our pilot against Popular Mechanics, This Old House, Family Handyman and Tractor Supply log-splitter guides. The references share a reading pattern: a real headline/dek, Key Takeaways, "In This Article" navigation, photo-led product picks, a short comparison table, a named methodology and source list — not boxes of all-caps rules.
- Removed the report-like SO block chrome. The rules now read as a guide: "What we found" → four photo pick cards ("Best overall for long rounds", "More handle reach", "Best value if 18 in. is enough", "Lowest price — smaller rounds only") → full 10-row comparison → five buyer questions → a pull quote and sources.
- Fixed the visual cause of the all-caps: article h3 globally forces uppercase. The SO block's h3 now overrides text-transform; headings are sentence case, typography matches the article, and the block no longer sits in a bordered "audit report" frame.
- Added four real product photos (520px, eager-loaded) and 4 pick cards built from catalog price/image links. New QA asserts 4 picks, images loaded, sentence-case headings and page-title scope. 390px: page overflow 0; table scrolls inside its wrapper.
- Aligned metadata with the evidence: title is now "12-ton log splitters: what fits, and which of the 10 to buy"; dek, meta description, intro and takeaway no longer promise electric/gas/PTO or cycle-time comparisons. They say what the ten GARVEE 12-ton manual splitters can/cannot do.
- SO audit after rewrite at that stage: 11 markers, 11 ledger claims (8 confirmed / 3 pending), 252 judgments → claim binding 4.37%, evidence 3.17%, needs_review. (Superseded by the 12-guide rollout in 3.0.)
- QA EXIT:0, zero console errors. Screenshots: qa/so-pilot-top.png, qa/so-splitter-brief-editorial.png, qa/so-pilot-mobile-picks.png.

## What changed in 2.8 — SO content pilot (actual article content)

- Rewrote the top of **Choosing a log splitter** with an SO decision brief (not a layout tweak):
  five condition → option → rationale → exception rules; fit/no-fit/unknown outcomes; all **10** GARVEE 12-ton manual splitters in a size & price table
  (max log length, max diameter, handle, price; missing values marked "Not listed" rather than treated as unlimited); a per-SKU "why this model / when not to pay more" block.
- Added two professional sources with exact quotes: University of Minnesota Extension, *Implements for Compact Tractors* (force = pressure × cylinder; horizontal vs vertical; tractor-hydraulic option)
  and University of Missouri Extension G5451, *Preparing Wood for Your Wood Stove* (surface area → drying; decide finished cross-section first).
- Added SO semantic-claim citations (27–35 ton dry 24″ oak; 30–35 ton fresh oak; 18″ hardwood needs 20+ ton or pre-splitting) marked pending instead of pretending they are manufacturer standards.
- Added a claim ledger: content/so-blocks/choosing-a-log-splitter.claims.json (11 claims, 13 conditions, 8 confirmed + 3 pending; SO semantic_claims.validate: 0 errors)
  plus 11 <!-- claim:... --> markers in the article HTML. qa/so-pilot-validation.json records the validation.
- Updated so_audit.py to count the real pilot markers: claim binding 11/248 (4.4%), evidence 8/248 (3.2%), still needs_review. Only 1 of 12 guides has the SO block so far; the other 11 are unchanged and not claimed as done.
- QA now asserts pilot blocks (5 rules, 10 comparison rows, 4 source entries, 11 claim markers), 390px table containment, and all prior P0/P1 fixes. EXIT:0.
- Files: content/so-blocks/choosing-a-log-splitter.html + .claims.json; qa/so-pilot-validation.json; qa/article-so-pilot.png / article-so-pilot-compare.png.

## What changed in 2.7 — reviewer round 2

- P0: all 43 article **View product** CTAs are now real anchors to the GARVEE product page (0 dead labels remain).
- P0: catalog search now normalizes numeric commas, units (lb/lbs, inch/in, ft, ton), hyphens and inch marks. Verified with stage=prep: `2,000 lb` -> 10 (includes both renamed clamp-on forks), `clamp-on` -> 28, `43"` / `43-inch` -> 10, `18.7 in` at split -> 2.
- P0: fork names now include length + capacity: 43" 2,000 lb; 60" 2,000 lb; the article's 60" 4,000 lb model is distinct. New specs expose fork spread: 18–24" (43") vs 24.5–40.5" (60"); the job chooser note explains the $23 difference.
- P0: removed "Small branches, one hand" chainsaw reason; replaced with "Cordless for small branches". FAQ and splitter detail copy now separate 18.7" (two-speed/spring return) from 18" (two cradle models); split stage cards list both.
- P1 selection logic: every product stage has a **Start with your job** chooser (6 choosers, 27 options) that filters the picks live and shows a condition note. "Answer this before you compare" links a top field-guide question above the product cards.
- P1 mobile: 390×844 first product card top 552px, first CTA 776–820px (was 819 / 1136), 3 fully visible stage tabs, All 7 stages menu, active tab auto-centres (offset ≤1px), checks fold closed, CTA 44px, spec pills 13px. At ≤600px repeated hero eyebrow/lead/photo and stage kicker/lede/title are hidden.
- P1 availability: the unavailable 51" timberjack pick is replaced with the in-stock 46" timberjack ($66.99); the remaining 2 unavailable picks (root grapple, rail mill guide) now carry "See in-stock … tools" links. 25 picks / 23 in stock. Collapsed mobile checks; no horizontal overflow at 1440/1024/768/390/320.
- QA extended to cover the job chooser, fork-spread note, model-specific splitter lengths, search normalization, CTA anchors, mobile density, centering and the All-stages menu.

## What changed in 2.6

- Filled Stage 02 **Prune & shape** with 8 real GARVEE pruning products from live product pages (added to catalog.json and local assets):
  PPG_348QGGLV (52cc gas pole saw), PPG_348Q6IV9 (43cc gas pole saw), PPG_34EU7HCM (43cc gas hedge trimmer multi-tool),
  PPG_34EUF7HC (26cc gas hedge trimmer), PPG_34HTYE34 (23" bypass loppers), PPG_34FXAW35 (heavy-duty pruning shears 2-pack),
  PLS_3387XU9G (6"/8" cordless mini chainsaw), PPG_345LAOSQ (20" 52cc gas chainsaw).
- Stage 02 now has 5 curated product picks: 52cc pole saw, 43cc hedge-trimmer multi-tool, pruning shears, 20" gas chainsaw and mini chainsaw. Catalog has 8 prune SKUs; new families: Pole saws, Hedge trimmers, Pruning hand tools, Chainsaws.
- Prune scenarios are now wired to products: s33/s37 → shears + loppers, s34 → two pole saws, s36 → two hedge trimmers, s38 → mini chainsaw + gas chainsaw; s35 (power lines) deliberately stays product-free.
- All 12 field guides now have at least one GARVEE product; guides with a direct pick show per-question tool thumbnails.
- Totals: 169 products / 13 families / 25 stage picks / 8 prune products (110 in stock). Catalog stage filter now includes 02 · Prune & shape.
- FAQ answer updated: pruning tools now exist in the stage picks; only season-end care is guide-only.

## What changed in 2.5

- Blog hub rebuilt around image-led article cards instead of the giant centered text hero:
  left-aligned "Field guides for the work outside." copy + a visual featured guide, then a single-row underline stage tab bar, then a 3-column card grid.
- Every story card now has a cover image (12/12). Covers are GARVEE product images or credited scene photos; the blog hero has a large featured guide image.
- Every field guide now opens with a wide cover image band and each question section has its own "Tools for this question" thumbnail cards that anchor down to the full product picks.
- Added two Wikimedia Commons photos (pruning / tree trimming) with author + licence links in captions:
  Sarbjit Bahga (CC BY-SA 4.0) and Connor Williams (CC BY 2.0). Scene photos are from the GARVEE woodland reference.
- Added an SO v3-aligned content audit: `so_audit.py`, `qa/so-audit.json`, `qa/so-audit.md`.
  Current content is **needs_review**: structure 100%, question coverage 100%, condition clue 84.7%, numeric tokens supported 40/40,
  but claim binding 0/248 judgments and evidence coverage 0%. This has NOT passed the SO quality gate.

## What changed in 2.4

- Replaced the 38 one-scenario posts with **12 merged field guides**. Every one of the 38 source scenarios is covered exactly once, and each guide combines 2–5 owner questions.
- Removed the '38 scene guides' heading block from blog.html. The stage filter pills now lead straight into the field-guide cards.
- On the guide, the Field guides heading is now a link to blog.html?stage=slug, and the block lists all merged guides for that stage instead of the old top-3 one-scenario links.
- Rebuilt the stage panel so nothing is stacked awkwardly in a left rail: What to check row → product picks → Field guides → Safety notes → prev/next.
- Borrowed from the woodland-proposal reference: large photo-first product cards, quick spec pills and an orange 'Shop this tool →' CTA.
- FAQ now has 11 answers: the four safety/local-rule topics are in the FAQ (power lines, tension, call 811, burning, where to check rules).
- Every field guide now carries the full Safety & local rules block (4 rule cards + 6 official sources + disclaimer), plus stage-specific alerts and links back to the guide and FAQ.
- Kept 2.2: no after-band ('What happens to the wood?'), no blog teaser, no count-led hero copy, GARVEE-blue header, horizontal 7-stage rail.

## Guide — index.html

1. Horizontal 7-step stage rail (aria-orientation=horizontal).
2. Per stage: lede → What to check row → 2–5 product picks → Field guides block → Safety notes → prev/next.
3. 25 curated product picks: 4 / 5 / 3 / 4 / 5 / 4 / 0 (prep, prune, clear, stumps, logs, split, care). Only Stage 07 (season-end care) has no stage pick.
4. Field-guide links per stage: prep 1, prune 2, clear 2, stumps 1, logs 3, split 3, care 1 (shared split/care guide appears in both filters).
5. FAQ 11, Safety & local rules 4 rules + 6 official sources, catalog CTA.
6. JSON-LD: Organization, WebSite, WebPage, HowTo (7 steps), FAQPage (11 Q), ItemList (25 picks). No inline BlogPosting schema.
7. Product cards: real GARVEE images, spec pills split on '·', orange Shop this tool CTA, price/stock. No visible SKU codes.

## Blog hub — blog.html

- 12 merged field-guide cards in a 3-column image grid, sorted by guide order.
- 8 filter buttons: All guides (12) + 7 stages. Counts: prep 1, prune 2, clear 2, stumps 1, logs 3, split 3, care 1. The shared guide is in both split and care.
- Cards use data-stages (space-separated) for multi-stage membership; JS updates cards, aria-pressed, ?stage= and a screen-reader live count. Direct ?stage= links work on load.
- No visible count heading and no '38 scene guides' text.
- JSON-LD: Blog with 12 blogPost entries.

## Merged field guides — blog/*.html (12)

Every guide follows the same shape: intro paragraphs → The short answer → In this guide (question TOC) → 2–5 question sections → Tools for this guide → full Safety & local rules → back to stage guide.
Each question section: question heading, short answer box, two detail paragraphs, three checks, and inline links to its GARVEE picks (or none).

- 4 scenarios → 7 tools: loader-attachments-fit-and-buy
- 3 scenarios → 4 tools: pruning-cuts-and-tree-health
- 3 scenarios → 6 tools: power-lines-hedges-and-brush-disposal
- 4 scenarios → 5 tools: clear-brush-without-a-dump-trailer
- 2 scenarios → 2 tools: storm-cleanup-sort-and-stop
- 2 scenarios → 4 tools: from-stump-to-grade
- 3 scenarios → 1 tool: moving-logs-traction-and-tongs
- 2 scenarios → 3 tools: loading-logs-and-hand-tools
- 5 scenarios → 3 tools: logs-to-lumber-mill-buck-and-dry
- 4 scenarios → 2 tools: choosing-a-log-splitter
- 2 scenarios → 3 tools: big-rounds-and-knotty-wood
- 4 scenarios → 3 tools (split + care): after-the-last-split

Guide source: content/blog_groups.json (12 groups, order, stages, title, dek, description, intro, takeaway, scenario ids). The 38 detailed question write-ups stay in content/scenario_copy.json.

## Safety / FAQ

- FAQ includes: burn rules, power lines, tree under tension, call 811 before digging, where to check local rules, plus the product questions.
- Each blog guide includes all 4 Safety & local rules cards, the disclaimer box, 6 source links, the relevant stage alerts and links to #safety and #faq.
- Safety rules vary by location; general guidance only, not legal advice. Reviewed December 15, 2026.

## Catalog — products.html

- 169 products = 157 unique codes from 6_SKU + 4 verified extras + 8 Prune & shape products; 13 families; 167 live links in ItemList.
- 2 unavailable 404 products kept as reference only: FQZHW_MEBTYJIO, PHO_0YFNPU3O.
- Stage totals: prep 59, prune 8, clear 14, stumps 23, logs 55, split 10. Prune families: pole saws 2, hedge trimmers 2, pruning hand tools 2, chainsaws 2.
- Search / family / stage / stock / sort; ?stage= prefilter.
- Same GARVEE-blue header and palette as guide and blog.

## Files

- index.html, blog.html, products.html — built outputs
- blog/*.html — 12 merged field guides
- template.html, template-blog.html, template-article.html, template-products.html
- build.py — builds guide, blog hub, all 12 guides and catalog
- catalog.json — 169-product dataset
- content/blog_groups.json — the 12 merged guide briefs
- content/scenario_copy.json — 38 original question write-ups
- content/safety.html — Safety & local rules section
- scenarios_source.json — copy of townline-blog/data.json (38 source scenarios + SO product links)
- assets/blog.css — styles for blog hub + field guides + safety primer
- assets/products/*.webp — 169 official product images; hero photos
- qa/report.json + qa/*.png — QA report/screenshots
- qa/so-audit.json + qa/so-audit.md — SO v3-aligned content audit (current status: needs_review)
- so_audit.py — SO audit script using SO engine.studio.check judgment extractor
- assets/hero-pruning.webp, hero-tree-trimming.webp, scene-clear-brush.webp, scene-roll-logs.webp, scene-split-firewood.webp — guide covers
- qa.cjs — Playwright QA

## Rebuild / QA

    python3 build.py
    python3 so_audit.py
    NODE_PATH=/Users/robot/work/geo/garveegeo/e2e/node_modules node qa.cjs

QA covers: 7 stage tabs/panels, 25 picks, job chooser filtering (27 options), 43 clickable rec CTAs, normalized search, model-specific splitter lengths, 13 stage field-guide links and 7 linked Field guides headings, stage nav/deep-link/back links, 11 FAQ with safety topics, 4 safety rules/sources, 12 blog cards, all filter counts (clear 2, logs 3, care 1), 12 article files with matching topic/tool/safety counts, TOC, shared safety primer, multi-stage guide, blog cover images + featured image, article cover + per-question tool thumbnails, catalog regression, all pages responsive at 1440/1024/768/390/320, 0 console errors.

## Still to set at deployment

- Real canonical URL, og:url and hreflang (no host yet); add 12 guide URLs + blog.html to the sitemap.
- Re-run fetch if prices change or the two delisted products return.

## SO content rebuild (in progress)

- `content/SO-CONTENT-CONTRACT.md` — the SO v3 §6/§8 content contract for the rework (DecisionRule, evidence, sizing tables, why-this-SKU, AnswerForm cluster).
- `qa/so-content-gap.json` — measured gap: 0 comparison tables, 0 per-topic professional citations, 0/248 bound judgments, 10/38 exact claim coverage, 8/38 questions without scenario semantics.
- The 12 current guides are still Q&A summaries; this contract is the acceptance spec for the pilot rebuild, not a claim that the content already passes.
