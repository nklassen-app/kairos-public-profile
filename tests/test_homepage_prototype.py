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
        "Explore Now",
        "Enter The Next Gateway",
    ),
    (
        "builder",
        "EXP-02",
        "/builder/",
        "Technology",
        "Applied AI Ethics",
        "What is an ethical AI product actually good for?",
        "In Preparation",
        "Enter Applied AI Ethics",
    ),
    (
        "philosopher",
        "EXP-03",
        "/philosopher/",
        "Philosophy",
        "Garden in the Citadel",
        "When machines take over doing, what does it take to flourish?",
        "In Preparation",
        "Enter Garden in the Citadel",
    ),
    (
        "practitioner",
        "EXP-04",
        "/practitioner/",
        "Practice",
        "Kairos OS",
        "When machines own the clock, what is left for us?",
        "In Preparation",
        "Enter Kairos OS",
    ),
]


def test_hero_intellectual_center_uses_candidate_a_with_no_prototype_switcher() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    js = LAB_JS.read_text(encoding="utf-8")

    assert "AI ERA · A POLIS OF IDEAS" in html
    assert "What happens when intelligence is no longer our primary constraint?" in html
    assert "What happens when intelligence is no longer our primary constraint?" in js
    assert "Four lenses on one civilizational shift—history, ethical design, Stoic flourishing, and the craft of work." in html
    assert "Start with a question—or explore the Polis below." in html
    assert 'id="hero-headline"' in html

    # No internal A/B prototype switcher ships in the public page
    assert "data-headline-variant" not in html
    assert "ab-switcher" not in html
    assert "Hero headline A/B test" not in html
    assert "setHeadlineVariant" not in js


def test_question_first_rows_and_verbatim_prose_preserved() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    js = LAB_JS.read_text(encoding="utf-8")

    for slug, building_id, href, subject, title, hook, status_label, cta_label in QUESTION_HOOKS:
        assert f'data-question-building="{building_id}"' in html, f"Missing question row for {slug}"
        assert subject in html, f"Missing subject tag {subject}"
        assert title in html, f"Missing building title {title}"
        assert hook in html, f"Missing 1-line question hook for {slug}"
        assert hook in js, f"Missing 1-line question hook in lab.js config for {slug}"
        assert status_label in html, f"Missing status indicator {status_label}"
        assert cta_label in html and cta_label in js, f"Missing CTA label {cta_label}"
        assert f'href="{href}"' in html, f"Missing room link {href}"

    for building_id, prose in VERBATIM_DESCRIPTIONS.items():
        assert prose in html, f"Verbatim description altered or missing in HTML for {building_id}"
        assert prose in js, f"Verbatim description altered or missing in lab.js for {building_id}"


def test_split_stage_dimming_bloom_and_mobile_accordion_styles() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")

    # Split-stage grid for desktop and vertical question-first flow below 1024px
    assert 'class="polis-split-stage"' in html
    assert "@media (max-width: 1023px)" in html
    # Inactive building dimming to 0.45 when another building/question is focused
    assert re.search(r"opacity:\s*0\.45", html), "Expected inactive buildings to dim to opacity 0.45"
    # Luminous outline bloom using #CBD5E1 or warm bronze/gold
    assert re.search(r"#cbd5e1|rgba\(\s*203,\s*213,\s*225", html, re.IGNORECASE), (
        "Expected luminous #CBD5E1 outline bloom styling"
    )
    # Floating map question pill and preview drawer
    assert 'id="map-question-pill"' in html
    assert 'id="temple-inspector-drawer"' in html
    assert 'id="inspector-status-badge"' in html
    assert 'id="inspector-question-hook"' in html
    # Mobile collapsible Polis toggle
    assert 'id="mobile-map-toggle"' in html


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
const sandbox = { console, module: { exports: {} }, exports: {} };
vm.createContext(sandbox);
vm.runInContext(labJs, sandbox);

const api = sandbox.module.exports;
if (!api || typeof api.createLabController !== 'function') {
  throw new Error('lab.js must export createLabController');
}
if (!api.HOMEPAGE_CONFIG || !api.HOMEPAGE_CONFIG.hero || !Array.isArray(api.HOMEPAGE_CONFIG.buildings)) {
  throw new Error('lab.js must export HOMEPAGE_CONFIG with hero and buildings array');
}
if (api.HOMEPAGE_CONFIG.buildings.length !== 4) {
  throw new Error(`Expected 4 inquiry buildings in HOMEPAGE_CONFIG, got ${api.HOMEPAGE_CONFIG.buildings.length}`);
}

const ctrl = api.createLabController();

