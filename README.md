# DEM//OS for Android

A home screen for phones, tablets and one-screen handhelds like the AYN Odin, laid out like a classic
two-screen handheld menu. The app you picked is shown large, your icons sit beside or below it. All art is original.

It is the one-screen version of [DEM//OS for the AYN Thor](https://github.com/DEM-WORLD/aynthorlauncher_3ds).

## Install

Download the APK from [Releases](../../releases/latest), or add this repo's address to Obtainium for updates.
Open it once and choose **DEM//OS** as the home app. Needs Android 10 or newer.

To go back: Android Settings, Apps, Default apps, Home app.

## It fits the screen

- **Where things go:** Settings, Layouts, Screen. Preview on top, Preview below, Icons right, Icons left, Showcase, Slim bar and Icons only, or
  Automatic. Tall, square (unfolded) and wide screens each remember their own, with their own number of rows.
- **Optimization** (the bolt on the bar, or Settings, Fix it) has two modes. **Smooth** keeps the movements that matter, **Fastest** lets nothing move at all. In both, nothing is drawn while you rest. It turns on by itself while a game is open, and **Make room for games** then asks Android to close other apps waiting in the background. Games, emulators, your music and what you opened in the last half hour are left alone, and you can switch it off.
- **Upright phones:** the preview on top, a tall grid of icons below, room left for the camera hole.
- **Handhelds, tablets and sideways phones:** the preview beside the icons, on the side you like.
- Turning it re-lays everything, and turning it back puts your layout back.

## What it does

- **Gallery, Records, Cinema and Cases**: four kinds of cover flow. Rounded covers over a dark mirror, a stack of CDs you go through with up and down (press A and the case opens: the disc turns and the inside of the lid says what it is, A again starts it), a shelf of old tape boxes where the one you are on turns around and its tape looks out, and a long row of clear cases. Apps get a poster made from their icon.
- **Only your wallpaper, and what you put on it**: Settings, Layouts, Wallpaper only, for the preview, the icons or both.
  Hold an empty place or press X to add widgets, apps and games. Drag them where you want, or pick Move and use the D-pad; L and R change the size.
- **Seven clocks**: Settings, Layouts, Clock turns the preview into nothing but a clock: Plain, Flip, Dots, Poster, Melted, Paper and Dancing.
- **Spinning CD**: Settings, Layouts, for the preview. A large CD stands in space, and flips over and spins each time you pick something else.
- **Series**: laid out like a modern game console. The preview has your name, shortcuts, a row of tiles and four cards: browse your games, keep playing, music, and one that picks something for you. Your icons become a library with a tab for every folder. L and R change tabs.
- **White and Black**, and Red, Blue, Yellow and Pink in Settings, Colors, follow the real 3DS menu closely: soft top bar with a blue signal and battery, a tray set into the page, thick corner brackets that move a little, and folders that show their first letter.
- **Dock**: up to seven apps at the bottom. Choose them and their order, their size and shape, and one of nine backdrops, in Settings, Layouts, Dock.
- **Flow together**: one background runs behind the preview and the icons, and only whole columns are shown. Settings, Layouts, Screen turns it off.
- **Your wallpaper behind the preview**: for Showcase, Cover, Spinning CD, Shelf and Console home, in Settings, Layouts.
- **40 color sets** in Settings, Colors.
- **Start animation and sound**: signs build a poster of DEM//OS and a voice says the name. Any touch skips it. It stays quiet while music is playing. Settings, Text and sound turns the sound off.
- **Search over every app you have**, on your home or not. It forgives a wrong letter.
- **Showcase, Lineup and Gallery**: three styles built around your games. The title screen or picture of the game you are on fills the preview, with its logo and how long you played. Below are large tiles, one line, or covers standing in a row, and a dock with five apps. Settings, Layouts mixes them any way you like, also with every other style. Settings, Games gets title screens and logos from the free libretro collection and Switch banners from Nintendo's store, only when you ask for them.
- **Your own pictures**: hold an app, game or folder and choose Change picture. Give it another icon, a plain tile in a color, or a picture of its own for the preview.
- **OLED**: Settings, Style, OLED. As much of the screen as possible is pure black, where an OLED screen is switched off. App icons
  lose their background, and widgets, folders and menus turn black too. Icons, Icon colors has it for any style, or in one color.
- **Fonts for every style**: 34 to choose from in Settings, Text and sound, each shown in its own letters. Load up to 12 of your own;
  they stay on your device. White and Black keep the classic handheld letters.
- **Start**: flat signs build a poster of DEM//OS over the whole screen, then it is cut away in squares. Any button or touch skips it. Settings, Motion turns it off.
- **A clean start:** the white style, and an empty home. After an update it asks once if you want to start empty. **All apps** (the magnifier, or swipe up) has everything. Hold an app there
  to put it on your home, see its info or uninstall it.
- **Settings you can see:** while you change something, a small picture shows your whole screen, just as it will look. Styles,
  colors, fonts and wallpapers are only tried on at first: touch one to see it, touch it again to keep it.
- **Only the wallpaper up top:** Settings, Show and hide, "The preview shows". The time and battery move to the bottom.
- **Sleek:** Settings, Style, Sleek (or Sleek Light). Only the time, Wi-Fi and battery on top, icons without frames, and the rest
  is your wallpaper. Your own bars come back when you pick another style.
- **Live wallpapers:** Settings, Wallpaper. Eight in your own colors, your own video, GIF or animated WebP (up to 150 MB), and one
  that takes on the colors of the app you are on. They hold still while you play, after two minutes without a touch, and when
  the battery is low.
- **Select several:** hold an app, or Settings, Icons. Pick as many as you like, then take them off home or put them in one folder.
- **Bars your way:** Settings, Show and hide has a switch for the top bar, the bottom bar, the time, date, battery, Wi-Fi, app name and every
  button. With the bars off, the time stays and your icons get the room.
- **16 widgets,** from a record player and weather to a calendar, timer, checklist and world clock.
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

## Sound

The start sound uses effects from [SFX Kit by Wyzowl](https://github.com/wyzowl/sfx-kit) and instruments from [VCSL](https://github.com/sgossner/VCSL) and [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) by Versilian Studios, all in the public domain (CC0).
