const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const ROOT = __dirname;
const QA_DIR = path.join(ROOT, 'qa');
if (!fs.existsSync(QA_DIR)) fs.mkdirSync(QA_DIR);
const URL = 'file://' + path.join(ROOT, 'index.html');
const LOOP_URL = 'file://' + path.join(ROOT, 'guide-loop.html');
const BLOG_URL = 'file://' + path.join(ROOT, 'blog.html');
const PRODUCTS_URL = 'file://' + path.join(ROOT, 'products.html');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const CAT = JSON.parse(fs.readFileSync(path.join(ROOT, 'catalog.json'), 'utf8')).products;
const COPY = JSON.parse(fs.readFileSync(path.join(ROOT, 'content', 'scenario_copy.json'), 'utf8'));
const SRC = JSON.parse(fs.readFileSync(path.join(ROOT, 'scenarios_source.json'), 'utf8')).items;
const SRCMAP = Object.fromEntries(SRC.map(x => [x.id, x]));
const SC = Object.fromEntries(COPY.map(x => [x.id, x]));
const STAGES = ['prep','prune','clear','stumps','logs','split','care'];
const EXPECT_COUNTS = { prep:4, prune:5, clear:3, stumps:4, logs:5, split:4, care:0 };
const EXPECT_SCEN = { prep:4, prune:6, clear:6, stumps:2, logs:10, split:9, care:1 };
const GROUPS = JSON.parse(fs.readFileSync(path.join(ROOT, 'content', 'blog_groups.json'), 'utf8'));
const GROUP_COUNTS = Object.fromEntries(STAGES.map(s => [s, GROUPS.filter(g => g.stages.includes(s)).length]));
const totalGuideLinks = GROUPS.reduce((n, g) => n + g.stages.length, 0);
function groupSkus(g) { const out = []; for (const id of g.scenarios) for (const sk of (SRCMAP[id].skus || [])) if (!out.includes(sk.code)) out.push(sk.code); return out; }

