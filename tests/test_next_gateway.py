"""Tests for 'The Next Gateway' interactive hero section on /strategist/."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
STRATEGIST_DIR = REPO_ROOT / "strategist"
STRATEGIST_HTML = STRATEGIST_DIR / "index.html"
GATEWAY_JS = STRATEGIST_DIR / "gateway.js"


def _extract_content_block(html: str, content_id: str) -> str:
    pattern = re.compile(
        rf'<article\b[^>]*data-gateway-content="{re.escape(content_id)}"[^>]*>(.*?)</article>',
        re.DOTALL,
    )
    match = pattern.search(html)
    assert match, f"Missing inline content block for content ID '{content_id}'"
    return match.group(1)


def _strip_tags(fragment: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragment)).strip()


def test_next_gateway_replaces_coming_soon_with_temple_scene_and_three_objects() -> None:
    html = STRATEGIST_HTML.read_text(encoding="utf-8")
    assert "Content coming soon" not in html
    assert '<script src="gateway.js" defer></script>' in html
    assert GATEWAY_JS.exists(), "Expected strategist/gateway.js to exist"
    assert not (STRATEGIST_DIR / "content.js").exists(), "Copy must live directly in strategist/index.html"

    # Acropolis temple interior scene and responsive 16:9 desktop / 9:16 mobile framing
    assert 'class="gateway-stage"' in html
    assert 'class="gateway-scene-svg"' in html
    assert re.search(r"aspect-ratio:\s*16\s*/\s*9", html), "Expected 16:9 desktop aspect ratio"
    mobile_block = re.search(r"@media\s*\(max-width:\s*768px\)\s*\{(.*)", html, re.DOTALL)
    assert mobile_block and re.search(r"aspect-ratio:\s*9\s*/\s*16", mobile_block.group(1)), (
        "Expected 9:16 mobile portrait aspect ratio inside max-width: 768px"
    )

    # Three interactive objects with percentage positioning, SVG icons, and chapter captions
    for cid, caption in (
        ("scroll", "The Red Queen’s Race"),
        ("archway", "Two Historic Gateways"),
        ("mirror", "The Next Gateway?"),
    ):
        btn_re = re.compile(
            rf'<button\b[^>]*data-content-id="{cid}"[^>]*>(.*?)</button>',
            re.DOTALL,
        )
        m = btn_re.search(html)
        assert m, f"Missing interactive trigger button for '{cid}'"
        assert "<svg" in m.group(1), f"Trigger '{cid}' should render an SVG object"
        assert caption in m.group(1), f"Trigger '{cid}' missing chapter caption '{caption}'"
        if cid == "mirror":
            assert "pedestal" not in m.group(1).lower(), "Mirror should hang on the wall with no stand/pedestal"
            assert "wall-hook" in m.group(1) or "hanging" in m.group(1).lower(), (
                "Mirror SVG should include wall-hanging mount/cord"
            )
        assert re.search(
            rf'\[data-content-id="{cid}"\][^{{]*\{{[^}}]*left:\s*\d+(?:\.\d+)?%[^}}]*top:\s*\d+(?:\.\d+)?%',
            html,
            re.DOTALL,
        ), f"Object '{cid}' must be positioned with absolute CSS percentages (left% / top%)"

    # Subtle #CBD5E1 vector bloom highlight
    assert re.search(r"#cbd5e1", html, re.IGNORECASE), "Expected #CBD5E1 vector bloom highlight"


def test_next_gateway_modal_markup_and_styles() -> None:
    html = STRATEGIST_HTML.read_text(encoding="utf-8")
    assert 'id="gateway-modal"' in html
    assert 'role="dialog"' in html
    assert 'aria-modal="true"' in html
    assert 'id="gateway-modal-title"' in html
    assert 'id="gateway-modal-body"' in html
    assert 'id="gateway-modal-close"' in html

    assert re.search(r"max-width:\s*640px", html), "Modal must have max-width: 640px"
    assert re.search(r"backdrop-filter:\s*blur\(8px\)", html), "Modal backdrop must blur(8px)"
    assert re.search(r"translateY\(", html), "Modal must use CSS transform slide-up"


def test_next_gateway_inline_copy_matches_content_spec() -> None:
    html = STRATEGIST_HTML.read_text(encoding="utf-8")

    # 1. Scroll
    scroll_html = _extract_content_block(html, "scroll")
    scroll_text = _strip_tags(scroll_html)
    assert "The Red Queen’s Race: A Diagnosis of Technological &amp; Scientific Stagnation" in scroll_html
    assert "Pop culture in the 1980s, from Back to the Future 2 to The Terminator" in scroll_text
    assert "<em>Alice in Wonderland: Through the Looking-Glass</em>" in scroll_html
    assert "<em>The Great Stagnation</em>" in scroll_html
    assert "<em>The Rise and Fall of American Growth</em>" in scroll_html
    assert "<em>Are Ideas Getting Harder to Find?</em>" in scroll_html
    assert "running at full speed on an institutional and physical treadmill." in scroll_text
    # Content rule: no reference to AI in scroll, and no outline-only bullets leaked in
    assert not re.search(r"\bAI\b|artificial intelligence", scroll_text, re.IGNORECASE), (
        "Scroll copy must not reference AI or artificial intelligence"
    )
    assert "18x more researchers" not in scroll_text
    assert "Risk aversion in grant funding" not in scroll_text

    # 2. Archway
    archway_html = _extract_content_block(html, "archway")
    archway_text = _strip_tags(archway_html)
    assert "The Archway: Historical One-Way Gateways" in archway_html
    assert "Human history is shaped by energy bottlenecks." in archway_text
    assert "What defines a One-Way Gateway?" in archway_text
    assert "<ul>" in archway_html
    assert "<strong>Usable Energy, Not Ingenuity, Is the Bottleneck:</strong>" in archway_html
    assert "<strong>Emergent Worlds:</strong>" in archway_html
    assert "<strong>Demographic Ratchets:</strong>" in archway_html

    # 3. Mirror
    mirror_html = _extract_content_block(html, "mirror")
    mirror_text = _strip_tags(mirror_html)
    assert "The Mirror: The Reflective Horizon" in mirror_html
    assert "<strong>complexity</strong>" in mirror_html
    assert "Yet whether AI becomes the next One-Way Gateway remains an open question. It faces a fork:" in mirror_text
    assert "<ul>" in mirror_html
    assert "<strong>Accelerated Reductionism:</strong>" in mirror_html
    assert "<strong>High-Dimensional Synthesis:</strong>" in mirror_html


def test_next_gateway_controller_behavior_in_node() -> None:
    """Exercise strategist/gateway.js state machine & modal lifecycle in Node."""
    script = f"""
