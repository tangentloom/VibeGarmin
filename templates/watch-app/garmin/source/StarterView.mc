import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

class StarterView extends WatchUi.View {
    private var _taps as Lang.Number = 0;
    private var _accentIndex as Lang.Number = 0;
    private var _greeting as Lang.String = "Hello, Garmin!";
    private var _accents as Lang.Array = [0x4FC3F7, 0xFFB74D, 0x81C784, 0xBA68C8];

    function initialize() {
        View.initialize();
        reloadSettings();
    }

    function reloadSettings() as Void {
        var value = Application.Properties.getValue("greeting");
        if (value instanceof Lang.String && (value as Lang.String).length() > 0) {
            _greeting = value as Lang.String;
        } else {
            _greeting = "Hello, Garmin!";
        }
    }

    function onTap() as Void {
        _taps++;
        WatchUi.requestUpdate();
    }

    function nextAccent() as Void {
        _accentIndex = (_accentIndex + 1) % _accents.size();
        WatchUi.requestUpdate();
    }

    function previousAccent() as Void {
        _accentIndex = (_accentIndex + _accents.size() - 1) % _accents.size();
        WatchUi.requestUpdate();
    }

    function reset() as Void {
        _taps = 0;
        WatchUi.requestUpdate();
    }

    function getTapsText() as Lang.String {
        return "Count: " + _taps.toString();
    }

    function onUpdate(dc as Dc) as Void {
        var width = dc.getWidth();
        var height = dc.getHeight();
        var accent = _accents[_accentIndex];
        var titleFont = height >= 250 ? Graphics.FONT_MEDIUM : Graphics.FONT_SMALL;
        var metaFont = Graphics.FONT_XTINY;

        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_BLACK);
        dc.clear();

        // Small accent mark near the top.
        var markW = (height * 28) / 280;
        if (markW < 14) {
            markW = 14;
        }
        dc.setColor(accent, accent);
        dc.fillRectangle(width / 2 - markW / 2, (height * 30) / 280, markW, 2);

        dc.setColor(accent, Graphics.COLOR_TRANSPARENT);
        dc.drawText(width / 2, (height * 38) / 280, metaFont, "VibeGarmin starter", Graphics.TEXT_JUSTIFY_CENTER);

        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(
            width / 2,
            (height * 92) / 280,
            titleFont,
            _ellipsize(dc, _greeting, titleFont, (width * 70) / 100),
            Graphics.TEXT_JUSTIFY_CENTER
        );

        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        dc.drawText(width / 2, (height * 140) / 280, metaFont, "START taps: " + _taps.toString(), Graphics.TEXT_JUSTIFY_CENTER);

        dc.setColor(accent, Graphics.COLOR_TRANSPARENT);
        dc.drawText(width / 2, (height * 168) / 280, metaFont, "UP / DOWN cycles accent", Graphics.TEXT_JUSTIFY_CENTER);

        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        dc.drawText(width / 2, (height * 228) / 280, metaFont, "Hold UP opens menu", Graphics.TEXT_JUSTIFY_CENTER);
        dc.drawText(width / 2, (height * 245) / 280, metaFont, "Edit greeting in app settings", Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function _ellipsize(dc as Dc, text as Lang.String, font, maxWidth as Lang.Number) as Lang.String {
        if (dc.getTextWidthInPixels(text, font) <= maxWidth) {
            return text;
        }
        var trimmed = text;
        while (trimmed.length() > 1 && dc.getTextWidthInPixels(trimmed + "...", font) > maxWidth) {
            trimmed = trimmed.substring(0, trimmed.length() - 1);
        }
        return trimmed + "...";
    }
}
