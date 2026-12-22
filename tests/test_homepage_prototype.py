"""Tests for the interactive homepage prototype (System Design Document — Change 1)."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess

REPO_ROOT = Path(__file__).resolve().parent.parent
AI_ERA_DIR = REPO_ROOT / "ai-era"
INDEX_HTML = AI_ERA_DIR / "index.html"
LAB_JS = AI_ERA_DIR / "lab.js"

VERBATIM_DESCRIPTIONS = {
    "EXP-01": (
        "Some thresholds only open one way. Humanity did not go back on agriculture, or the mechanical engine. "
        "I'm a historian by training, and I think we are standing in front of another one-way gateway. "
        "For decades innovation has felt like a Red Queen's Race: ever more effort to stay roughly where we are. "
        "Is AI the exit? I don't know yet. The Next Gateway is where I work on that question."
    ),
    "EXP-02": (
        "Most AI ethics tells you what not to build. I keep getting stuck on the question it leaves open: "
        "what is an ethical AI product good for? My working answer is that it should leave people with more agency, "
        "mastery, and judgment than they had before. In an era where AI can build anything, should we start focusing "
        "on products that foster internal goods? I test that answer with my students at CU Boulder and in my own "
        "product work. Here is where it stands, and where it still breaks."
    ),
    "EXP-03": (
        "Stoicism has always been the philosophy of turbulent times. It was born as Alexander’s empire came apart, "
        "and Marcus Aurelius wrote his Meditations between plague and frontier wars. It is finding its readers again "
        "in the AI era. But the Stoicism most people meet is the inner citadel: the mind as a fortress nothing external "
        "can breach. I think that is only half the picture. A fortress protects; it doesn’t flourish. Flourishing comes "
        "from tending a garden inside the walls. What belongs in that garden is the question I keep bringing to the "
        "timeless works of Stoic philosophy."
    ),
    "EXP-04": (
        "The Greeks had two words for time. Chronos is the clock: schedules, backlogs, throughput. Kairos is the right "
        "moment, and the nerve to act on it. Machines are about to own Chronos. So what is left for us? My bet is two "
        "things. Commitment, because nothing is at stake for a machine. And curiosity, because if AI really is a gateway, "
        "nobody has a map of the far side, and exploring is the best thing we bring to it. Kairos OS is the system I’m "
        "building to test that bet on my own working days. Some of it works, some doesn’t yet. I write up both."
    ),
    "HARBOR": (
        "I’m Nikolaus Klassen. My path to the AI era started in the humanities, with a PhD in Classics and Cultural "
        "History studying how societies adapt old patterns of thought when their world shifts. Today, I’m a Technical "
        "Program Manager at Google, where I help build and deploy agentic AI systems. Between those two worlds, I teach "
        "Applied AI Ethics at CU Boulder. Across ancient texts, modern data pipelines, and autonomous agents, I’m drawn "
        "to the same underlying question: how do we turn raw information into knowledge we trust and act upon? This "
        "island is my workshop for thinking in public across all three roles."
    ),
}

QUESTION_HOOKS = [
    (
        "strategist",
        "EXP-01",
        "/strategist/",
        "Civilization",
        "The Next Gateway",
        "Can AI break the innovation bottleneck—or will it just accelerate the treadmill?",
        "Enter The Next Gateway",
    ),
    (
        "builder",
        "EXP-02",
        "/builder/",
        "Technology",
        "Applied AI Ethics",
        "What is an ethical AI product actually good for?",
        "Enter Applied AI Ethics",
    ),
    (
        "philosopher",
        "EXP-03",
        "/philosopher/",
        "Philosophy",
        "Garden in the Citadel",
        "When machines take over doing, what does it take to flourish?",
        "Enter Garden in the Citadel",
    ),
    (
        "practitioner",
        "EXP-04",
        "/practitioner/",
        "Practice",
        "Kairos OS",
        "When machines own the clock, what is left for us?",
        "Enter Kairos OS",
    ),
]


def test_decluttered_header_hero_and_empty_island_center() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    js = LAB_JS.read_text(encoding="utf-8")

    # Top title simplified and aligned with inquiry text below; duplicate red eyebrow & prompt removed
    assert "Living in the AI Era" in html
    assert "A Polis of Ideas." not in html
    assert "AI ERA · A POLIS OF IDEAS" not in html
    assert "hero-eyebrow" not in html
    assert "What happens when intelligence is no longer a constraint?" in html
    assert (
        "Four lenses on one civilizational shift—history, ethical design, human flourishing, and the new work. Choose a building to explore."
        in html
    )
    assert "the ideas in the Polis" not in html and "the ideas in the Polis" not in js
    assert "Start with a question—or explore the Polis below." not in html
    assert "Interactive Polis Map" not in html
    assert "Hide Polis Map" in html
    assert 'id="hero-headline"' in html

    # Explorer face & center Agora altar removed so center of island stays empty for future forum
    assert 'id="town-explorer"' not in html
    assert 'data-building-id="AGORA"' not in html

    # Status pills ("Explore Now" / "In Preparation") removed everywhere
    assert "Explore Now" not in html and "Explore Now" not in js
    assert "In Preparation" not in html and "In Preparation" not in js
    assert "status-pill" not in html

    # Drawer header stripped down to only "Back to the Polis"
    assert "Back to the Polis" in html
    assert "Full Polis" not in html
    assert 'id="inspector-route-badge"' not in html
    assert 'id="inspector-status-badge"' not in html

    # Card titles drop role prefixes ("The Strategist:", "The Builder:", etc.)
    for old_role_title in (
        "The Strategist: The Next Gateway",
        "The Builder: Applied AI Ethics",
        "The Philosopher: Garden in the Citadel",
        "The Practitioner: Kairos OS",
        "Harbor Stoa: About Me",
    ):
        assert old_role_title not in html, f"Role prefix should be removed from card title: {old_role_title}"
        assert old_role_title not in js, f"Role prefix should be removed from lab.js title: {old_role_title}"

    # Card Grid view and redundant Polis/Card Grid mode buttons removed
    assert "Card Grid" not in html
    assert "bento-grid" not in html
    assert "chamber-card" not in html
    assert "data-subview" not in html
    assert "setSubview" not in js

    # No internal A/B prototype switcher ships in the public page
    assert "data-headline-variant" not in html
    assert "ab-switcher" not in html
    assert "Hero headline A/B test" not in html
    assert "setHeadlineVariant" not in js


def test_question_first_rows_and_verbatim_prose_preserved() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    js = LAB_JS.read_text(encoding="utf-8")

    for slug, building_id, href, subject, title, hook, cta_label in QUESTION_HOOKS:
        assert f'data-question-building="{building_id}"' in html, f"Missing question row for {slug}"
        assert subject in html, f"Missing subject tag {subject}"
        assert title in html, f"Missing building title {title}"
        assert hook in html, f"Missing 1-line question hook for {slug}"
        assert hook in js, f"Missing 1-line question hook in lab.js config for {slug}"
        assert cta_label in html and cta_label in js, f"Missing CTA label {cta_label}"
        assert f'href="{href}"' in html, f"Missing room link {href}"

        # Building name (.landmark-label) must appear before playing field (.subject-tag) on each card
        card_match = re.search(
            rf'<li[^>]*data-question-building="{building_id}"[^>]*>(.*?)</li>',
            html,
            re.DOTALL,
        )
        assert card_match, f"Missing card markup for {building_id}"
        card_html = card_match.group(1)
        assert card_html.index('class="landmark-label"') < card_html.index('class="subject-tag"'), (
            f"Building name must come before playing field ({subject}) on card {building_id}"
        )

    for building_id, prose in VERBATIM_DESCRIPTIONS.items():
        assert prose in js, f"Verbatim description altered or missing in lab.js for {building_id}"
        if building_id != "HARBOR":
            assert prose in html, f"Verbatim description altered or missing in HTML for {building_id}"


def test_split_stage_dimming_bloom_and_mobile_accordion_styles() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")

    # Unified vertical layout on desktop & mobile: Hero -> Polis Map -> Question Cards below
    assert 'class="polis-split-stage"' in html
    assert html.index('class="inquiry-hero"') < html.index('id="polis-stage-column"') < html.index('class="question-list"')
    assert re.search(r"\.question-list\s*\{[^}]*grid-template-columns:\s*repeat\(2", html), (
        "Desktop question cards should sit below the Polis map in a balanced 2-column grid"
    )
    assert "@media (max-width: 1023px)" in html
    # Header left alignment matches inquiry panel padding (2.15rem)
    assert re.search(r"\.header-inner\s*\{[^}]*padding:\s*0\s+2\.15rem", html)
    # Inactive building dimming to 0.45 when another building/question is focused
    assert re.search(r"opacity:\s*0\.45", html), "Expected inactive buildings to dim to opacity 0.45"
    # Luminous outline bloom using #CBD5E1 or warm bronze/gold
    assert re.search(r"#cbd5e1|rgba\(\s*203,\s*213,\s*225", html, re.IGNORECASE), (
        "Expected luminous #CBD5E1 outline bloom styling"
    )
    # Prominent terracotta question hook on preview drawer (>= 1.1rem, semibold/bold)
    q_style = re.search(r"\.inspector-question-hook\s*\{([^}]*)\}", html)
    assert q_style and "font-weight: 600" in q_style.group(1)
    size_match = re.search(r"font-size:\s*([\d.]+)rem", q_style.group(1))
    assert size_match and float(size_match.group(1)) >= 1.1
    # Floating map question pill and preview drawer
    assert 'id="map-question-pill"' in html
    assert 'id="temple-inspector-drawer"' in html
    assert 'id="inspector-question-hook"' in html

    # Enlarged role-free building names on the Polis SVG (desktop & mobile)
    pill_text_rule = re.search(r"\.town-building\s+\.building-pill-text\s*\{([^}]*)\}", html)
    assert pill_text_rule, "Expected .building-pill-text rule"
    pill_font = re.search(r"font-size:\s*([\d.]+)px", pill_text_rule.group(1))
    assert pill_font and float(pill_font.group(1)) >= 15.0, "Building names on desktop map must be enlarged (>=15px)"
    for pill_html in re.findall(r'<g class="building-pill-inner">(.*?)</g>', html, re.DOTALL):
        for role_slug in ("/strategist", "/practitioner", "/builder", "/philosopher", "/about"):
            assert role_slug not in pill_html, f"Role slug {role_slug} must be removed from building pill"

    # Mobile collapsible Polis toggle with no top dividing line, aspect-ratio-fitted expanded island, and larger pills
    assert 'id="mobile-map-toggle"' in html
    mobile_css = html.split("@media (max-width: 1023px)")[1]
    stage_rule = re.search(r"\.polis-stage-column\s*\{([^}]*)\}", mobile_css)
    assert stage_rule and "border-top" not in stage_rule.group(1), "Remove top divider line above mobile Polis"
    bar_rule = re.search(r"\.mobile-map-bar\s*\{([^}]*)\}", mobile_css)
    assert bar_rule and "border-bottom" not in bar_rule.group(1), "Remove divider line under mobile map bar"
    canvas_rule = re.search(r"\.polis-canvas\s*\{([^}]*)\}", mobile_css)
    assert canvas_rule and "aspect-ratio: 5 / 4" in canvas_rule.group(1), (
        "Mobile .polis-canvas should use 5/4 aspect-ratio so the full top of the island is uncropped"
    )
    assert "max-height: 52vh" not in canvas_rule.group(1), (
        "Remove tight 52vh height cap that cropped Acropolis and Horologion on mobile"
    )
    svg_rule = re.search(r"\.polis-svg\s*\{([^}]*)\}", mobile_css)
    assert svg_rule
    mob_scale = re.search(r"scale\(([\d.]+)\)", svg_rule.group(1))
    assert mob_scale and float(mob_scale.group(1)) >= 1.15, "Mobile .polis-svg should keep expanded island framing"
    assert "translateY(-" not in svg_rule.group(1), (
        "Mobile .polis-svg must not shift upward (negative translateY crops Acropolis and Horologion)"
    )
    mob_pill_rule = re.search(r"\.building-pill-inner\s*\{([^}]*)\}", mobile_css)
    assert mob_pill_rule
    mob_pill_scale = re.search(r"scale\(([\d.]+)\)", mob_pill_rule.group(1))
    assert mob_pill_scale and float(mob_pill_scale.group(1)) >= 1.55, "Mobile building names must be enlarged"


def test_expanded_island_and_gently_enlarged_buildings() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")

    # Island terrain wrapper expands the Greek island to reduce excess surrounding water
    island_match = re.search(
        r'<g\s+id="polis-island-world"\s+transform="translate\([^)]+\)\s+scale\(([\d.]+),\s*([\d.]+)\)',
        html,
    )
    assert island_match, "Expected #polis-island-world group with expansion scale transform"
    sx, sy = float(island_match.group(1)), float(island_match.group(2))
    assert sx >= 1.15 and sy >= 1.15, f"Expected island expansion >= 1.15, got ({sx}, {sy})"

    # Each of the 5 interactive buildings gently expands its architecture via an inner .building-scale group
    scales = re.findall(r'<g\s+class="building-scale"\s+transform="[^"]*scale\(([\d.]+)\)', html)
    assert len(scales) == 5, f"Expected 5 gently expanded building groups, found {len(scales)}"
    for val in scales:
        factor = float(val)
        assert 1.08 <= factor <= 1.25, f"Expected gentle building scale in [1.08, 1.25], got {factor}"


def test_horologion_tower_has_flat_roof_not_pointed_spire() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    assert 'id="horologion-flat-roof"' in html, "Expected flat roof group on the Horologion tower"
    assert "910,132" not in html, "Pointed spire peak (910,132) must be removed from the Horologion tower"


def test_interactive_hook_controller_and_dom_sync_in_node() -> None:
    """Verify decoupled config, bidirectional sync, two-step disclosure, Escape, and A/B headline switch."""
    node_script = r"""