const assert = require("assert");
const {{ createGatewayController }} = require({str(GATEWAY_JS)!r});

const ctrl = createGatewayController(["scroll", "archway", "mirror"]);
assert.strictEqual(ctrl.getState().openId, null);
assert.strictEqual(ctrl.getState().isOpen, false);

// Opening each object updates active state
for (const id of ["scroll", "archway", "mirror"]) {{
  const s = ctrl.open(id);
  assert.strictEqual(s.openId, id);
  assert.strictEqual(s.isOpen, true);
}}

// Unknown content ID is ignored safely
const beforeUnknown = ctrl.getState();
const afterUnknown = ctrl.open("nonexistent");
assert.deepStrictEqual(afterUnknown, beforeUnknown);

// Closing clears openId and returns previous trigger id
const closed = ctrl.close();
assert.strictEqual(closed.openId, null);
assert.strictEqual(closed.isOpen, false);
assert.strictEqual(closed.lastOpenId, "mirror");

// Keyboard Escape closes only when open
ctrl.open("scroll");
assert.strictEqual(ctrl.handleKeydown("Enter").isOpen, true);
assert.strictEqual(ctrl.handleKeydown("Escape").isOpen, false);

// Backdrop click closes only when target === backdrop
ctrl.open("archway");
assert.strictEqual(ctrl.handleBackdropClick(false).isOpen, true);
assert.strictEqual(ctrl.handleBackdropClick(true).isOpen, false);

