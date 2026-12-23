package com.dem.os;

/** The home app: one window that draws the whole menu. */
public class TopActivity extends ScreenActivity {
    @Override
    String screen() {
        return "one";
    }

    @Override
    protected void onStart() {
        super.onStart();
        Hub.askToBeHome(this);
    }
}