const fs = require('fs');
const vm = require('vm');

const labJs = fs.readFileSync(process.argv[1], 'utf8');
const sandbox = { console, window: { innerWidth: 1280 }, module: { exports: {} }, exports: {} };
vm.createContext(sandbox);
vm.runInContext(labJs, sandbox);

const api = sandbox.module.exports;
if (!api || typeof api.createLabController !== 'function') {
  throw new Error('lab.js must export createLabController');
}
if (!api.HOMEPAGE_CONFIG || !Array.isArray(api.HOMEPAGE_CONFIG.buildings)) {
  throw new Error('lab.js must export HOMEPAGE_CONFIG with buildings array');
}
if (api.HOMEPAGE_CONFIG.buildings.length !== 4) {
  throw new Error(`Expected 4 inquiry buildings in HOMEPAGE_CONFIG, got ${api.HOMEPAGE_CONFIG.buildings.length}`);
}

const ctrl = api.createLabController();

// 1. Default state: unified Polis view, no drawer open, no dimmed focus
const initial = ctrl.getState();
if (initial.drawerOpen !== false || initial.focusedBuilding !== null || initial.hoverPillVisible !== false) {
  throw new Error(`Unexpected initial state: ${JSON.stringify(initial)}`);
}

// 2. Step 1 (Hover / Focus): highlights building & shows floating question pill, does NOT auto-open full drawer
const hovered = ctrl.hoverBuilding('EXP-02');
if (hovered.focusedBuilding !== 'EXP-02' || hovered.hoverPillVisible !== true || hovered.drawerOpen !== false) {
  throw new Error(`Hover must sync highlight & floating pill without opening drawer: ${JSON.stringify(hovered)}`);
}
if (!hovered.previewInfo || hovered.previewInfo.questionHook !== 'What is an ethical AI product actually good for?') {
  throw new Error('Hover previewInfo missing questionHook');
}

