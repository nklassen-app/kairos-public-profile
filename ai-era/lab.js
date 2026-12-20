"use strict";

/**
 * AI Era — Interactive Question-First Homepage & 2.5D Isometric Polis Controller
 * Self-contained, zero-dependency client-side controller.
 * Runs under CSP: script-src 'self'; connect-src 'none'.
 */
(function () {
  var HOMEPAGE_CONFIG = {
    hero: {
      headline: "What happens when intelligence is no longer a constraint?",
      subheadline:
        "Four lenses on one civilizational shift—history, ethical design, human flourishing, and the new work. - Explore each in the Polis"
    },
    buildings: [
      {
        id: "strategist",
        buildingId: "EXP-01",
        route: "/strategist",
        href: "/strategist/",
        subject: "Civilization",
        title: "The Next Gateway",
        landmark: "Acropolis",
        questionHook:
          "Can AI break the innovation bottleneck—or will it just accelerate the treadmill?",
        description:
          "Some thresholds only open one way. Humanity did not go back on agriculture, or the mechanical engine. I'm a historian by training, and I think we are standing in front of another one-way gateway. For decades innovation has felt like a Red Queen's Race: ever more effort to stay roughly where we are. Is AI the exit? I don't know yet. The Next Gateway is where I work on that question.",
        ctaLabel: "Enter The Next Gateway",
        accent: "amber",
        camX: 135,
        camY: 110,
        zoom: 1.32
      },
      {
        id: "builder",
        buildingId: "EXP-02",
        route: "/builder",
        href: "/builder/",
        subject: "Technology",
        title: "Applied AI Ethics",
        landmark: "Artisan Forge",
        questionHook: "What is an ethical AI product actually good for?",
        description:
          "Most AI ethics tells you what not to build. I keep getting stuck on the question it leaves open: what is an ethical AI product good for? My working answer is that it should leave people with more agency, mastery, and judgment than they had before. In an era where AI can build anything, should we start focusing on products that foster internal goods? I test that answer with my students at CU Boulder and in my own product work. Here is where it stands, and where it still breaks.",
        ctaLabel: "Enter Applied AI Ethics",
        accent: "copper",
        camX: 165,
        camY: -12,
        zoom: 1.32
      },
      {
        id: "philosopher",
        buildingId: "EXP-03",
        route: "/philosopher",
        href: "/philosopher/",
        subject: "Philosophy",
        title: "Garden in the Citadel",
        landmark: "Garden in the Citadel",
        questionHook:
          "When machines take over doing, what does it take to flourish?",
        description:
          "Stoicism has always been the philosophy of turbulent times. It was born as Alexander’s empire came apart, and Marcus Aurelius wrote his Meditations between plague and frontier wars. It is finding its readers again in the AI era. But the Stoicism most people meet is the inner citadel: the mind as a fortress nothing external can breach. I think that is only half the picture. A fortress protects; it doesn’t flourish. Flourishing comes from tending a garden inside the walls. What belongs in that garden is the question I keep bringing to the timeless works of Stoic philosophy.",
        ctaLabel: "Enter Garden in the Citadel",
        accent: "sage",
        camX: -145,
        camY: 15,
        zoom: 1.32
      },
      {
        id: "practitioner",
        buildingId: "EXP-04",
        route: "/practitioner",
        href: "/practitioner/",
        subject: "Practice",
        title: "Kairos OS",
        landmark: "Horologion",
        questionHook: "When machines own the clock, what is left for us?",
        description:
          "The Greeks had two words for time. Chronos is the clock: schedules, backlogs, throughput. Kairos is the right moment, and the nerve to act on it. Machines are about to own Chronos. So what is left for us? My bet is two things. Commitment, because nothing is at stake for a machine. And curiosity, because if AI really is a gateway, nobody has a map of the far side, and exploring is the best thing we bring to it. Kairos OS is the system I’m building to test that bet on my own working days. Some of it works, some doesn’t yet. I write up both.",
        ctaLabel: "Enter Kairos OS",
        accent: "cobalt",
        camX: -40,
        camY: 105,
        zoom: 1.32
      }
    ],
    harbor: {
      id: "about",
      buildingId: "HARBOR",
      route: "/about",
      href: "/about/",
      subject: "Author",
      title: "About Me",
      landmark: "Harbor Stoa",
      questionHook:
        "How do we turn raw information into knowledge we trust and act upon?",
      description:
        "I’m Nikolaus Klassen. My path to the AI era started in the humanities, with a PhD in Classics and Cultural History studying how societies adapt old patterns of thought when their world shifts. Today, I’m a Technical Program Manager at Google, where I help build and deploy agentic AI systems. Between those two worlds, I teach Applied AI Ethics at CU Boulder. Across ancient texts, modern data pipelines, and autonomous agents, I’m drawn to the same underlying question: how do we turn raw information into knowledge we trust and act upon? This island is my workshop for thinking in public across all three roles.",
      ctaLabel: "Enter About Me",
      accent: "amber",
      camX: 15,
      camY: -120,
      zoom: 1.3
    }
  };

  function toBuildingRecord(entry) {
    return {
      id: entry.buildingId,
      slug: entry.id,
      route: entry.route,
      href: entry.href,
      subject: entry.subject,
      landmark: entry.landmark,
      title: entry.title,
      questionHook: entry.questionHook,
      body: entry.description,
      thesis: entry.description,
      ctaLabel: entry.ctaLabel,
      accent: entry.accent,
      camX: entry.camX,
      camY: entry.camY,
      zoom: entry.zoom
    };
  }

  var BUILDINGS = {};
  var ROUTE_TO_BUILDING = {};

  function registerBuilding(entry) {
    var rec = toBuildingRecord(entry);
    BUILDINGS[rec.id] = rec;
    ROUTE_TO_BUILDING[rec.route] = rec.id;
    ROUTE_TO_BUILDING[rec.href] = rec.id;
    ROUTE_TO_BUILDING[rec.slug] = rec.id;
  }

  for (var bi = 0; bi < HOMEPAGE_CONFIG.buildings.length; bi++) {
    registerBuilding(HOMEPAGE_CONFIG.buildings[bi]);
  }
  registerBuilding(HOMEPAGE_CONFIG.harbor);

  function resolveBuildingId(idOrRoute) {
    if (!idOrRoute) {
      return null;
    }
    if (Object.prototype.hasOwnProperty.call(BUILDINGS, idOrRoute)) {
      return idOrRoute;
    }
    if (Object.prototype.hasOwnProperty.call(ROUTE_TO_BUILDING, idOrRoute)) {
      return ROUTE_TO_BUILDING[idOrRoute];
    }
    return null;
  }

  function createLabController() {
    var state = {
      mode: "lab",
      subview: "town",
      sky: "helios",
      mapCollapsed: false,
      activeChamber: null,
      highlightedChamber: null,
      hoveredBuilding: null,
      drawerOpen: false,
      camera: { x: 0, y: 0, zoom: 1 }
    };

    function getState() {
      var focusedId = state.drawerOpen
        ? state.activeChamber
        : state.hoveredBuilding;
      var activeBld = state.activeChamber ? BUILDINGS[state.activeChamber] : null;
      var previewBld = focusedId ? BUILDINGS[focusedId] : null;

      return {
        mode: state.mode,
        subview: state.subview,
        sky: state.sky,
        heroHeadline: HOMEPAGE_CONFIG.hero.headline,
        mapCollapsed: state.mapCollapsed,
        activeChamber: state.activeChamber,
        highlightedChamber: state.highlightedChamber,
        hoveredBuilding: state.hoveredBuilding,
        focusedBuilding: focusedId,
        hoverPillVisible: Boolean(!state.drawerOpen && state.hoveredBuilding),
        cardVisible: Boolean(state.drawerOpen),
        drawerOpen: state.drawerOpen,
        camera: { x: state.camera.x, y: state.camera.y, zoom: state.camera.zoom },
        buildingInfo: activeBld,
        previewInfo: previewBld
      };
    }

    function setSubview(nextSubview) {
      if (nextSubview !== "town" && nextSubview !== "cards") {
        return getState();
      }
      state.mode = "lab";
      state.subview = nextSubview;
      if (nextSubview === "cards") {
        state.hoveredBuilding = null;
      }
      return getState();
    }

    function toggleSky() {
      state.sky = state.sky === "helios" ? "nyx" : "helios";
      return getState();
    }

    function toggleMapCollapsed() {
      state.mapCollapsed = !state.mapCollapsed;
      return getState();
    }

    function hoverBuilding(idOrRoute) {
      var resolved = resolveBuildingId(idOrRoute);
      if (!resolved) {
        state.hoveredBuilding = null;
        return getState();
      }
      state.hoveredBuilding = resolved;
      state.highlightedChamber = resolved;
      return getState();
    }

    function clearHover(idOrRoute) {
      if (!idOrRoute) {
        state.hoveredBuilding = null;
        if (!state.drawerOpen) {
          state.highlightedChamber = null;
        }
        return getState();
      }
      var resolved = resolveBuildingId(idOrRoute);
      if (state.hoveredBuilding === resolved) {
        state.hoveredBuilding = null;
        if (!state.drawerOpen) {
          state.highlightedChamber = null;
        }
      }
      return getState();
    }

    function resetCamera() {
      state.mode = "lab";
      state.subview = "town";
      state.activeChamber = null;
      state.highlightedChamber = null;
      state.hoveredBuilding = null;
      state.drawerOpen = false;
      state.camera = { x: 0, y: 0, zoom: 1 };
      return getState();
    }

    function dismissDrawer() {
      return resetCamera();
    }

    function visitBuilding(idOrRoute) {
      var buildingId = resolveBuildingId(idOrRoute);
      if (!buildingId) {
        return getState();
      }
      var target = BUILDINGS[buildingId];
      state.mode = "lab";
      state.subview = "town";
      state.activeChamber = buildingId;
      state.highlightedChamber = buildingId;
      state.hoveredBuilding = null;
      state.drawerOpen = true;
      state.camera = { x: target.camX, y: target.camY, zoom: target.zoom };
      return getState();
    }

    function toggleBuilding(idOrRoute) {
      var buildingId = resolveBuildingId(idOrRoute);
      if (!buildingId) {
        return resetCamera();
      }
      if (state.drawerOpen && state.activeChamber === buildingId) {
        return resetCamera();
      }
      return visitBuilding(buildingId);
    }

    return {
      HOMEPAGE_CONFIG: HOMEPAGE_CONFIG,
      BUILDINGS: BUILDINGS,
      ROUTE_TO_BUILDING: ROUTE_TO_BUILDING,
      getState: getState,
      setSubview: setSubview,
      toggleSky: toggleSky,
      toggleMapCollapsed: toggleMapCollapsed,
      hoverBuilding: hoverBuilding,
      clearHover: clearHover,
      resetCamera: resetCamera,
      dismissDrawer: dismissDrawer,
      visitBuilding: visitBuilding,
      selectBuilding: visitBuilding,
      toggleBuilding: toggleBuilding
    };
  }

  function bindDom(doc) {
    if (!doc || !doc.body) {
      return null;
    }
    var ctrl = createLabController();
    var subviewButtons = doc.querySelectorAll("[data-subview-select]");
    var buildingNodes = doc.querySelectorAll("[data-building-id]");
    var questionItems = doc.querySelectorAll("[data-question-building]");
    var visitButtons = doc.querySelectorAll("[data-visit-building]");
    var pathNodes = doc.querySelectorAll("[data-path-to]");
    var chamberCards = doc.querySelectorAll("[data-chamber-id]");
    var subviewBlocks = doc.querySelectorAll("[data-subview]");
    var resetCamButtons = doc.querySelectorAll("[data-reset-camera]");

    var skyToggleBtn = doc.getElementById("sky-toggle-btn");
    var mobileMapToggleBtn = doc.getElementById("mobile-map-toggle");
    var polisStageCol = doc.getElementById("polis-stage-column");
    var mapSvgEl = doc.getElementById("citadel-town-map");
    var worldCameraGroup = doc.getElementById("world-camera");
    var mapQuestionPill = doc.getElementById("map-question-pill");
    var mapPillTagEl = doc.getElementById("map-pill-tag");
    var mapPillQuestionEl = doc.getElementById("map-pill-question");

    var inspectorDrawer = doc.getElementById("temple-inspector-drawer");
    var townTitleEl = doc.getElementById("town-hud-building");
    var cardQuestionHookEl = doc.getElementById("inspector-question-hook");
    var cardThesisEl = doc.getElementById("inspector-core-thesis");
    var drawerLinkEl = doc.getElementById("drawer-link");
    var mapStageEl = doc.getElementById("polis-viewport");

    var parallaxOffset = { x: 0, y: 0 };
    var lastTriggerEl = null;

    function updateCameraTransform() {
      if (!worldCameraGroup) {
        return;
      }
      var st = ctrl.getState();
      var tx = st.camera.x + parallaxOffset.x;
      var ty = st.camera.y + parallaxOffset.y;
      var sc = st.camera.zoom;
      worldCameraGroup.style.transform =
        "translate(" + tx + "px, " + ty + "px) scale(" + sc + ")";
    }

    function render() {
      var current = ctrl.getState();
      doc.body.setAttribute("data-subview-mode", current.subview);
      doc.body.setAttribute("data-sky", current.sky);

      if (skyToggleBtn) {
        skyToggleBtn.textContent = current.sky === "helios" ? "☀ Day" : "☾ Night";
      }

      if (polisStageCol) {
        polisStageCol.setAttribute(
          "data-collapsed",
          current.mapCollapsed ? "true" : "false"
        );
      }

      if (mobileMapToggleBtn) {
        mobileMapToggleBtn.setAttribute(
          "aria-expanded",
          current.mapCollapsed ? "false" : "true"
        );
        mobileMapToggleBtn.textContent = current.mapCollapsed
          ? "Show Polis Map"
          : "Hide Polis Map";
      }

      for (var sv = 0; sv < subviewBlocks.length; sv++) {
        var sBlock = subviewBlocks[sv];
        var sType = sBlock.getAttribute("data-subview");
        var hideSub = sType !== current.subview;
        sBlock.hidden = hideSub;
        sBlock.classList.toggle("hidden", hideSub);
      }

      for (var sb = 0; sb < subviewButtons.length; sb++) {
        var sBtn = subviewButtons[sb];
        var isSub =
          sBtn.getAttribute("data-subview-select") === current.subview &&
          !(current.drawerOpen && current.activeChamber === "HARBOR");
        sBtn.setAttribute("aria-pressed", isSub ? "true" : "false");
        sBtn.classList.toggle("is-active", isSub);
      }

      for (var vb = 0; vb < visitButtons.length; vb++) {
        var vBtn = visitButtons[vb];
        var vTarget = vBtn.getAttribute("data-visit-building");
        var isVis = current.drawerOpen && current.activeChamber === vTarget;
        vBtn.setAttribute("aria-pressed", isVis ? "true" : "false");
        vBtn.classList.toggle("is-active", isVis);
      }

      var focusTarget = current.focusedBuilding;
      var hasFocus = Boolean(focusTarget);

      if (mapSvgEl) {
        mapSvgEl.setAttribute("data-focus-active", hasFocus ? "true" : "false");
      }

      for (var b = 0; b < buildingNodes.length; b++) {
        var bNode = buildingNodes[b];
        var bId = bNode.getAttribute("data-building-id");
        var bActive = Boolean(focusTarget && bId === focusTarget);
        var bDimmed = Boolean(hasFocus && bId !== focusTarget);
        bNode.setAttribute("data-active", bActive ? "true" : "false");
        bNode.setAttribute("data-dimmed", bDimmed ? "true" : "false");
      }

      for (var p = 0; p < pathNodes.length; p++) {
        var pNode = pathNodes[p];
        var pTarget = pNode.getAttribute("data-path-to");
        pNode.setAttribute(
          "data-active",
          Boolean(focusTarget && pTarget === focusTarget) ? "true" : "false"
        );
      }

      for (var qi = 0; qi < questionItems.length; qi++) {
        var qItem = questionItems[qi];
        var qId = qItem.getAttribute("data-question-building");
        var qHighlighted = Boolean(focusTarget && qId === focusTarget);
        var qSelected = Boolean(current.drawerOpen && current.activeChamber === qId);
        qItem.setAttribute("data-highlighted", qHighlighted ? "true" : "false");
        qItem.setAttribute("data-selected", qSelected ? "true" : "false");
        var trigger = qItem.querySelector(".question-trigger");
        if (trigger) {
          trigger.setAttribute("aria-expanded", qSelected ? "true" : "false");
        }
      }

      updateCameraTransform();

      if (mapQuestionPill) {
        var showPill = Boolean(current.hoverPillVisible && current.previewInfo);
        mapQuestionPill.setAttribute("data-visible", showPill ? "true" : "false");
        if (showPill && current.previewInfo) {
          if (mapPillTagEl) {
            mapPillTagEl.textContent =
              current.previewInfo.subject + " · " + current.previewInfo.landmark;
          }
          if (mapPillQuestionEl) {
            mapPillQuestionEl.textContent = current.previewInfo.questionHook;
          }
        }
      }

      if (inspectorDrawer) {
        inspectorDrawer.setAttribute(
          "data-open",
          current.drawerOpen ? "true" : "false"
        );
        inspectorDrawer.setAttribute(
          "data-building",
          current.activeChamber || ""
        );
      }

      var info = current.buildingInfo;
      if (info) {
        if (townTitleEl) {
          townTitleEl.textContent = info.title;
        }
        if (cardQuestionHookEl) {
          cardQuestionHookEl.textContent = info.questionHook;
        }
        if (cardThesisEl) {
          cardThesisEl.textContent = info.body;
        }
        if (drawerLinkEl) {
          drawerLinkEl.setAttribute("href", info.href);
          drawerLinkEl.textContent = info.ctaLabel + " →";
        }
      }

      for (var k = 0; k < chamberCards.length; k++) {
        var card = chamberCards[k];
        var cid = card.getAttribute("data-chamber-id");
        card.setAttribute(
          "data-highlighted",
          current.highlightedChamber === cid ? "true" : "false"
        );
      }
    }

    for (var sb = 0; sb < subviewButtons.length; sb++) {
      subviewButtons[sb].addEventListener("click", function (ev) {
        var targetSub = ev.currentTarget.getAttribute("data-subview-select");
        if (targetSub === "town") {
          ctrl.resetCamera();
        } else {
          ctrl.setSubview(targetSub);
        }
        render();
      });
    }

    for (var vb = 0; vb < visitButtons.length; vb++) {
      visitButtons[vb].addEventListener("click", function (ev) {
        lastTriggerEl = ev.currentTarget;
        ctrl.toggleBuilding(ev.currentTarget.getAttribute("data-visit-building"));
        render();
      });
    }

    if (skyToggleBtn) {
      skyToggleBtn.addEventListener("click", function () {
        ctrl.toggleSky();
        render();
      });
    }

    if (mobileMapToggleBtn) {
      mobileMapToggleBtn.addEventListener("click", function () {
        ctrl.toggleMapCollapsed();
        render();
      });
    }

    for (var rc = 0; rc < resetCamButtons.length; rc++) {
      resetCamButtons[rc].addEventListener("click", function () {
        ctrl.dismissDrawer();
        render();
      });
    }

    // Question-first rows: bidirectional hover, keyboard focus, and click-to-inspect
    for (var qi = 0; qi < questionItems.length; qi++) {
      (function (item) {
        var qId = item.getAttribute("data-question-building");
        var trigger = item.querySelector(".question-trigger");
        if (!trigger) {
          return;
        }
        trigger.addEventListener("mouseenter", function () {
          ctrl.hoverBuilding(qId);
          render();
        });
        trigger.addEventListener("mouseleave", function () {
          ctrl.clearHover(qId);
          render();
        });
        trigger.addEventListener("focus", function () {
          ctrl.hoverBuilding(qId);
          render();
        });
        trigger.addEventListener("blur", function () {
          ctrl.clearHover(qId);
          render();
        });
        trigger.addEventListener("click", function () {
          lastTriggerEl = trigger;
          ctrl.toggleBuilding(qId);
          render();
        });
      })(questionItems[qi]);
    }

    // Polis SVG landmarks: bidirectional hover, keyboard focus, click, and Enter/Space
    for (var b = 0; b < buildingNodes.length; b++) {
      buildingNodes[b].addEventListener("mouseenter", function (ev) {
        var bId = ev.currentTarget.getAttribute("data-building-id");
        if (bId) {
          ctrl.hoverBuilding(bId);
          render();
        }
      });
      buildingNodes[b].addEventListener("mouseleave", function (ev) {
        var bId = ev.currentTarget.getAttribute("data-building-id");
        if (bId) {
          ctrl.clearHover(bId);
          render();
        }
      });
      buildingNodes[b].addEventListener("focus", function (ev) {
        var bId = ev.currentTarget.getAttribute("data-building-id");
        if (bId) {
          ctrl.hoverBuilding(bId);
          render();
        }
      });
      buildingNodes[b].addEventListener("blur", function (ev) {
        var bId = ev.currentTarget.getAttribute("data-building-id");
        if (bId) {
          ctrl.clearHover(bId);
          render();
        }
      });
      buildingNodes[b].addEventListener("click", function (ev) {
        ev.stopPropagation();
        lastTriggerEl = ev.currentTarget;
        ctrl.visitBuilding(ev.currentTarget.getAttribute("data-building-id"));
        render();
      });
      buildingNodes[b].addEventListener("keydown", function (ev) {
        if (ev.key === "Enter" || ev.key === " ") {
          ev.preventDefault();
          lastTriggerEl = ev.currentTarget;
          ctrl.visitBuilding(ev.currentTarget.getAttribute("data-building-id"));
          render();
        }
      });
    }

    // Global Escape key dismisses preview drawer cleanly
    doc.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape" && ctrl.getState().drawerOpen) {
        ctrl.dismissDrawer();
        render();
        if (lastTriggerEl && typeof lastTriggerEl.focus === "function") {
          lastTriggerEl.focus();
        }
      }
    });

    // Visitors who ask for less motion get no mouse parallax (the CSS stops the rest).
    var reduceMotion =
      typeof window !== "undefined" &&
      typeof window.matchMedia === "function" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    if (!reduceMotion && mapStageEl && typeof mapStageEl.addEventListener === "function") {
      mapStageEl.addEventListener("mousemove", function (ev) {
        var rect = mapStageEl.getBoundingClientRect();
        if (!rect || !rect.width || !rect.height) return;
        var nx = (ev.clientX - rect.left) / rect.width - 0.5;
        var ny = (ev.clientY - rect.top) / rect.height - 0.5;
        parallaxOffset.x = Math.round(-nx * 18);
        parallaxOffset.y = Math.round(-ny * 12);
        updateCameraTransform();
      });
      mapStageEl.addEventListener("mouseleave", function () {
        parallaxOffset.x = 0;
        parallaxOffset.y = 0;
        updateCameraTransform();
      });
    }

    for (var k = 0; k < chamberCards.length; k++) {
      chamberCards[k].addEventListener("click", function (ev) {
        if (ev.target && ev.target.closest && ev.target.closest("a")) {
          return;
        }
        var cid = ev.currentTarget.getAttribute("data-chamber-id");
        ctrl.visitBuilding(cid);
        render();
      });
    }

    render();
    return ctrl;
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", function () {
        bindDom(document);
      });
    } else {
      bindDom(document);
    }
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      HOMEPAGE_CONFIG: HOMEPAGE_CONFIG,
      BUILDINGS: BUILDINGS,
      ROUTE_TO_BUILDING: ROUTE_TO_BUILDING,
      createLabController: createLabController,
      bindDom: bindDom
    };
  }
})();