// 1. Default state: unified split Polis view, no drawer open, no dimmed focus, Candidate A locked in
const initial = ctrl.getState();
if (initial.drawerOpen !== false || initial.focusedBuilding !== null || initial.hoverPillVisible !== false) {
  throw new Error(`Unexpected initial state: ${JSON.stringify(initial)}`);
}
if (!initial.heroHeadline.includes('primary constraint')) {
  throw new Error(`Expected Candidate A hero headline, got: ${initial.heroHeadline}`);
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

// 3. Step 2 (Click / Select): opens preview drawer with verbatim description, status, and Enter CTA
const selected = ctrl.visitBuilding('strategist');
if (selected.drawerOpen !== true || selected.activeChamber !== 'EXP-01' || selected.focusedBuilding !== 'EXP-01') {
  throw new Error(`Selecting strategist must open drawer: ${JSON.stringify(selected)}`);
}
if (selected.buildingInfo.statusLabel !== 'Explore Now' || selected.buildingInfo.ctaLabel !== 'Enter The Next Gateway') {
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
const sandbox = { console, module: { exports: {} }, exports: {} };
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
  'town-explorer': makeEl('town-explorer'),
  'map-question-pill': makeEl('map-question-pill'),
  'map-pill-tag': makeEl('map-pill-tag'),
  'map-pill-question': makeEl('map-pill-question'),
  'temple-inspector-drawer': makeEl('temple-inspector-drawer'),
  'town-hud-building': makeEl('town-hud-building'),
  'inspector-route-badge': makeEl('inspector-route-badge'),
  'inspector-status-badge': makeEl('inspector-status-badge'),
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

const buildingNodes = ['AGORA', 'EXP-01', 'EXP-02', 'EXP-03', 'EXP-04', 'HARBOR'].map((bid) =>
  makeEl(`b-${bid}`, { 'data-building-id': bid })
);
const pathNodes = ['EXP-01', 'EXP-02', 'EXP-03', 'EXP-04', 'HARBOR'].map((bid) =>
  makeEl(`p-${bid}`, { 'data-path-to': bid })
);
const subviewButtons = ['town', 'cards'].map((sv) =>
  makeEl(`svb-${sv}`, { 'data-subview-select': sv })
);
const subviewBlocks = ['town', 'cards'].map((sv) =>
  makeEl(`sv-${sv}`, { 'data-subview': sv })
);
const visitButtons = [makeEl('about-btn', { 'data-visit-building': 'HARBOR' })];
const resetCamButtons = [makeEl('close-btn', { 'data-reset-camera': 'true' })];
const chamberCards = [];

const doc = {
  body,
  getElementById(id) { return ids[id] || null; },
  querySelectorAll(sel) {
    const map = {
      '[data-subview-select]': subviewButtons,
      '[data-building-id]': buildingNodes,
      '[data-question-building]': questionItems,
      '[data-visit-building]': visitButtons,
      '[data-path-to]': pathNodes,
      '[data-chamber-id]': chamberCards,
      '[data-subview]': subviewBlocks,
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
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Hover must NOT open full preview drawer');
}

// 2. Keyboard focus on SVG landmark EXP-03 highlights question row EXP-03
questionItems[1]._trigger.dispatch('mouseleave');
const b3 = buildingNodes.find((n) => n.getAttribute('data-building-id') === 'EXP-03');
b3.dispatch('focus');
if (questionItems[2].getAttribute('data-highlighted') !== 'true') {
  throw new Error('Focusing SVG building EXP-03 must highlight matching question row');
}

// 3. Pressing Enter on SVG landmark EXP-01 opens preview drawer with verbatim text & Enter CTA
b1.dispatch('keydown', { key: 'Enter' });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Enter on building must open preview drawer');
}
if (ids['drawer-link'].getAttribute('href') !== '/strategist/' || !ids['drawer-link'].textContent.includes('Enter The Next Gateway')) {
  throw new Error(`Unexpected drawer link: ${ids['drawer-link'].getAttribute('href')} / ${ids['drawer-link'].textContent}`);
}
if (ids['inspector-status-badge'].textContent !== 'Explore Now') {
  throw new Error(`Expected Explore Now status for strategist, got ${ids['inspector-status-badge'].textContent}`);
}

// 4. Global Escape dismisses drawer and returns focus to trigger
for (const fn of (docListeners.keydown || [])) fn({ key: 'Escape' });
if (ids['temple-inspector-drawer'].getAttribute('data-open') !== 'false') {
  throw new Error('Escape must dismiss preview drawer');
}
if (!b1.focused) {
  throw new Error('Escape must return focus to the last trigger element');
}

// 5. Clicking a question row trigger opens its preview/inline accordion and clicking again collapses it
questionItems[0]._trigger.dispatch('click');
if (questionItems[0].getAttribute('data-selected') !== 'true' || ids['temple-inspector-drawer'].getAttribute('data-open') !== 'true') {
  throw new Error('Clicking question trigger EXP-01 must select it and open preview');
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