// Clearing hover restores calm default state
const cleared = ctrl.clearHover();
if (cleared.focusedBuilding !== null || cleared.hoverPillVisible !== false || cleared.drawerOpen !== false) {
  throw new Error('clearHover must clear highlight when drawer is closed');
}

// 3. Step 2 (Click / Select): opens preview drawer with verbatim description, area title, and Enter CTA
const selected = ctrl.visitBuilding('strategist');
if (selected.drawerOpen !== true || selected.activeChamber !== 'EXP-01' || selected.focusedBuilding !== 'EXP-01') {
  throw new Error(`Selecting strategist must open drawer: ${JSON.stringify(selected)}`);
}
if (selected.buildingInfo.title !== 'The Next Gateway' || selected.buildingInfo.ctaLabel !== 'Enter The Next Gateway') {
  throw new Error(`Unexpected strategist metadata: ${JSON.stringify(selected.buildingInfo)}`);
}

// 4. ESC / dismissDrawer closes drawer and resets camera
const dismissed = ctrl.dismissDrawer();
if (dismissed.drawerOpen !== false || dismissed.focusedBuilding !== null || dismissed.camera.zoom !== 1) {
  throw new Error(`dismissDrawer failed: ${JSON.stringify(dismissed)}`);
}

// 5. Mobile map collapse toggle
const collapsed = ctrl.toggleMapCollapsed();
if (collapsed.mapCollapsed !== true) {
  throw new Error('Expected toggleMapCollapsed to set mapCollapsed=true');
}

