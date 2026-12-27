import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

// Minimal portable starter app: responsive view, BehaviorDelegate controls,
// Menu2 demo, and a Garmin App Settings property.
class StarterApp extends Application.AppBase {
    private var _view;

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() as [Views] or [Views, InputDelegates] {
        _view = new StarterView();
        return [_view, new StarterDelegate(_view)];
    }

    function onSettingsChanged() as Void {
        if (_view != null) {
            _view.reloadSettings();
            WatchUi.requestUpdate();
        }
    }
}