console.log("GATEWAY_NODE_OK");
"""
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=False)
    assert res.returncode == 0, f"Node test failed:\nstdout: {res.stdout}\nstderr: {res.stderr}"
    assert "GATEWAY_NODE_OK" in res.stdout


def test_gateway_js_reads_only_elements_present_on_strategist_page() -> None:
    """Every id and data-* attribute gateway.js queries exists in strategist/index.html."""
    html = STRATEGIST_HTML.read_text(encoding="utf-8")
    js = GATEWAY_JS.read_text(encoding="utf-8")
    missing_ids = sorted(
        i for i in set(re.findall(r'getElementById\("([^"]+)"\)', js)) if f'id="{i}"' not in html
    )
    assert not missing_ids, f"gateway.js looks up ids missing from strategist/index.html: {missing_ids}"
    for attr in set(re.findall(r'querySelector(?:All)?\("\[(data-[\w-]+)\]"\)', js)):
        assert f"{attr}" in html, f"gateway.js binds [{attr}] but strategist/index.html lacks it"


def test_next_gateway_omits_duplicate_lead_and_keeps_objects_prominent_over_soft_columns() -> None:
    """No duplicate homepage summary above the hero; soft architectural columns; large objects on desktop & mobile."""
    html = STRATEGIST_HTML.read_text(encoding="utf-8")
    body = html.split("<body>", 1)[1]
    assert 'class="lead"' not in body
    assert "Some thresholds only open one way." not in body

    # Background temple scene uses soft stone washes/strokes rather than heavy dark ink
    scene_match = re.search(
        r'<svg class="gateway-scene-svg"[^>]*>(.*?)</svg>',
        html,
        re.DOTALL,
    )
    assert scene_match, "Missing background temple SVG"
    assert "#2d2822" not in scene_match.group(1), "Background columns should use softer stone strokes"

    # Desktop object widths are prominent (>= 28%)
    desktop_css = html.split("@media (max-width: 768px)")[0]
    for cid in ("scroll", "archway", "mirror"):
        m = re.search(
            rf'\.gateway-object\[data-content-id="{cid}"\]\s*\{{[^}}]*width:\s*(\d+(?:\.\d+)?)%',
            desktop_css,
            re.DOTALL,
        )
        assert m and float(m.group(1)) >= 28.0, f"Desktop width for '{cid}' should be >= 28%"

    # Mobile object widths fill the 9:16 portrait stage (>= 52%)
    mobile_css = html.split("@media (max-width: 768px)", 1)[1]
    for cid in ("scroll", "archway", "mirror"):
        m = re.search(
            rf'\.gateway-object\[data-content-id="{cid}"\]\s*\{{[^}}]*width:\s*(\d+(?:\.\d+)?)%',
            mobile_css,
            re.DOTALL,
        )
        assert m and float(m.group(1)) >= 52.0, f"Mobile width for '{cid}' should be >= 52%"


def test_next_gateway_init_browser_dom_wiring_in_node() -> None:
    """Exercise initBrowser() DOM cloning, ARIA/data attributes, focus management, and close listeners."""
    script = f"""
const assert = require("assert");
const {{ initBrowser }} = require({str(GATEWAY_JS)!r});

function makeEl(name, attrs = {{}}, text = "") {{
  const el = {{
    name,
    attrs: Object.assign({{}}, attrs),
    textContent: text,
    hidden: false,
    scrollTop: 0,
    childNodes: [],
    listeners: {{}},
    focused: 0,
    get firstChild() {{ return this.childNodes[0] || null; }},
    getAttribute(k) {{ return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; }},
    setAttribute(k, v) {{ this.attrs[k] = String(v); }},
    removeAttribute(k) {{ delete this.attrs[k]; }},
    addEventListener(type, fn) {{ (this.listeners[type] ||= []).push(fn); }},
    dispatch(type, ev = {{}}) {{ (this.listeners[type] || []).forEach(fn => fn(ev)); }},
    appendChild(child) {{ this.childNodes.push(child); return child; }},
    removeChild(child) {{
      const i = this.childNodes.indexOf(child);
      if (i >= 0) this.childNodes.splice(i, 1);
      return child;
    }},
    cloneNode(deep) {{
      const copy = makeEl(this.name, this.attrs, this.textContent);
      if (deep) copy.childNodes = this.childNodes.map(c => c.cloneNode(true));
      return copy;
    }},
    querySelector(sel) {{
      const m = sel.match(/^\\[(data-[\\w-]+)\\]$/);
      if (!m) return null;
      return this.childNodes.find(c => c.getAttribute(m[1]) !== null) || null;
    }},
    focus() {{ this.focused += 1; focusedEl = this; }}
  }};
  return el;
}}

let focusedEl = null;
const triggers = ["scroll", "archway", "mirror"].map(id => makeEl("button", {{ "data-content-id": id }}));
const sources = [
  ["scroll", "Chapter I", "Scroll Title", "Scroll paragraph"],
  ["archway", "Chapter II", "Archway Title", "Archway paragraph"],
  ["mirror", "Chapter III", "Mirror Title", "Mirror paragraph"]
].map(([id, eyebrow, title, bodyText]) => {{
  const art = makeEl("article", {{ "data-gateway-content": id, "data-eyebrow": eyebrow }});
  art.appendChild(makeEl("h2", {{ "data-gateway-title": "" }}, title));
  const body = makeEl("div", {{ "data-gateway-body": "" }});
  body.appendChild(makeEl("p", {{}}, bodyText));
  art.appendChild(body);
  return art;
}});