// 7. Harbor Stoa (/about) still inspectable and toggleBuilding opens then closes
const harbor = ctrl.visitBuilding('HARBOR');
if (harbor.drawerOpen !== true || harbor.activeChamber !== 'HARBOR' || harbor.buildingInfo.href !== '/about/') {
  throw new Error('Harbor Stoa inspection broken');
}
const toggledOff = ctrl.toggleBuilding('HARBOR');
if (toggledOff.drawerOpen !== false || toggledOff.activeChamber !== null) {
  throw new Error('toggleBuilding on active building must close drawer');
}
const toggledOn = ctrl.toggleBuilding('EXP-04');
if (toggledOn.drawerOpen !== true || toggledOn.activeChamber !== 'EXP-04') {
  throw new Error('toggleBuilding on closed building must open drawer');
}

console.log('HOMEPAGE_PROTOTYPE_OK');
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(LAB_JS)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0 and "HOMEPAGE_PROTOTYPE_OK" in res.stdout, (
        f"Node homepage prototype test failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}"
    )


def test_bind_dom_bidirectional_sync_and_keyboard_escape_in_node() -> None:
    """Exercise bindDom() with a mock DOM to verify bidirectional hover/focus, dimming, drawer, and Escape."""
    node_script = r"""
const fs = require('fs');
const vm = require('vm');

const labJs = fs.readFileSync(process.argv[1], 'utf8');
const sandbox = { console, window: { innerWidth: 1280 }, module: { exports: {} }, exports: {} };
vm.createContext(sandbox);
vm.runInContext(labJs, sandbox);

function makeEl(id, attrs) {
  const listeners = {};
  const attrMap = Object.assign({}, attrs || {});
  const classSet = new Set();
  const children = [];
  const el = {
    id: id || '',
    attrs: attrMap,
    textContent: '',
    hidden: false,
    focused: false,
    style: {},
    classList: {
      toggle(cls, force) {
        if (force) classSet.add(cls); else classSet.delete(cls);
      },
      contains(cls) { return classSet.has(cls); }
    },
    getAttribute(k) { return k in attrMap ? attrMap[k] : null; },
    setAttribute(k, v) { attrMap[k] = String(v); },
    addEventListener(ev, fn) { (listeners[ev] = listeners[ev] || []).push(fn); },
    dispatch(ev, extra) {
      const e = Object.assign({
        currentTarget: el,
        target: el,
        preventDefault() {},
        stopPropagation() {}
      }, extra || {});
      for (const fn of (listeners[ev] || [])) fn(e);
    },
    focus() { el.focused = true; },
    contains(other) { return other === el || children.includes(other); },
    closest(sel) {
      if (sel === '#temple-inspector-drawer' && el.id === 'temple-inspector-drawer') return el;
      if (sel === '.question-inline-panel' && el.attrs['data-mock-inline'] === 'true') return el;
      return null;
    },
    querySelector(sel) {
      if (sel === '.question-trigger') return children[0] || null;
      return null;
    },
    _addChild(c) { children.push(c); }
  };
  return el;
}

const body = makeEl('body');
const docListeners = {};

const ids = {
  'sky-toggle-btn': makeEl('sky-toggle-btn'),
  'hero-headline': makeEl('hero-headline'),
  'mobile-map-toggle': makeEl('mobile-map-toggle'),
  'polis-stage-column': makeEl('polis-stage-column'),
  'citadel-town-map': makeEl('citadel-town-map'),
  'world-camera': makeEl('world-camera'),
  'map-question-pill': makeEl('map-question-pill'),
  'map-pill-tag': makeEl('map-pill-tag'),
  'map-pill-question': makeEl('map-pill-question'),
  'temple-inspector-drawer': makeEl('temple-inspector-drawer'),
  'town-hud-building': makeEl('town-hud-building'),
  'inspector-question-hook': makeEl('inspector-question-hook'),
  'inspector-core-thesis': makeEl('inspector-core-thesis'),
  'drawer-link': makeEl('drawer-link'),
  'polis-viewport': makeEl('polis-viewport')
};

const questionItems = ['EXP-01', 'EXP-02', 'EXP-03', 'EXP-04'].map((bid) => {
  const item = makeEl(`q-${bid}`, { 'data-question-building': bid });
  const trigger = makeEl(`t-${bid}`);
  item._addChild(trigger);
  item._trigger = trigger;
  return item;
});

const buildingNodes = ['EXP-01', 'EXP-02', 'EXP-03', 'EXP-04', 'HARBOR'].map((bid) =>
  makeEl(`b-${bid}`, { 'data-building-id': bid })
);
const pathNodes = ['EXP-01', 'EXP-02', 'EXP-03', 'EXP-04', 'HARBOR'].map((bid) =>
  makeEl(`p-${bid}`, { 'data-path-to': bid })
);
const visitButtons = [makeEl('about-btn', { 'data-visit-building': 'HARBOR' })];
const resetCamButtons = [makeEl('close-btn', { 'data-reset-camera': 'true' })];
const outsideEl = makeEl('aegean-sea-bg');
const insideDrawerChild = makeEl('drawer-text');
ids['temple-inspector-drawer']._addChild(insideDrawerChild);

const doc = {
  body,
  getElementById(id) { return ids[id] || null; },
  querySelectorAll(sel) {
    const map = {
      '[data-building-id]': buildingNodes,
      '[data-question-building]': questionItems,
      '[data-visit-building]': visitButtons,
      '[data-path-to]': pathNodes,
      '[data-reset-camera]': resetCamButtons
    };
    return map[sel] || [];
  },
  addEventListener(ev, fn) { (docListeners[ev] = docListeners[ev] || []).push(fn); }
};

sandbox.module.exports.bindDom(doc);

// 1. Hovering question EXP-02 lights up building EXP-02, dims others, shows floating pill, keeps drawer closed
questionItems[1]._trigger.dispatch('mouseenter');
if (ids['citadel-town-map'].getAttribute('data-focus-active') !== 'true') {
  throw new Error('SVG data-focus-active should be true on question hover');
}
const b1 = buildingNodes.find((n) => n.getAttribute('data-building-id') === 'EXP-01');
const b2 = buildingNodes.find((n) => n.getAttribute('data-building-id') === 'EXP-02');
if (b2.getAttribute('data-active') !== 'true' || b1.getAttribute('data-dimmed') !== 'true') {
  throw new Error('Bidirectional hover must activate EXP-02 and dim EXP-01');
}
if (ids['map-question-pill'].getAttribute('data-visible') !== 'true') {
  throw new Error('Hover must show floating question pill');
}
if (ids['map-pill-tag'].textContent !== 'Artisan Forge · Technology') {
  throw new Error(`Expected Building · Playing Field in map pill, got ${ids['map-pill-tag'].textContent}`);
}
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Hover must NOT open full preview drawer');
}

// 2. Keyboard focus/blur on question triggers and SVG landmarks sync & clear highlights bidirectionally
questionItems[1]._trigger.dispatch('mouseleave');
questionItems[0]._trigger.dispatch('focus');
if (b1.getAttribute('data-active') !== 'true') {
  throw new Error('Focusing question trigger EXP-01 must highlight SVG building EXP-01');
}
questionItems[0]._trigger.dispatch('blur');
if (b1.getAttribute('data-active') !== 'false') {
  throw new Error('Blurring question trigger EXP-01 must clear SVG building highlight');
}

const b3 = buildingNodes.find((n) => n.getAttribute('data-building-id') === 'EXP-03');
b3.dispatch('mouseenter');
if (questionItems[2].getAttribute('data-highlighted') !== 'true') {
  throw new Error('Hovering SVG building EXP-03 must highlight matching question row');
}
b3.dispatch('mouseleave');
if (questionItems[2].getAttribute('data-highlighted') !== 'false') {
  throw new Error('Leaving SVG building EXP-03 must clear question row highlight');
}
b3.dispatch('focus');
if (questionItems[2].getAttribute('data-highlighted') !== 'true') {
  throw new Error('Focusing SVG building EXP-03 must highlight matching question row');
}
b3.dispatch('blur');
if (questionItems[2].getAttribute('data-highlighted') !== 'false') {
  throw new Error('Blurring SVG building EXP-03 must clear question row highlight');
}

// 3. Pressing Enter on SVG landmark EXP-01 opens preview drawer with area title, verbatim text & Enter CTA
b1.dispatch('keydown', { key: 'Enter' });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Enter on building must open preview drawer');
}
if (ids['town-hud-building'].textContent !== 'The Next Gateway') {
  throw new Error(`Expected role-free area title 'The Next Gateway', got ${ids['town-hud-building'].textContent}`);
}
if (ids['drawer-link'].getAttribute('href') !== '/strategist/' || !ids['drawer-link'].textContent.includes('Enter The Next Gateway')) {
  throw new Error(`Unexpected drawer link: ${ids['drawer-link'].getAttribute('href')} / ${ids['drawer-link'].textContent}`);
}

// 4. Global Escape dismisses drawer and returns focus to trigger
for (const fn of (docListeners.keydown || [])) fn({ key: 'Escape' });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Escape must dismiss preview drawer');
}
if (!b1.focused) {
  throw new Error('Escape must return focus to the last trigger element');
}

// 5. Clicking a question row trigger opens its preview/inline accordion, scrolls Polis into view on desktop, and clicking again collapses it
let scrolledOpts = null;
ids['polis-stage-column'].scrollIntoView = (opts) => { scrolledOpts = opts; };
questionItems[0]._trigger.dispatch('click');
if (questionItems[0].getAttribute('data-selected') !== 'true' || ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Clicking question trigger EXP-01 must select it and open preview');
}
if (!scrolledOpts || scrolledOpts.block !== 'nearest') {
  throw new Error('Clicking a card below the Polis on desktop must scroll Polis stage into view');
}
questionItems[0]._trigger.dispatch('click');
if (questionItems[0].getAttribute('data-selected') !== 'false' || ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Clicking active question trigger EXP-01 again must toggle it closed');
}

// 7. Clicking About Me ([data-visit-building="HARBOR"]) toggles Harbor Stoa preview open and closed
visitButtons[0].dispatch('click');
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true' || ids['temple-inspector-drawer'].getAttribute('data-building') !== 'HARBOR') {
  throw new Error('Clicking About Me must open Harbor Stoa preview');
}
visitButtons[0].dispatch('click');
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Clicking About Me again must close Harbor Stoa preview');
}

// 8. Clicking #mobile-map-toggle collapses and expands the Polis map stage
ids['mobile-map-toggle'].dispatch('click');
if (ids['polis-stage-column'].getAttribute('data-collapsed') !== 'true' || ids['mobile-map-toggle'].getAttribute('aria-expanded') !== 'false') {
  throw new Error('Clicking #mobile-map-toggle must collapse Polis stage');
}
ids['mobile-map-toggle'].dispatch('click');
if (ids['polis-stage-column'].getAttribute('data-collapsed') !== 'false' || ids['mobile-map-toggle'].getAttribute('aria-expanded') !== 'true') {
  throw new Error('Clicking #mobile-map-toggle again must expand Polis stage');
}

// 9. Clicking inside the open card or mobile inline panel keeps it open; clicking outside dismisses it back to full Polis
b1.dispatch('click');
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Expected click on building to open drawer before outside-click check');
}
for (const fn of (docListeners.click || [])) fn({ target: insideDrawerChild });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Clicking inside the preview card must NOT dismiss it');
}
const inlinePanelChild = makeEl('inline-text', { 'data-mock-inline': 'true' });
for (const fn of (docListeners.click || [])) fn({ target: inlinePanelChild });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Clicking inside an open mobile inline panel must NOT dismiss it');
}
const closestDrawerTarget = {
  closest(sel) { return sel === '#temple-inspector-drawer' ? ids['temple-inspector-drawer'] : null; }
};
for (const fn of (docListeners.click || [])) fn({ target: closestDrawerTarget });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Clicking a target matching closest(#temple-inspector-drawer) must NOT dismiss it');
}
ids['sky-toggle-btn'].dispatch('click');
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Toggling Day/Night must NOT dismiss the open preview card');
}
for (const fn of (docListeners.click || [])) fn({ target: outsideEl });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Clicking outside the preview card must dismiss it back to full Polis');
}

console.log('BIND_DOM_SYNC_OK');
"""
    res = subprocess.run(
        ["node", "-e", node_script, str(LAB_JS)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0 and "BIND_DOM_SYNC_OK" in res.stdout, (
        f"Node bindDom sync test failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}"
    )
