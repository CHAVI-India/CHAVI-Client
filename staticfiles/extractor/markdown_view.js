/* Generic Rendered/Raw toggle for markdown review panes.
 *
 * Used by:
 *   - extractor/processed_text_view.html (Processed File content card)
 *   - extractor/source_document.html (Source Document panel on the
 *     extraction-job detail page; class-scoped so repeated <details>
 *     instances never collide)
 *
 * The deid review page does NOT use this helper — its page-level toggle
 * also drives deid-tag highlighting and search, so it keeps its own
 * setViewMode() in the template's inline script. It does reuse the
 * .mdview-toggle / .mdview-btn(-active) CSS classes for a shared look.
 *
 * Markup contract (see templates):
 *   <div data-mdview-root>
 *       <span class="mdview-toggle">
 *           <button class="mdview-btn" data-mdview-btn data-mode="rendered">
 *           <button class="mdview-btn" data-mdview-btn data-mode="raw">
 *       </span>
 *       <div data-mdview-pane="rendered">…rendered HTML…</div>
 *       <div data-mdview-pane="raw">…raw text…</div>
 *   </div>
 *
 * State is per root and inferred from which pane is visible on load
 * (default: rendered when a rendered pane exists), so there is no
 * server-side state to keep in sync.
 */
(function () {
    'use strict';

    function rootOf(node) {
        return node.closest('[data-mdview-root]');
    }

    function setMode(root, mode) {
        root.querySelectorAll('[data-mdview-pane]').forEach(function (pane) {
            pane.classList.toggle('hidden', pane.getAttribute('data-mdview-pane') !== mode);
        });
        root.querySelectorAll('[data-mdview-btn]').forEach(function (btn) {
            btn.classList.toggle('mdview-btn-active', btn.getAttribute('data-mode') === mode);
        });
    }

    // Wire buttons via delegation: panels (e.g. the Source Document
    // <details>) may be created/collapsed at any time.
    document.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-mdview-btn]');
        if (!btn) return;
        var root = rootOf(btn);
        if (!root) return;
        // The toggle sits inside the Source Document <summary>: keep the
        // click from also opening/closing the panel.
        e.preventDefault();
        e.stopPropagation();
        setMode(root, btn.getAttribute('data-mode'));
    });

    // On load, mark the active button on every root (rendered panes are the
    // default in the templates; raw-only roots have no rendered pane, so the
    // "raw" button wins). This helper may be loaded from <head>, so wait for
    // the DOM when needed.
    function init() {
        document.querySelectorAll('[data-mdview-root]').forEach(function (root) {
            var hasRendered = root.querySelector('[data-mdview-pane="rendered"]');
            setMode(root, hasRendered ? 'rendered' : 'raw');
        });
    }
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