function assert(c, m) { if (!c) throw new Error('ASSERT: ' + m); }
function escHtml(s) { return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;'); }

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: CHROME });
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1, reducedMotion: 'reduce' });
  const page = await context.newPage();
  const errors = [];
  page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.text())) errors.push('console: ' + m.text()); });
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));

  const report = {};

  // ---------- main guide ----------
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(500);
  report.main = {
    title: await page.title(),
    desc: await page.locator('meta[name="description"]').getAttribute('content'),
    h1: await page.locator('h1').count(),
    stageCount: await page.locator('.stage-tab').count(),
    panelCount: await page.locator('.stage-panel').count(),
    initialStage: await page.locator('.stage-panel:visible').getAttribute('data-stage'),
    stageTabs: await page.locator('.stage-tab .stage-tab-name').allInnerTexts(),
    stageScenarioBlocks: await page.locator('.stage-scenarios').count(),
    guideLinks: await page.locator('.guide-links a').count(),
    guideTitles: await page.locator('.stage-reading-title').count(),
    stageScenarioAll: await page.locator('.stage-scenarios-all').count(),
    oldInlineBlog: await page.locator('.blog-entry').count() + await page.locator('.blog-section').count(),
    totalPicks: await page.locator('.pick-card').count(),
    faq: await page.locator('#faq .faq-item').count(),
    safetyRules: await page.locator('.safety-rule').count(),
    safetySources: await page.locator('.safety-sources a').count(),
    stageAlerts: await page.locator('#safety .stage-safety-block .alert').count(),
    blogNavLinks: await page.locator('a[href="blog.html"]').count(),
    allImagesLoaded: await page.locator('img').evaluateAll(imgs => imgs.every(i => i.complete && i.naturalWidth > 0)),
    imgs: await page.locator('img').count(),
    skuText: (await page.locator('body').innerText()).includes('SKU'),
    oldAll23: /all 23|23 GARVEE tools|23 款/i.test(await page.locator('body').innerText()),
    afterBand: await page.locator('.after-band').count(),
    blogTeaser: await page.locator('.blog-teaser').count(),
    quickAnswer: await page.locator('.quick-answer').count(),
    heroMeta: await page.locator('.hero-meta').count(),
    heroStamp: await page.locator('.hero-stamp').count(),
    headerBg: await page.locator('.site-header').evaluate(e => getComputedStyle(e).backgroundColor),
    guideOrientation: await page.locator('.stage-rail').getAttribute('aria-orientation'),
    bodyText: await page.locator('body').innerText(),
  };
  report.main.countLedCopy = /38 (scene|original|guide)|seven stages|7-stage|7 stage/i.test(report.main.bodyText);
  report.main.faqSafety = /power line/i.test(await page.locator('#faq .faq-list').textContent()) && /811/.test(await page.locator('#faq .faq-list').textContent()) && /tension/i.test(await page.locator('#faq .faq-list').textContent());
  report.main.missingHashTargets = await page.evaluate(() => Array.from(document.querySelectorAll('a[href^="#"]')).map(a => a.getAttribute('href').slice(1)).filter(h => h && !document.getElementById(decodeURIComponent(h))));
  report.main.duplicateIds = await page.evaluate(() => { const s = {}; document.querySelectorAll('[id]').forEach(e => { s[e.id] = (s[e.id]||0)+1; }); return Object.entries(s).filter(([,n]) => n>1).map(([i]) => i); });
  report.main.ld = await page.evaluate(() => JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent));
  const mgraph = report.main.ld['@graph'] || [];
  report.main.ldTypes = mgraph.map(x => x['@type']);
  report.main.howtoSteps = (mgraph.find(x => x['@type'] === 'HowTo') || {}).step?.length || 0;
  report.main.faqQ = (mgraph.find(x => x['@type'] === 'FAQPage') || {}).mainEntity?.length || 0;
  report.main.pickItems = (mgraph.find(x => x['@type'] === 'ItemList') || {}).itemListElement?.length || 0;

  assert(report.main.h1 === 1 && report.main.stageCount === 7 && report.main.panelCount === 7, '7 stage tabs/panels + one h1');
  assert(JSON.stringify(report.main.stageTabs) === JSON.stringify(['Prepare & fit','Prune & shape','Clear & haul','Stumps & grading','Logs & milling','Split & store','Season-end care']), 'stage names');
  assert(report.main.initialStage === 'prep', 'prep default');
  assert(report.main.totalPicks === 25 && report.main.stageScenarioBlocks === 7 && report.main.stageScenarioAll === 0, '25 picks and 7 reading blocks without duplicate index links');
  assert(report.main.oldInlineBlog === 0, 'no old inline blog section');
  assert(report.main.faq === 11 && report.main.faqSafety && report.main.safetyRules === 4 && report.main.safetySources >= 5 && report.main.stageAlerts >= 5, 'faq/safety in FAQ');
  assert(report.main.guideLinks === totalGuideLinks + 1 && report.main.guideTitles === 7, 'all field guides plus the prep question from another guide');
  assert(report.main.blogNavLinks >= 3, 'blog links on main');
  assert(report.main.allImagesLoaded, 'main images loaded');
  assert(!report.main.skuText && !report.main.oldAll23, 'no SKU wording / old 23 wording');
  assert(report.main.missingHashTargets.length === 0, 'all main hash anchors resolve');
  assert(report.main.duplicateIds.length === 0, 'no duplicate ids on main');
  assert(report.main.ldTypes.includes('HowTo') && report.main.ldTypes.includes('FAQPage') && report.main.ldTypes.includes('ItemList'), 'main schema types');
  assert(!report.main.ldTypes.includes('BlogPosting'), 'old inline blog schema removed');
  assert(report.main.howtoSteps === 7 && report.main.faqQ === 11 && report.main.pickItems === 25, 'main schema counts');
  assert(report.main.afterBand === 0 && report.main.blogTeaser === 0 && report.main.quickAnswer === 0 && report.main.heroMeta === 0 && report.main.heroStamp === 0, 'removed after-band, teaser, quick answer and stage counts');
  assert(report.main.headerBg === 'rgb(14, 48, 80)' && report.main.guideOrientation === 'horizontal', 'GARVEE-blue header + horizontal stage rail');
  assert(!report.main.countLedCopy, 'no 38/seven-stage framing on main screen');

  // ---- guide loop v2: seven stops, projects, kits, fit, stories, guides, support, return ----
  await page.goto(LOOP_URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  report.main.loop = {
    steps: await page.locator('.loop-stop').count(),
    stepNames: await page.locator('.loop-stop-name').allInnerTexts(),
    jobs: await page.locator('.loop-job').count(),
    kits: await page.locator('.loop-kit').count(),
    kitProducts: await page.locator('.loop-kit-product').count(),
    fits: await page.locator('.loop-fit-card').count(),
    stories: await page.locator('.loop-story').count(),
    guides: await page.locator('.loop-guide-card').count(),
    support: await page.locator('.loop-support-card').count(),
    stepLinks: await page.locator('.loop-stop').evaluateAll(els => els.map(e => e.getAttribute('data-go-stage'))),
    kitLinks: await page.locator('.loop-kit-link').evaluateAll(els => els.map(e => e.getAttribute('data-go-stage'))),
    validStageLinks: await page.locator('[data-go-stage]').evaluateAll(els => els.every(e => !!document.querySelector('#spanel-' + e.getAttribute('data-go-stage')))),
    stepHeadings: await page.locator('.loop-section .eyebrow, .loop-jobs .eyebrow').allInnerTexts(),
  };
  assert(report.main.loop.steps === 7 && JSON.stringify(report.main.loop.stepNames) === JSON.stringify(['Prepare & fit','Prune & shape','Clear & haul','Stumps & grading','Logs & milling','Split & store','Season-end care']), 'loop track names and order');
  assert(JSON.stringify(report.main.loop.stepLinks) === JSON.stringify(STAGES), 'each loop stop opens its stage');
  assert(report.main.loop.jobs === 3 && report.main.loop.kits === 3 && report.main.loop.kitProducts === 6 && report.main.loop.fits === 3 && report.main.loop.stories === 3 && report.main.loop.guides === 4 && report.main.loop.support === 4, 'loop sections counts');
  assert(report.main.loop.validStageLinks && JSON.stringify(report.main.loop.kitLinks) === JSON.stringify(['clear','split','logs']), 'all loop stage links map to real panels');
  const loopHeadText = report.main.loop.stepHeadings.join(' ').toLowerCase();
  assert(['step 1','step 3','step 4','step 5','step 6'].every(x => loopHeadText.includes(x)), 'loop step numbering');
  await page.locator('.loop-job[data-go-stage="clear"]').click();
  await page.waitForTimeout(350);
  report.main.loop.afterJobClick = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  report.main.loop.guideTopAfterJob = await page.evaluate(() => Math.round(document.getElementById('guide').getBoundingClientRect().top));
  assert(report.main.loop.afterJobClick === 'clear' && report.main.loop.guideTopAfterJob < 220, 'project card opens the right stage and scrolls to it');
  await page.goto(LOOP_URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.locator('.loop-stop[data-go-stage="logs"]').click();
  await page.waitForTimeout(300);
  report.main.loop.afterStopClick = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  assert(report.main.loop.afterStopClick === 'logs', 'loop stop opens its stage');
  await page.goto(LOOP_URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);

  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);

  assert(await page.locator('.fit-chooser').count() === 0, 'guide omits the job chooser');
  assert(await page.locator('.pick-alt').count() === 2, 'unavailable picks link to in-stock alternatives');
  assert(await page.locator('#spanel-prep .pick-card:visible').count() === 4, 'all prep picks are visible');
  const stageSafety = page.locator('#safety .stage-safety-block details').first();
  assert(!(await stageSafety.evaluate(details => details.open)), 'stage safety notes start collapsed');
  await stageSafety.locator('summary').click();
  assert(await stageSafety.locator('.alert').first().isVisible(), 'the original safety notes can be expanded');
  report.main.forkNames = await page.locator('#spanel-prep .pick-name').allInnerTexts();
  assert(report.main.forkNames.some(t => t.includes('43″ Clamp-On Pallet Forks, 2,000 lb')) && report.main.forkNames.some(t => t.includes('60″ Clamp-On Pallet Forks, 2,000 lb')), 'fork names carry length and capacity');
  report.main.splitSpecs = await page.locator('#spanel-split .pick-spec').allTextContents();
  assert(report.main.splitSpecs.filter(s => /18\.7/.test(s)).length === 2 && report.main.splitSpecs.filter(s => s.includes('18″ L')).length === 2, 'splitter cards separate 18.7-inch and 18-inch max lengths');
  const faqText = await page.locator('#faq .faq-list').textContent();
  assert(/18\.7 inches/.test(faqText) && /18 × 8/.test(faqText) && /cradle/i.test(faqText), 'FAQ distinguishes splitter models by max length');
  const bodyAllText = await page.locator('body').textContent();
  report.main.oneHand = /one.hand/i.test(bodyAllText);
  assert(!report.main.oneHand && bodyAllText.includes('Cordless for small branches'), 'remove the one-handed chainsaw suggestion');

  // every stage field-guide link exists and lands on a merged guide
  const allGuideLinks = await page.locator('.stage-panel .guide-links a').evaluateAll(as => as.map(a => a.getAttribute('href')));
  report.main.stageGuideLinkCount = allGuideLinks.length;
  assert(allGuideLinks.length === totalGuideLinks + 1, 'every field guide and the additional prep question are linked');
  for (const href of allGuideLinks) {
    const [file, fragment] = href.split('#');
    const target = path.join(ROOT, file);
    assert(fs.existsSync(target), 'guide link file exists: ' + file);
    if (fragment) assert(fs.readFileSync(target, 'utf8').includes('id="' + fragment + '"'), 'guide question exists: ' + href);
  }
  assert(await page.locator('.stage-quick').count() === 0, 'quick questions are consolidated into the reading blocks');
  assert((await page.locator('.scenario-links a').count()) === 0, 'old one-scenario links removed');

  report.main.stageChecks = [];
  for (const slug of STAGES) {
    await page.locator('.stage-tab[data-stage="' + slug + '"]').click();
    await page.waitForTimeout(90);
    const stage = await page.locator('.stage-panel:visible').getAttribute('data-stage');
    const picks = await page.locator('#spanel-' + slug + ' .pick-card').count();
    const links = await page.locator('#spanel-' + slug + ' .guide-links a').evaluateAll(anchors => anchors.map(anchor => anchor.pathname));
    const alerts = await page.locator('#spanel-' + slug + ' .stage-alerts .alert').count();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    report.main.stageChecks.push({ slug, picks, links, alerts, overflow });
    assert(stage === slug && picks === EXPECT_COUNTS[slug], 'stage/pick count ' + slug);
    const panel = page.locator('#spanel-' + slug);
    if (picks) {
      assert(await panel.locator('.pick-fit').count() === picks, 'every recommendation states its fit for ' + slug);
      assert(await panel.locator('.stage-buying-paths a').count() >= 2, 'customer scenarios for ' + slug);
      const compare = panel.locator('.stage-buying-compare');
      await compare.locator('summary').click();
      assert(await compare.locator('tbody tr:visible').count() === picks, 'comparison rows for ' + slug);
      await compare.locator('summary').click();
    } else {
      assert(await panel.locator('.stage-maintenance .checklist li:visible').count() === 3, 'maintenance is visible without product recommendations');
    }
    assert(links.length === GROUP_COUNTS[slug] + Number(slug === 'prep'), 'field-guide count for ' + slug);
    assert(new Set(links).size === links.length, 'no duplicate article in ' + slug);
    assert(alerts === 0 && overflow <= 1, 'no inline safety notes or overflow for ' + slug);
  }

  // keyboard + next/prev after-band / deep link
  await page.locator('.stage-tab[data-stage="prep"]').click();
  await page.locator('#spanel-prep .stage-step.is-next').click();
  await page.waitForTimeout(200);
  report.main.afterNext = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  await page.locator('#spanel-prune .stage-step.is-back').click();
  await page.waitForTimeout(150);
  await page.locator('.stage-tab[data-stage="prep"]').focus();
  await page.keyboard.press('ArrowDown');
  await page.waitForTimeout(150);
  report.main.afterArrow = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  assert(report.main.afterNext === 'prune' && report.main.afterArrow === 'prune', 'next and arrow stage nav');
  await page.goto(URL + '#stage-logs', { waitUntil: 'load' });
  await page.waitForTimeout(250);
  report.main.deepLink = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  report.main.deepLinkGuideTop = await page.evaluate(() => Math.round(document.getElementById('guide').getBoundingClientRect().top));
  assert(report.main.deepLink === 'logs' && report.main.deepLinkGuideTop < 200, 'deep link stage + guide in view');
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.locator('#faq .faq-item summary').first().click();
  report.main.faqOpened = await page.locator('#faq .faq-item').first().evaluate(d => d.open);
  assert(report.main.faqOpened, 'FAQ opens');

  // Field guides heading link -> filtered blog
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.locator('.stage-tab[data-stage="clear"]').click();
  // stage field guide -> merged article -> back-to-stage
  const clearGuide = GROUPS.find(g => g.stages.includes('clear'));
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.locator('.stage-tab[data-stage="clear"]').click();
  await page.locator('#spanel-clear .guide-links a').first().click();
  await page.waitForTimeout(400);
  report.articleNav = { url: page.url(), h1: await page.locator('h1').innerText(), recCards: await page.locator('.rec-card').count(), topics: await page.locator('.topic-block').count() };
  assert(page.url().includes('/blog/') && page.url().endsWith('#topic-s06') && report.articleNav.h1 === clearGuide.searchTitle, 'stage field guide opens merged article');
  assert(report.articleNav.recCards === groupSkus(clearGuide).length && report.articleNav.topics === clearGuide.scenarios.length, 'merged article shows all questions and tools');
  await page.locator('.back-strip a').click();
  await page.waitForTimeout(500);
  report.articleNav.backStage = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  report.articleNav.backGuideTop = await page.evaluate(() => Math.round(document.getElementById('guide').getBoundingClientRect().top));
  assert(report.articleNav.backStage === 'clear' && report.articleNav.backGuideTop < 200, 'article back link opens the stage guide');

  // screenshots main
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(QA_DIR, 'main-hero.png') });
  await page.evaluate(() => document.getElementById('guide').scrollIntoView({ block: 'start' }));
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(QA_DIR, 'main-guide-prep.png') });
  await page.locator('.stage-tab[data-stage="clear"]').click();
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(QA_DIR, 'main-guide-clear.png') });
  await page.locator('.stage-tab[data-stage="logs"]').click();
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(QA_DIR, 'main-guide-logs.png') });
  await page.locator('#faq').scrollIntoViewIfNeeded();
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(QA_DIR, 'main-faq.png') });
  await page.screenshot({ path: path.join(QA_DIR, 'main-full.png'), fullPage: true });

  // main responsive
  report.main.responsive = [];
  for (const w of [1440,1024,768,390,320]) {
    await page.setViewportSize({ width: w, height: 900 });
    await page.goto(URL, { waitUntil: 'load' });
    await page.waitForTimeout(250);
    const m = await page.evaluate(() => ({ vw: innerWidth, sw: document.documentElement.scrollWidth }));
    report.main.responsive.push({ width: w, ...m });
    assert(m.sw <= m.vw + 1, 'main overflow at ' + w);
    if (w === 390 || w === 320) {
      await page.screenshot({ path: path.join(QA_DIR, 'main-mobile-' + w + '-hero.png') });
      await page.evaluate(() => document.getElementById('guide').scrollIntoView({ block: 'start' }));
      await page.locator('.stage-tab[data-stage="clear"]').click();
      await page.waitForTimeout(200);
      await page.screenshot({ path: path.join(QA_DIR, 'main-mobile-' + w + '-clear.png') });
    }
  }

  // mobile: first-screen density, all-stages entry, active tab centered
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(LOOP_URL, { waitUntil: 'load' });
  await page.waitForTimeout(300);
  report.main.mobileLoop = await page.evaluate(() => {
    const sc = document.querySelector('.loop-track-scroll');
    return { scrollable: sc.scrollWidth > sc.clientWidth, steps: document.querySelectorAll('.loop-stop').length };
  });
  assert(report.main.mobileLoop.scrollable && report.main.mobileLoop.steps === 7, 'mobile loop track scrolls horizontally showing all stops');
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(300);
  report.main.mobileReview = await page.evaluate(() => {
    const rail = document.querySelector('.stage-rail').getBoundingClientRect();
    const visibleTabs = [...document.querySelectorAll('.stage-tab')].filter(e => { const r = e.getBoundingClientRect(); return r.left >= rail.left - 1 && r.right <= rail.right + 1; }).length;
    const panel = document.querySelector('#spanel-prep');
    return {
      visibleTabs,
      heroTitle: document.querySelector('#hero-title').innerText.replace(/\s+/g, ' ').trim(),
      stageHeadingVisible: panel.querySelector('.stage-headline').getBoundingClientRect().height > 0,
      purchaseLinkHeight: panel.querySelector('.pick-link').getBoundingClientRect().height,
      allPicksVisible: Array.from(panel.querySelectorAll('.pick-card')).every(card => card.getBoundingClientRect().height > 0),
    };
  });
  assert(report.main.mobileReview.stageHeadingVisible && report.main.mobileReview.allPicksVisible && report.main.mobileReview.purchaseLinkHeight >= 44, 'mobile keeps the stage heading and all picks reachable with a full-size purchase link');
  assert(report.main.mobileReview.visibleTabs >= 3 && /Clear the brush\. Make more/.test(report.main.mobileReview.heroTitle), 'mobile shows 3 stage tabs and proper headline spacing');
  await page.locator('.stage-all summary').click();
  report.main.stageMenu = { links: await page.locator('.stage-all-list a:visible').count() };
  assert(report.main.stageMenu.links === 7, 'All 7 stages menu exposes every stage');
  await page.locator('.stage-all-list a[data-go-stage="logs"]').click();
  await page.waitForTimeout(350);
  report.main.stageMenu.after = await page.locator('.stage-panel:visible').getAttribute('data-stage');
  report.main.stageMenu.closed = !(await page.locator('.stage-all').evaluate(d => d.open));
  assert(report.main.stageMenu.after === 'logs' && report.main.stageMenu.closed, 'All stages menu chooses logs and closes');
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.locator('#stab-stumps').click();
  await page.waitForTimeout(450);
  report.main.center = await page.evaluate(() => {
    const rail = document.querySelector('.stage-rail').getBoundingClientRect();
    const tab = document.querySelector('#stab-stumps').getBoundingClientRect();
    return { offset: Math.round(Math.abs((tab.left + tab.width / 2) - (rail.left + rail.width / 2))), fullyVisible: tab.left >= rail.left && tab.right <= rail.right };
  });
  assert(report.main.center.fullyVisible && report.main.center.offset <= 4, 'clicked stage auto-centers in the mobile tab rail');

  // ---------- blog index ----------
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(BLOG_URL, { waitUntil: 'load' });
  await page.waitForTimeout(350);
  report.blog = {
    title: await page.title(), cards: await page.locator('.story-card').count(),
    visible: await page.locator('.story-card:visible').count(), filters: await page.locator('.filter-btn').count(),
    count: await page.locator('#story-count').innerText(),
    active: await page.locator('.filter-btn.is-active').getAttribute('data-stage'),
    images: await page.locator('img').count(),
    skuText: (await page.locator('body').innerText()).includes('SKU'),
    indexHead: await page.locator('.index-head').count(),
  };
  report.blog.heroSub = await page.locator('.blog-hero .sub').innerText();
  report.blog.storyImages = await page.locator('.story-card .story-media img').count();
  report.blog.featureImages = await page.locator('.blog-feature img').count();
  report.blog.imageCards = await page.locator('.story-card .story-media img').evaluateAll(imgs => imgs.length);
  report.blog.ld = await page.evaluate(() => JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent));
  report.blog.ldCount = report.blog.ld.blogPost?.length || 0;
  report.blog.hrefs = await page.locator('.story-card h2 a').evaluateAll(as => as.map(a => a.getAttribute('href')));
  report.blog.missingFiles = report.blog.hrefs.filter(h => !fs.existsSync(path.join(ROOT, h)));
  report.blog.badTargets = await page.evaluate(() => Array.from(document.querySelectorAll('a[href^="#"]')).map(a => a.getAttribute('href').slice(1)).filter(h => h && !document.getElementById(decodeURIComponent(h))));
  assert(report.blog.cards === GROUPS.length && report.blog.visible === GROUPS.length && report.blog.filters === 8 && report.blog.count === String(GROUPS.length) && report.blog.active === 'all', 'blog index initial merged-guide count');
  assert(report.blog.indexHead === 0, 'the old 38 scene guides heading is removed');
  assert(report.blog.ldCount === GROUPS.length && report.blog.missingFiles.length === 0 && report.blog.badTargets.length === 0, 'blog index schema + links');
  assert(!report.blog.skuText, 'no SKU in blog index');
  assert(report.blog.storyImages === GROUPS.length && report.blog.featureImages === 1, 'every blog card has a cover image plus the featured image');
  assert(!/38 original|seven stages/i.test(report.blog.heroSub), 'blog hero not count-led');

  await page.screenshot({ path: path.join(QA_DIR, 'blog-index.png') });
  await page.locator('.filter-btn[data-stage="clear"]').click();
  await page.waitForTimeout(200);
  report.blog.clearFilter = { visible: await page.locator('.story-card:visible').count(), count: await page.locator('#story-count').innerText(), active: await page.locator('.filter-btn.is-active').getAttribute('data-stage') };
  assert(report.blog.clearFilter.visible === GROUP_COUNTS.clear && report.blog.clearFilter.count === String(GROUP_COUNTS.clear) && report.blog.clearFilter.active === 'clear', 'clear filter');
  await page.screenshot({ path: path.join(QA_DIR, 'blog-clear-filter.png') });
  await page.locator('.filter-btn[data-stage="all"]').click();
  await page.waitForTimeout(150);
  assert((await page.locator('.story-card:visible').count()) === GROUPS.length, 'all guides reset');
  await page.goto(BLOG_URL + '?stage=logs', { waitUntil: 'load' });
  await page.waitForTimeout(250);
  report.blog.queryLogs = { visible: await page.locator('.story-card:visible').count(), active: await page.locator('.filter-btn.is-active').getAttribute('data-stage'), count: await page.locator('#story-count').innerText() };
  assert(report.blog.queryLogs.visible === GROUP_COUNTS.logs && report.blog.queryLogs.active === 'logs' && report.blog.queryLogs.count === String(GROUP_COUNTS.logs), '?stage=logs');
  await page.goto(BLOG_URL + '?stage=care', { waitUntil: 'load' });
  await page.waitForTimeout(250);
  report.blog.queryCare = { visible: await page.locator('.story-card:visible').count(), active: await page.locator('.filter-btn.is-active').getAttribute('data-stage'), count: await page.locator('#story-count').textContent() };
  assert(report.blog.queryCare.visible === GROUP_COUNTS.care && report.blog.queryCare.active === 'care' && report.blog.queryCare.count === String(GROUP_COUNTS.care), '?stage=care shows the shared season-end guide');
  await page.goto(BLOG_URL, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  await page.screenshot({ path: path.join(QA_DIR, 'blog-full.png'), fullPage: true });

  // blog responsive
  report.blog.responsive = [];
  for (const w of [1440,1024,768,390,320]) {
    await page.setViewportSize({ width: w, height: 900 });
    await page.goto(BLOG_URL, { waitUntil: 'load' });
    await page.waitForTimeout(250);
    const m = await page.evaluate(() => ({ vw: innerWidth, sw: document.documentElement.scrollWidth }));
    report.blog.responsive.push({ width: w, ...m });
    assert(m.sw <= m.vw + 1, 'blog overflow at ' + w);
    if (w === 390) await page.screenshot({ path: path.join(QA_DIR, 'blog-mobile-390.png') });
  }

  // ---------- all 12 merged article files: static checks ----------
  const afiles = fs.readdirSync(path.join(ROOT, 'blog')).filter(f => f.endsWith('.html'));
  report.articles = { fileCount: afiles.length, checks: [] };
  assert(afiles.length === GROUPS.length, '12 merged article html files');
  for (const g of GROUPS) {
    const f = path.join(ROOT, 'blog', g.slug + '.html');
    const html = fs.readFileSync(f, 'utf8');
    const skus = groupSkus(g);
    const rec = (html.match(/class="rec-card"/g) || []).length;
    const topics = (html.match(/class="topic-block"/g) || []).length;
    const rules = (html.match(/class="safety-rule /g) || []).length;
    assert(rec === skus.length, g.slug + ' rec-card count ' + rec + ' vs ' + skus.length);
    assert(topics === g.scenarios.length, g.slug + ' topic-block count ' + topics + ' vs ' + g.scenarios.length);
    assert(rules === 4, g.slug + ' has the 4 shared safety rules');
    assert(html.includes('__') === false, g.slug + ' unresolved token');
    assert(html.includes('class="article-toc"'), g.slug + ' has TOC');
    const articleJumps = html.match(/<div class="article-jumps">([\s\S]*?)<\/div>/)[1];
    for (const [, id] of articleJumps.matchAll(/href="#([^"]+)"/g)) {
      assert(html.includes('id="' + id + '"'), g.slug + ' jump target ' + id);
    }
    assert(g.situations.length === 2 && g.situations.every(([, , topic, link]) => html.includes('href="#topic-' + topic + '">' + escHtml(link))), g.slug + ' includes both decision scenarios');
    if (skus.length === 0) assert(html.includes('class="no-rec"'), g.slug + ' no-rec note');
    const ldm = html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/);
    assert(!!ldm, g.slug + ' article jsonld');
    const ld = JSON.parse(ldm[1]);
    assert(ld['@type'] === 'BlogPosting' && ld.headline === g.searchTitle && ld.dateModified, g.slug + ' BlogPosting');
    assert(html.includes('id="article-title">' + escHtml(g.searchTitle)) && html.includes('<meta name="description" content="' + escHtml(g.description) + '">'), g.slug + ' search heading and description');
    assert(html.includes('href="#' + g.decisionLimit.source + '">' + escHtml(g.decisionLimit.label)) && html.includes('id="' + g.decisionLimit.source + '"'), g.slug + ' decision limit links to its source');
    report.articles.checks.push({ slug: g.slug, topics: g.scenarios.length, rec: skus.length, rules, words: ld.wordCount });
  }
  assert(report.articles.checks.every(x => x.words > 400), 'every merged guide has substantial text (>400 weighted words)');

  report.articles.recCtaAnchors = 0;
  report.articles.recCtaSpans = 0;
  for (const g of GROUPS) {
    const h = fs.readFileSync(path.join(ROOT, 'blog', g.slug + '.html'), 'utf8');
    report.articles.recCtaAnchors += (h.match(/<a class="rec-mini"/g) || []).length;
    report.articles.recCtaSpans += (h.match(/<span class="rec-mini"/g) || []).length;
  }
  assert(report.articles.recCtaAnchors === 43 && report.articles.recCtaSpans === 0, 'all 43 article View product CTAs are real links');

  // article page live checks (a product-rich merged guide, a no-product one, mobile and multi-stage)
  const g4 = GROUPS.find(g => g.slug === 'clear-brush-without-a-dump-trailer');
  const ART = 'file://' + path.join(ROOT, 'blog', g4.slug + '.html');
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(ART, { waitUntil: 'load' });
  await page.waitForTimeout(300);
  await page.locator('#tools').scrollIntoViewIfNeeded();
  await page.waitForTimeout(700);
  // The enlarged SO block pushes photo/lazy images further apart. Sweep the page so lazy images have a chance to load before asserting all images are visible.
  await page.evaluate(async () => {
    const h = document.documentElement.scrollHeight;
    for (let y = 0; y < h; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
    window.scrollTo(0, 0); await new Promise(r => setTimeout(r, 120));
  });
  await page.waitForTimeout(300);
  report.article = {
    h1: await page.locator('h1').innerText(), title: await page.title(), desc: await page.locator('meta[name="description"]').getAttribute('content'),
    recCards: await page.locator('.rec-card').count(), topics: await page.locator('.topic-block').count(), coverImages: await page.locator('.article-cover img').count(), topicPicks: await page.locator('.topic-pick').count(),
    tocLinks: await page.locator('.article-toc li a').count(), imgs: await page.locator('img').count(),
    imagesLoaded: await page.locator('img').evaluateAll(imgs => imgs.every(i => i.complete && i.naturalWidth > 0)),
    alerts: await page.locator('.article-safety .alert').count(), checks: await page.locator('.article-checks li').count(),
    safetyRules: await page.locator('.article-safety .safety-rule').count(), safetySources: await page.locator('.article-safety .safety-sources a').count(),
    overflow: await page.evaluate(() => document.documentElement.scrollWidth - innerWidth),
    jsonld: await page.evaluate(() => JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)),
  };
  report.article.ldType = report.article.jsonld['@type'];
  assert(report.article.h1 === g4.searchTitle && report.article.recCards === groupSkus(g4).length && report.article.topics === g4.scenarios.length, 'merged article page sample structure');
  assert(report.article.tocLinks === g4.scenarios.length && report.article.imagesLoaded && report.article.checks === g4.scenarios.length * 3 && report.article.alerts >= 1 && report.article.overflow <= 1, 'article page content/links/images');
  assert(report.article.safetyRules === 4 && report.article.safetySources >= 5, 'article carries the full Safety & local rules content');
  assert(report.article.coverImages >= 1 && report.article.topicPicks === g4.scenarios.reduce((n, id) => n + (SRCMAP[id].skus || []).length, 0), 'article has a cover image and per-question tool links');
  assert(report.article.ldType === 'BlogPosting', 'article JSON-LD BlogPosting');

  report.article.recCta = await page.locator('a.rec-mini').count();
  const recHrefs = await page.locator('a.rec-mini').evaluateAll(as => as.map(a => a.getAttribute('href')));
  assert(report.article.recCta === report.article.recCards && recHrefs.every(h => /^https:\/\/www\.garvee\.com\/products\//.test(h)), 'sample article rec CTA links point to product pages');
  report.article.fork4k = fs.readFileSync(path.join(ROOT, 'blog', 'loader-attachments-fit-and-buy.html'), 'utf8').includes('60″ Clamp-On Pallet Forks, 4,000 lb');
  assert(report.article.fork4k, 'prep article fork title carries the 4,000 lb capacity');
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(150);
  await page.screenshot({ path: path.join(QA_DIR, 'article-top.png') });
  await page.screenshot({ path: path.join(QA_DIR, 'article-full.png'), fullPage: true });

  report.emptyProductGuides = GROUPS.filter(g => groupSkus(g).length === 0).map(g => g.slug);
  assert(report.emptyProductGuides.length === 0, 'all 12 guides now have at least one GARVEE product after the prune SKU additions');

  await page.setViewportSize({ width: 390, height: 900 });
  await page.goto(ART, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  report.article.mobileOverflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  assert(report.article.mobileOverflow <= 1, 'article no overflow at 390');
  await page.screenshot({ path: path.join(QA_DIR, 'article-mobile-390.png') });

  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto('file://' + path.join(ROOT, 'blog', 'after-the-last-split.html'), { waitUntil: 'load' });
  await page.waitForTimeout(250);
  report.multiStage = { eyebrow: await page.locator('.article-hero .eyebrow').innerText(), topics: await page.locator('.topic-block').count(), rules: await page.locator('.article-safety .safety-rule').count() };
  assert(/Stage 06/i.test(report.multiStage.eyebrow) && /Stage 07/i.test(report.multiStage.eyebrow) && report.multiStage.topics === 4 && report.multiStage.rules === 4, 'multi-stage guide spans Split & store and Season-end care');
  await page.screenshot({ path: path.join(QA_DIR, 'article-multi-stage.png') });

  // ---------- SO decision pilot: Choosing a log splitter ----------
  const PILOT = 'file://' + path.join(ROOT, 'blog', 'choosing-a-log-splitter.html');
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(PILOT, { waitUntil: 'load' });
  await page.waitForTimeout(350);
  report.soPilot = {
    blocks: await page.locator('.so-brief').count(),
    rules: await page.locator('.so-rule').count(),
    rows: await page.locator('.so-table tbody tr').count(),
    picks: await page.locator('.so-pick').count(),
    pickImages: await page.locator('.so-pick img').evaluateAll(es => es.map(e => e.naturalWidth)),
    pickHeadingCase: await page.locator('.so-pick h3').first().evaluate(e => getComputedStyle(e).textTransform),
    headline: await page.locator('h1').innerText(),
    sources: await page.locator('.so-source-list li').count(),
    sourceLinks: await page.locator('.so-source-list a[href^="http"]').count(),
    soRefLinks: await page.locator('.so-ref').count(),
    codeRows: await page.locator('.so-table tbody tr[data-code]').count(),
    body: await page.locator('.so-brief').innerText(),
  };
  report.soPilot.claimMarkers = (fs.readFileSync(path.join(ROOT, 'blog', 'choosing-a-log-splitter.html'), 'utf8').match(/<!--\s*claim:/g) || []).length;
  report.soPilot.ledgerClaims = JSON.parse(fs.readFileSync(path.join(ROOT, 'content', 'so-blocks', 'choosing-a-log-splitter.claims.json'), 'utf8')).claims.length;
  assert(report.soPilot.blocks === 1 && report.soPilot.rules === 5 && report.soPilot.rows === 10 && report.soPilot.codeRows === 10, 'log splitter guide has 5 decision rules and a 10-model comparison');
  assert(report.soPilot.sources === 3 && report.soPilot.sourceLinks >= 2 && report.soPilot.soRefLinks >= 4, 'pilot carries three source entries with real outbound links');
  assert(/University of Minnesota Extension/.test(report.soPilot.body) && /University of Missouri Extension/.test(report.soPilot.body) && !/27[–-]35 ton|30[–-]35 ton|20\+ ton/i.test(report.soPilot.body) && /18\.7/.test(report.soPilot.body) && /cycle time/i.test(report.soPilot.body), 'pilot cites extension sources and talks about size, no-fit, power and unknown cycle time');
  assert(report.soPilot.claimMarkers === 8 && report.soPilot.ledgerClaims === 8, 'pilot has eight verified claim markers bound to its ledger');
  assert(report.soPilot.picks === 4 && report.soPilot.pickImages.length === 4 && report.soPilot.pickImages.every(w => w >= 400), 'shortlist has four image-led pick cards with loaded photos');
  assert(report.soPilot.pickHeadingCase === 'none' && /12-ton manual log splitters/i.test(report.soPilot.headline) && /log size and fit/i.test(report.soPilot.headline), 'editorial headings are sentence case and the page title matches the 12-ton evidence scope');
  const row45 = await page.locator('.so-table tr[data-code="PHO_33VU45B3"]').innerText();
  const row93 = await page.locator('.so-table tr[data-code="MPG_35B7TNR6"]').innerText();
  assert(/\$249\.99/.test(row45) && /18\.7 in/.test(row45) && /Not listed/.test(row93), 'comparison table contains the 18.7-inch and not-listed rows');
  await page.locator('#splitter-compare').scrollIntoViewIfNeeded();
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(QA_DIR, 'article-so-pilot-compare.png') });
  await page.locator('#so-brief').screenshot({ path: path.join(QA_DIR, 'article-so-pilot.png') });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(PILOT, { waitUntil: 'load' });
  await page.waitForTimeout(300);
  report.soPilot.mobileOverflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  report.soPilot.tableScroll = await page.locator('.so-table-wrap').evaluate(e => e.scrollWidth > e.clientWidth);
  assert(report.soPilot.mobileOverflow <= 1 && report.soPilot.tableScroll, 'pilot table scrolls inside its wrapper with no page overflow at 390');

  // ---------- all 12 guides now carry an SO block + claim ledger ----------
  report.soRollout = GROUPS.map(g => {
    const html = fs.readFileSync(path.join(ROOT, 'blog', g.slug + '.html'), 'utf8');
    const ledgerPath = path.join(ROOT, 'content', 'so-blocks', g.slug + '.claims.json');
    let claims = [];
    try { claims = JSON.parse(fs.readFileSync(ledgerPath, 'utf8')).claims || []; } catch (e) {}
    const markerIds = [...html.matchAll(/<!--\s*claim:([A-Za-z0-9_]+)\s*-->/g)].map(m => m[1]);
    const ids = new Set(claims.map(c => c.id));
    return {
      slug: g.slug,
      blocks: (html.match(/class="so-brief"/g) || []).length,
      picks: (html.match(/<article class="so-pick"/g) || []).length,
      rows: (html.match(/<tr data-code=/g) || []).length,
      sourceItems: (html.match(/<li id="src-/g) || []).length,
      claimMarkers: markerIds.length,
      ledgerClaims: claims.length,
      idsMatch: markerIds.length === claims.length && new Set(markerIds).size === claims.length && markerIds.every(id => ids.has(id)),
    };
  });
  const soBad = report.soRollout.filter(x => x.blocks !== 1 || x.picks < 3 || x.rows < 3 || x.sourceItems < 2 || x.claimMarkers < 8 || !x.idsMatch);
  assert(soBad.length === 0, 'all 12 guides carry an editorial SO block, photo picks, comparison, sources and matched claims: ' + JSON.stringify(soBad));

  // ---------- products page (regression) ----------
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(PRODUCTS_URL, { waitUntil: 'load' });
  await page.waitForTimeout(500);
  report.catalog = {
    title: await page.title(), cards: await page.locator('#grid .card').count(), count: await page.locator('#result-count').innerText(),
    familyOpts: await page.locator('#family option').count(), stageOpts: await page.locator('#stage option').count(),
    skuText: (await page.locator('body').innerText()).includes('SKU'), linksToOldBlog: await page.locator('a[href="index.html#blog"]').count(),
  };
  assert(report.catalog.cards === 169 && report.catalog.count === '169' && report.catalog.familyOpts === 14 && report.catalog.stageOpts === 7, 'catalog includes prune SKUs (169 products, 13 families, 7 stages)');
  assert(!report.catalog.skuText && report.catalog.linksToOldBlog === 0, 'catalog no SKU / no old blog anchor');
  assert(await page.locator('a[href="blog.html"]').count() >= 2, 'catalog links to new blog');
  await page.selectOption('#family', 'Debris forks'); await page.waitForTimeout(150);
  report.catalog.debris = await page.locator('#grid .card:visible').count();
  assert(report.catalog.debris === 10, 'catalog family filter');
  await page.click('#clear'); await page.selectOption('#stage', 'logs'); await page.waitForTimeout(150);
  assert((await page.locator('#grid .card:visible').count()) === 55, 'catalog stage filter');
  await page.click('#clear'); await page.selectOption('#stage', 'prune'); await page.waitForTimeout(150);
  report.catalog.prune = await page.locator('#grid .card:visible').count();
  assert(report.catalog.prune === 8, 'catalog Prune & shape stage now has 8 tools');
  await page.click('#clear'); await page.fill('#q', '5500'); await page.waitForTimeout(150);
  report.catalog.search = await page.locator('#grid .card:visible').count();
  assert(report.catalog.search > 0, 'catalog search');
  await page.click('#clear'); await page.selectOption('#stage', 'prep');
  report.catalog.normalized = {};
  for (const term of ['2,000 lb', '2000 lbs', 'clamp-on', '43"', '43-inch']) {
    await page.fill('#q', term); await page.waitForTimeout(90);
    const names = await page.locator('#grid .card:visible').evaluateAll(es => es.map(e => e.getAttribute('data-name') || ''));
    report.catalog.normalized[term] = names.length;
    assert(names.some(n => n.includes('43″ clamp-on pallet forks, 2,000 lb')), 'normalized search finds the 2,000 lb clamp-on forks for: ' + term);
    if (term === '2,000 lb' || term === '2000 lbs') assert(names.some(n => n.includes('60″ clamp-on pallet forks, 2,000 lb')), '2,000 lb search includes the 60-inch fork');
  }
  await page.click('#clear'); await page.check('#instock'); await page.waitForTimeout(150);
  report.catalog.instock = await page.locator('#grid .card:visible').count();
  assert(report.catalog.instock === 110, 'catalog in stock filter');
  await page.click('#clear');
  await page.selectOption('#sort', 'price-asc'); await page.waitForTimeout(150);
  assert((await page.locator('#grid .card:visible').first().getAttribute('data-price')) === '2499', 'catalog price sort');
  await page.click('#clear');
  await page.goto(PRODUCTS_URL + '?stage=clear', { waitUntil: 'load' }); await page.waitForTimeout(250);
  assert((await page.locator('#stage').inputValue()) === 'clear' && (await page.locator('#grid .card:visible').count()) === 14, 'catalog ?stage=clear');
  report.catalog.responsive = [];
  for (const w of [1440,1024,768,390,320]) {
    await page.setViewportSize({ width: w, height: 900 });
    await page.goto(PRODUCTS_URL, { waitUntil: 'load' }); await page.waitForTimeout(200);
    const m = await page.evaluate(() => ({ vw: innerWidth, sw: document.documentElement.scrollWidth }));
    report.catalog.responsive.push({ width: w, ...m });
    assert(m.sw <= m.vw + 1, 'catalog overflow at ' + w);
  }

  report.errors = errors;
  assert(errors.length === 0, 'no console/page errors: ' + JSON.stringify(errors));
  fs.writeFileSync(path.join(QA_DIR, 'report.json'), JSON.stringify(report, null, 2));
  console.log(JSON.stringify({ main: report.main.stageCount, picks: report.main.totalPicks, scenarioBlocks: report.main.stageScenarioBlocks, guideLinks: report.main.stageGuideLinkCount, faqs: report.main.faq, blog: report.blog.cards, blogFilterClear: report.blog.clearFilter, queryLogs: report.blog.queryLogs, queryCare: report.blog.queryCare, articleFiles: report.articles.fileCount, articleSample: { h1: report.article.h1, recCards: report.article.recCards, ld: report.article.ldType }, catalog: report.catalog.cards, errors }, null, 2));
  await browser.close();
})().catch(err => { console.error('QA FAILED:', err && err.stack ? err.stack : err); process.exit(1); });