const modal = makeEl("div", {{ id: "gateway-modal" }});
const modalEyebrow = makeEl("p", {{ id: "gateway-modal-eyebrow" }});
const modalTitle = makeEl("h2", {{ id: "gateway-modal-title" }});
const modalBody = makeEl("div", {{ id: "gateway-modal-body" }});
const closeBtn = makeEl("button", {{ id: "gateway-modal-close" }});
const byId = {{
  "gateway-modal": modal,
  "gateway-modal-eyebrow": modalEyebrow,
  "gateway-modal-title": modalTitle,
  "gateway-modal-body": modalBody,
  "gateway-modal-close": closeBtn
}};
const docListeners = {{}};
const mockDoc = {{
  body: makeEl("body"),
  querySelectorAll(sel) {{
    if (sel === "[data-content-id]") return triggers;
    if (sel === "[data-gateway-content]") return sources;
    return [];
  }},
  getElementById(id) {{ return byId[id] || null; }},
  addEventListener(type, fn) {{ (docListeners[type] ||= []).push(fn); }},
  dispatch(type, ev) {{ (docListeners[type] || []).forEach(fn => fn(ev)); }}
}};

const ctrl = initBrowser(mockDoc);
assert.ok(ctrl, "initBrowser should return controller");
assert.strictEqual(modal.hidden, true);
assert.strictEqual(modal.getAttribute("data-open"), "false");

// Click scroll trigger -> populates modal, sets active/ARIA, focuses close button
triggers[0].dispatch("click");
assert.strictEqual(modal.hidden, false);
assert.strictEqual(modal.getAttribute("data-open"), "true");
assert.strictEqual(mockDoc.body.getAttribute("data-modal-open"), "true");
assert.strictEqual(modalEyebrow.textContent, "Chapter I");
assert.strictEqual(modalTitle.textContent, "Scroll Title");
assert.strictEqual(modalBody.childNodes.length, 1);
assert.strictEqual(modalBody.childNodes[0].textContent, "Scroll paragraph");
assert.strictEqual(triggers[0].getAttribute("data-active"), "true");
assert.strictEqual(triggers[0].getAttribute("aria-expanded"), "true");
assert.strictEqual(triggers[1].getAttribute("data-active"), "false");
assert.strictEqual(focusedEl, closeBtn);

// Click inside panel (not backdrop) keeps modal open and preserves scrollTop & cloned node
modalBody.scrollTop = 120;
const bodyNodeBefore = modalBody.childNodes[0];
modal.dispatch("click", {{ target: modalBody }});
assert.strictEqual(modal.hidden, false);
assert.strictEqual(modalBody.scrollTop, 120);
assert.strictEqual(modalBody.childNodes[0], bodyNodeBefore);

// Backdrop click closes modal and restores focus to scroll trigger
modal.dispatch("click", {{ target: modal }});
assert.strictEqual(modal.hidden, true);
assert.strictEqual(modal.getAttribute("data-open"), "false");
assert.strictEqual(mockDoc.body.getAttribute("data-modal-open"), null);
assert.strictEqual(triggers[0].getAttribute("data-active"), "false");
assert.strictEqual(focusedEl, triggers[0]);

// Click archway -> clears prior scroll body, resets scrollTop, then X close button
triggers[1].dispatch("click");
assert.strictEqual(modalTitle.textContent, "Archway Title");
assert.strictEqual(modalBody.childNodes.length, 1);
assert.strictEqual(modalBody.childNodes[0].textContent, "Archway paragraph");
assert.strictEqual(modalBody.scrollTop, 0);
closeBtn.dispatch("click");
assert.strictEqual(modal.hidden, true);
assert.strictEqual(focusedEl, triggers[1]);

// Click mirror then press Escape
triggers[2].dispatch("click");
assert.strictEqual(modalTitle.textContent, "Mirror Title");
let prevented = false;
mockDoc.dispatch("keydown", {{ key: "Escape", preventDefault() {{ prevented = true; }} }});
assert.strictEqual(prevented, true);
assert.strictEqual(modal.hidden, true);
assert.strictEqual(focusedEl, triggers[2]);

console.log("GATEWAY_DOM_OK");
"""
    res = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=False)
    assert res.returncode == 0, f"Node DOM test failed:\nstdout: {res.stdout}\nstderr: {res.stderr}"
    assert "GATEWAY_DOM_OK" in res.stdout



