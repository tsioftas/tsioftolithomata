// Makes the figures of a journal entry open in the theatron, as one gallery.
// Chart SVGs go in as they are, so they stay sharp and follow the theme.
//
// Runs on the standalone pages (DOMContentLoaded) and on the language shell,
// where journal.js injects the content and calls window.initJournalGallery().

(function () {
    function initJournalGallery() {
        const content = document.querySelector('.journal-entry-content');
        if (!content) {
            return;
        }
        const items = [];
        // Figures, plus images in a table caption (e.g. the CY_7 table key).
        content.querySelectorAll('figure, table > caption').forEach(function (box) {
            const img = box.querySelector('img, svg.fig-svg');
            // An image wrapped in a link (e.g. an embedded figure from another site) opens its link.
            if (!img || img.closest('a')) {
                return;
            }
            const caption = box.tagName === 'FIGURE' ? box.querySelector('figcaption') : box.cloneNode(true);
            if (caption && caption.tagName === 'CAPTION') {
                caption.querySelectorAll('img, svg').forEach(function (el) { el.remove(); });
            }
            const index = items.length;
            const subHtml = caption ? '<div class="lb-figcaption">' + caption.innerHTML + '</div>' : '';
            items.push(img.tagName === 'IMG'
                ? { src: img.getAttribute('src'), subHtml: subHtml }
                : { svg: img, subHtml: subHtml });
            img.style.cursor = 'zoom-in';
            img.addEventListener('click', function () {
                openTheatron(items, index);
            });
        });
    }

    window.initJournalGallery = initJournalGallery;
    document.addEventListener('DOMContentLoaded', initJournalGallery);
})();
