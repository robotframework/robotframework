function initDetailsColumnResizing(table) {
    var headers = table.children('thead').find('th');
    headers.slice(0, -1).each(function () {
        var handle = $('<span class="details-col-resizer" title="Drag to resize column"></span>');
        handle.on('click', function (event) { event.stopPropagation(); });
        handle.on('mousedown', startResize);
        handle.appendTo(this);
    });

    function startResize(event) {
        if (event.which !== 1)
            return;
        var handle = $(this);
        var left = handle.closest('th');
        var right = left.nextAll('th:not(.hidden)').first();
        if (!right.length)
            return;
        event.preventDefault();
        event.stopPropagation();
        var widths = headers.map(function () { return this.getBoundingClientRect().width; }).get();
        var leftWidth = widths[headers.index(left)];
        var rightWidth = widths[headers.index(right)];
        var startX = event.pageX;
        var minWidth = 40;
        var minDelta = Math.min(0, minWidth - leftWidth);
        var maxDelta = Math.max(0, rightWidth - minWidth);
        table.addClass('details-resizing');
        headers.each(function (i) {
            this.style.width = widths[i] + 'px';
        });
        handle.addClass('active');
        $(document).on('mousemove.details-column-resize', function (move) {
            var delta = Math.max(minDelta, Math.min(move.pageX - startX, maxDelta));
            left[0].style.width = (leftWidth + delta) + 'px';
            right[0].style.width = (rightWidth - delta) + 'px';
        }).one('mouseup.details-column-resize', function () {
            $(document).off('mousemove.details-column-resize');
            handle.removeClass('active');
        });
    }
}
