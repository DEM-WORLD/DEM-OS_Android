# DEM//OS for Android

A home screen for phones, tablets and one-screen handhelds like the AYN Odin, laid out like a classic
two-screen handheld menu. The app you picked is shown large, your icons sit beside or below it. All art is original.

It is the one-screen version of [DEM//OS for the AYN Thor](https://github.com/DEM-WORLD/aynthorlauncher_3ds).

## Install

Download the APK from [Releases](../../releases/latest), or add this repo's address to Obtainium for updates.
Open it once and choose **DEM//OS** as the home app. Needs Android 10 or newer.

To go back: Android Settings, Apps, Default apps, Home app.

## It fits the screen

- **Layouts:** Settings, Layout. Preview on top, Preview below, Icons right, Icons left, Showcase, Slim bar and Icons only, or
  Automatic. Tall, square (unfolded) and wide screens each remember their own, with their own number of rows.
- **Optimization** (the bolt on the bar) holds everything still so a game gets the power. It turns on by itself while a game is open.
- **Upright phones:** the preview on top, a tall grid of icons below, room left for the camera hole.
- **Handhelds, tablets and sideways phones:** the preview beside the icons, on the side you like.
- Turning it re-lays everything, and turning it back puts your layout back.

## What it does

- **A clean start:** the white style, and an empty home. After an update it asks once if you want to start empty. **All apps** (the magnifier, or swipe up) has everything. Hold an app there
  to put it on your home, see its info or uninstall it.
- **Settings you can see:** while you change something, a small picture shows your whole screen, just as it will look. Settings
  starts with what most people use. Extended settings, on its first page, shows every small detail.
- **Only the wallpaper up top:** Settings, Show and hide, "The preview shows". The time and battery move to the bottom.
- **Sleek:** Settings, Style, Sleek (or Sleek Light). Only the time, Wi-Fi and battery on top, icons without frames, and the rest
  is your wallpaper. Your own bars come back when you pick another style.
- **Live wallpapers:** Settings, Wallpaper. Eight in your own colors, your own video, GIF or animated WebP (up to 150 MB), and one
  that takes on the colors of the app you are on. They hold still while you play, after two minutes without a touch, and when
  the battery is low.
- **Select several:** hold an app, or Settings, Icons. Pick as many as you like, then take them off home or put them in one folder.
- **Bars your way:** Settings, Show and hide has a switch for the top bar, the bottom bar, the time, date, battery, Wi-Fi, app name and every
  button. With the bars off, the time stays and your icons get the room.
- **18 widgets,** from a record player and weather to a calendar, timer, checklist, world clock and Blot.
- **One tap opens.** Hold an icon for options, hold and move to rearrange or make folders.
- **Swipe down** for notifications, **swipe up** for All apps.
- **Controls:** internet, Bluetooth, volume, flashlight and quick settings in one place.
- **App shortcuts** and **App info** in an app's options.
- **Notification dots,** if you allow it.
- **Sort into folders** groups social apps, games, music and so on in one press.
- **Styles, colors, wallpapers, widgets and folders** from DEM//OS. One wallpaper can cover the whole screen.
- **Your own games:** pick your games folder and get a folder for each console.
- **Everything works with a controller too,** built in or plugged in.

## Privacy

It goes online for two things, and only when you ask: the weather widget after you pick a city, and missing game
covers when you press the button for them. Notification access is optional. It is used to see what is playing and which apps have
something new; what a notification says is never read. Nothing about you leaves the device.

## How it is built

- One window, `TopActivity`, draws the files in `app/src/main/assets/www`. `fitScreen()` in `demos.js` works out the layout.
- Pushing to `main` builds a signed APK and publishes a release. `beta` publishes a test build.
- Pushing to `test` uses the app on an emulator, as a phone and as a handheld (`test/phone_test.py`).

Weather data by [Open-Meteo.com](https://open-meteo.com/), CC BY 4.0. Game covers from the
[libretro thumbnails](https://github.com/libretro-thumbnails/libretro-thumbnails) collection.
Not made by or connected to AYN, Samsung, Nintendo or Spotify.

Made by [DEM](https://dem-world.github.io/DEM/). [Instagram](https://www.instagram.com/dr.dem_/), [Ko-fi](https://ko-fi.com/drdem)
