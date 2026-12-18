"use strict";

/**
 * AI Era — 'The Next Gateway' Interactive Temple Scene & Modal Controller
 * Self-contained, zero-dependency vanilla JS under CSP: script-src 'self'; connect-src 'none'.
 * Reads modal copy directly from semantic [data-gateway-content] nodes in strategist/index.html.
 */
(function () {
  function createGatewayController(validIds) {
    var allowed = Array.isArray(validIds) ? validIds.slice() : [];
    var state = {
      openId: null,
      lastOpenId: null
    };

    function getState() {
      return {
        openId: state.openId,
        lastOpenId: state.lastOpenId,
        isOpen: state.openId !== null
      };
    }

    function open(contentId) {
      if (allowed.indexOf(contentId) === -1) {
        return getState();
      }
      state.openId = contentId;
      state.lastOpenId = contentId;
      return getState();
    }

    function close() {
      state.openId = null;
      return getState();
    }

    function handleKeydown(key) {
      if (key === "Escape" && state.openId !== null) {
        return close();
      }
      return getState();
    }

    function handleBackdropClick(isBackdropTarget) {
      if (isBackdropTarget && state.openId !== null) {
        return close();
      }
      return getState();
    }

    return {
      getState: getState,
      open: open,
      close: close,
      handleKeydown: handleKeydown,
      handleBackdropClick: handleBackdropClick
    };
  }

  function initBrowser() {
    if (typeof document === "undefined") {
      return;
    }

    var triggers = Array.prototype.slice.call(
      document.querySelectorAll("[data-content-id]")
    );
    var sources = Array.prototype.slice.call(
      document.querySelectorAll("[data-gateway-content]")
    );
    var modal = document.getElementById("gateway-modal");
    var modalEyebrow = document.getElementById("gateway-modal-eyebrow");
    var modalTitle = document.getElementById("gateway-modal-title");
    var modalBody = document.getElementById("gateway-modal-body");
    var closeBtn = document.getElementById("gateway-modal-close");

    if (!triggers.length || !modal || !modalTitle || !modalBody || !closeBtn) {
      return;
    }

    var sourceMap = {};
    var validIds = [];
    sources.forEach(function (article) {
      var id = article.getAttribute("data-gateway-content");
      if (id) {
        sourceMap[id] = article;
        validIds.push(id);
      }
    });

    var triggerMap = {};
    triggers.forEach(function (btn) {
      var id = btn.getAttribute("data-content-id");
      if (id) {
        triggerMap[id] = btn;
      }
    });

    var controller = createGatewayController(validIds);
    var wasOpen = false;
    var renderedId = null;

    function syncDOM() {
      var snap = controller.getState();

      triggers.forEach(function (btn) {
        var id = btn.getAttribute("data-content-id");
        var isActive = snap.openId === id;
        btn.setAttribute("data-active", isActive ? "true" : "false");
        btn.setAttribute("aria-expanded", isActive ? "true" : "false");
      });

      if (snap.isOpen) {
        if (snap.openId !== renderedId) {
          var source = sourceMap[snap.openId];
          if (source) {
            var eyebrowText = source.getAttribute("data-eyebrow") || "";
            var titleNode = source.querySelector("[data-gateway-title]");
            var bodyNode = source.querySelector("[data-gateway-body]");

            if (modalEyebrow) {
              modalEyebrow.textContent = eyebrowText;
            }
            modalTitle.textContent = titleNode ? titleNode.textContent.trim() : "";

            while (modalBody.firstChild) {
              modalBody.removeChild(modalBody.firstChild);
            }
            if (bodyNode) {
              Array.prototype.forEach.call(bodyNode.childNodes, function (child) {
                modalBody.appendChild(child.cloneNode(true));
              });
            }
          }
          renderedId = snap.openId;
          modalBody.scrollTop = 0;
        }

        modal.hidden = false;
        modal.setAttribute("data-open", "true");
        document.body.setAttribute("data-modal-open", "true");

        if (!wasOpen) {
          closeBtn.focus();
        }
      } else {
        modal.setAttribute("data-open", "false");
        modal.hidden = true;
        document.body.removeAttribute("data-modal-open");
        renderedId = null;

        if (wasOpen && snap.lastOpenId && triggerMap[snap.lastOpenId]) {
          triggerMap[snap.lastOpenId].focus();
        }
      }

      wasOpen = snap.isOpen;
    }

    triggers.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var id = btn.getAttribute("data-content-id");
        controller.open(id);
        syncDOM();
      });
    });

    closeBtn.addEventListener("click", function () {
      controller.close();
      syncDOM();
    });

    modal.addEventListener("click", function (event) {
      var before = controller.getState().isOpen;
      controller.handleBackdropClick(event.target === modal);
      if (before !== controller.getState().isOpen) {
        syncDOM();
      }
    });

    document.addEventListener("keydown", function (event) {
      var before = controller.getState().isOpen;
      controller.handleKeydown(event.key);
      if (before !== controller.getState().isOpen) {
        event.preventDefault();
        syncDOM();
      }
    });

    syncDOM();
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = {
      createGatewayController: createGatewayController
    };
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", initBrowser);
    } else {
      initBrowser();
    }
  }
})();
