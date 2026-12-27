import Toybox.Lang;
import Toybox.WatchUi;

// Portable behavior mapping: START select, UP/DOWN previous/next page,
// hold UP menu, BACK exit. Two-button and touch watches map these automatically.
class StarterDelegate extends WatchUi.BehaviorDelegate {
    private var _view as StarterView;

    function initialize(view as StarterView) {
        BehaviorDelegate.initialize();
        _view = view;
    }

    function onSelect() as Lang.Boolean {
        _view.onTap();
        return true;
    }

    function onNextPage() as Lang.Boolean {
        _view.nextAccent();
        return true;
    }

    function onPreviousPage() as Lang.Boolean {
        _view.previousAccent();
        return true;
    }

    function onMenu() as Lang.Boolean {
        var menu = new WatchUi.Menu2({:title => "Starter"});
        menu.addItem(new WatchUi.MenuItem("Reset taps", _view.getTapsText(), "reset", null));
        WatchUi.pushView(menu, new StarterMenuDelegate(_view), WatchUi.SLIDE_UP);
        return true;
    }
}

class StarterMenuDelegate extends WatchUi.Menu2InputDelegate {
    private var _view as StarterView;

    function initialize(view as StarterView) {
        Menu2InputDelegate.initialize();
        _view = view;
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        _view.reset();
        WatchUi.popView(WatchUi.SLIDE_RIGHT);
    }
}
