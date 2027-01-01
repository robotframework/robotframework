describe("Testing Matcher", function () {

    it("should match equal string", function () {
        expect(util.Matcher('xxx').matches('xxx')).toBeTruthy();
        expect(util.Matcher('xxx').matches('yyy')).not.toBeTruthy();
    });

    it("should match case and space sensitively", function () {
        var matches = util.Matcher('Hello World').matches;
        expect(matches('hello WORLD')).toBeTruthy();
        expect(matches('HELLOWORLD')).toBeTruthy();
        expect(matches('h e l l o   w o r l d')).toBeTruthy();
    });

    it("should support * wildcard", function () {
        var matches = util.Matcher('Hello*').matches;
        expect(matches('Hello')).toBeTruthy();
        expect(matches('Hello world')).toBeTruthy();
        expect(matches('HELLOWORLD')).toBeTruthy();
        expect(matches('Hillo')).not.toBeTruthy();
    });

    it("should support ? wildcard", function () {
        var matches = util.Matcher('H???o').matches;
        expect(matches('Hello')).toBeTruthy();
        expect(matches('happo')).toBeTruthy();
        expect(matches('Hello!')).not.toBeTruthy();
    });

    it("should escape regexp meta characters", function () {
        var matches = util.Matcher('a+.?').matches;
        expect(matches('a+.x')).toBeTruthy();
        expect(matches('A+.X')).toBeTruthy();
        expect(matches('a+.')).not.toBeTruthy();
        expect(matches('aaa')).not.toBeTruthy();
    });

    it("should match multi line string", function () {
        var matches = util.Matcher('first*last').matches;
        expect(matches('first line\nand last')).toBeTruthy();
        expect(matches('first\nsecond\nthird\nlast')).toBeTruthy();
    });

    it("should support matching any", function () {
        var matchesAny = util.Matcher('ab?d*').matchesAny;
        expect(matchesAny(['xxx', 'abcd'])).toBeTruthy();
        expect(matchesAny(['xxx', 'abc'])).not.toBeTruthy();
        expect(matchesAny([])).not.toBeTruthy();
    });

});

describe("Testing parseQueryString", function () {
    var parse = util.parseQueryString;

    it("should parse empty string", function () {
        expect(parse('')).toEqual({});
    });

    it("should parse one param", function () {
        expect(parse('foo=bar')).toEqual({foo: 'bar'});
    });

    it("should parse multiple params", function () {
        expect(parse('a=1&b=2&c=3')).toEqual({a: '1', b: '2', c: '3'});
    });

    it("should accept param with name alone (i.e. no =)", function () {
        expect(parse('foo')).toEqual({foo: ''});
        expect(parse('foo&bar')).toEqual({foo: '', bar: ''});
        expect(parse('a&b=2&c=&d')).toEqual({a: '', b: '2', c: '', d: ''});
    });

    it("should accept = in value (although it should be encoded)", function () {
        expect(parse('a=1=2&b==')).toEqual({a: '1=2', b: '='});
    });

    it("should convert + to space", function () {
        expect(parse('value=hello+world')).toEqual({value: 'hello world'});
    });

    it("should decode uri", function () {
        expect(parse('value=%26%20%3d')).toEqual({value: '& ='});
    });

});

describe("Time zone for logs and reports", function () {
    var settings;
    var date = new Date(Date.UTC(2024, 0, 1, 0, 15, 30, 123));

    beforeEach(function () {
        settings = window.settings;
        window.settings = {};
    });

    afterEach(function () {
        window.settings = settings;
    });

    it("should use the browser time zone by default", function () {
        var local = new Date(2024, 0, 1, 12, 30);
        expect(util.dateTimeFromDate(local)).toEqual('20240101 12:30:00.000');
    });

    it("should distinguish both occurrences of a repeated local hour in UTC", function () {
        window.settings.timeZoneOffset = 0;
        var first = new Date(Date.UTC(2024, 10, 3, 5, 30));
        var second = new Date(Date.UTC(2024, 10, 3, 6, 30));
        expect(util.timeFromDate(first)).toEqual('05:30:00.000');
        expect(util.timeFromDate(second)).toEqual('06:30:00.000');
        expect(util.createGeneratedString(first)).toEqual('20241103 05:30:00 UTC+00:00');
    });

    it("should apply the offset to the date, time and generated header", function () {
        window.settings.timeZoneOffset = -210;
        expect(util.dateTimeFromDate(date)).toEqual('20231231 20:45:30.123');
        expect(util.createGeneratedString(date)).toEqual('20231231 20:45:30 UTC-03:30');
        window.settings.timeZoneOffset = 345;
        expect(util.createGeneratedString(date)).toEqual('20240101 06:00:30 UTC+05:45');
        expect(date.getTime()).toEqual(Date.UTC(2024, 0, 1, 0, 15, 30, 123));
    });
});
