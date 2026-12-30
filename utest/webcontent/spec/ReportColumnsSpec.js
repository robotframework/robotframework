describe("Report detail columns", function () {
    var table;

    beforeEach(function () {
        table = $('<table id="test-details" style="width: 600px"><thead><tr>' +
                  '<th><div class="details-col-header">Name</div></th>' +
                  '<th><div class="details-col-header">Documentation</div></th>' +
                  '<th><div class="details-col-header">Status</div></th></tr></thead>' +
                  '<tbody><tr><td><div>First</div></td><td><div>Details</div></td><td><div>PASS</div></td></tr></tbody></table>');
        table.appendTo(document.body);
        initDetailsColumnResizing(table);
    });

    afterEach(function () { table.remove(); });

    function width(column) {
        return table.find('tbody td')[column].getBoundingClientRect().width;
    }

    function drag(firstX, lastX) {
        table.find('th:first .details-col-resizer')
             .trigger($.Event('mousedown', { which: 1, pageX: firstX }));
        $(document).trigger($.Event('mousemove', { pageX: lastX })).trigger('mouseup');
    }

    it("moves the shared boundary without moving the next boundary", function () {
        var name = width(0), doc = width(1), status = width(2);
        drag(100, 130);
        expect(Math.abs(width(0) - (name + 30))).toBeLessThan(1);
        expect(Math.abs(width(1) - (doc - 30))).toBeLessThan(1);
        expect(Math.abs(width(2) - (status))).toBeLessThan(1);
        $(document).trigger($.Event('mousemove', { pageX: 160 }));
        expect(Math.abs(width(0) - (name + 30))).toBeLessThan(1);
    });

    it("resizes against the next visible column when a column is hidden", function () {
        table.find('th, td').filter(':nth-child(2)').addClass('hidden');
        var name = width(0), status = width(2);
        drag(130, 100);
        expect(Math.abs(width(0) - (name - 30))).toBeLessThan(1);
        expect(Math.abs(width(2) - (status + 30))).toBeLessThan(1);
    });
});
