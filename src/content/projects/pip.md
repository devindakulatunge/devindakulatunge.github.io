---
title: Building a Bluetooth Tone Controller on the Raspberry Pi Pico 2 W
shortTitle: Bluetooth Tone Controller on the Pico 2 W
description: A Bluetooth tone controller that lets a phone control a piezo's pitch. Built in C on a Raspberry Pi Pico 2 W, with an illustrated guide from breadboard wiring to the PWM hardware underneath.
cardDescription: A working Bluetooth tone controller with C source, audible demonstrations, and a guide that follows each command from the phone to the piezo.
category: Embedded systems
status: Working breadboard prototype
year: '2026'
updated: '2026-12-01'
order: 2.5
image: /images/pico-tone/assembly.webp
imageAlt: Original photograph of the Bluetooth tone controller assembly, showing a Pico 2 W, a series resistor and a wired piezo disc on one breadboard.
imageIsSnapshot: true
imageWidth: 1152
imageHeight: 1536
mediaCaption: Original project photograph. The passive piezo connects to GP15 through a 470 ohm resistor, with its other lead connected to ground.
previewLabel: C firmware · Bluetooth · Audible demo
tags: [C, Raspberry Pi Pico 2 W, Bluetooth LE, PWM, BTstack, Pico SDK, CMake]
role: Wired the breadboard circuit and developed the C firmware, USB command interface, custom Bluetooth service, tone control and timer based application loop.
contribution: Connected phone commands to hardware PWM through a custom BLE characteristic and documented the complete build.
progress: Phone and USB commands select 1000 Hz, 2000 Hz or silence. The working assembly, sound recordings, source and build instructions are included below.
context: Personal embedded systems project
repository: https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/pip
---

## A byte on the phone becomes sound on the bench

I built this controller to understand the full path between a command in an app and an electrical signal on a microcontroller pin. A phone writes one character over Bluetooth Low Energy. The Pico records the requested frequency, configures its PWM hardware, and drives a passive piezo disc.

The build started with USB hello world and a printed counter. I then added a fixed tone, USB commands, a reusable tone function, Bluetooth advertising, and a custom writable characteristic. Each step made one more part of the system visible. The supplied firmware advertises as **Pico Tone**, matching the phone recording and connection instructions.

The complete source is public in the [project source](https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/pip). Download the [complete source ZIP](/downloads/pip-source.zip), or read the [illustrated tutorial](https://github.com/devindakulatunge/devindakulatunge.github.io/blob/main/projects/pip/docs/tutorial.md) for a closer look at the C program.

## Hear the three output states

Play the video with sound enabled. The three sections show the low tone, high tone and muted state. These are separately recorded clips of the same assembly, presented with a uniform playback gain increase so the quiet piezo is easier to hear.

<figure class="project-evidence tone-media">
  <video controls playsinline preload="none" width="512" height="910" poster="/images/pico-tone/assembly.webp" aria-label="Bluetooth tone controller low, high and muted output recordings with original sound">
    <source src="/videos/pico-tone/pico-tone-demo.mp4" type="video/mp4" />
    <track kind="captions" src="/videos/pico-tone/pico-tone-demo.vtt" srclang="en" label="Tone state" default />
    <a href="/videos/pico-tone/pico-tone-demo.mp4">Download the demonstration with sound</a>
  </video>
  <figcaption>Original hardware recordings: low, high, then silence. The command labels describe the configured frequency; each state was recorded separately.</figcaption>
</figure>

<div class="project-results">
  <table>
    <caption>The same one byte commands work over Bluetooth and USB.</caption>
    <thead><tr><th>Text command</th><th>Hex byte</th><th>Output</th></tr></thead>
    <tbody>
      <tr><td><code>l</code></td><td><code>6C</code></td><td>1000 Hz tone</td></tr>
      <tr><td><code>h</code></td><td><code>68</code></td><td>2000 Hz tone</td></tr>
      <tr><td><code>s</code></td><td><code>73</code></td><td>Silence</td></tr>
    </tbody>
  </table>
</div>

The Pico starts with the 1000 Hz tone. USB also accepts `r` to reset the counter printed in the terminal.

## Build the circuit on one breadboard

The hardware is a **Pico 2 W with fitted headers**, one breadboard, a **20 mm passive piezo disc**, a **470 Ω resistor**, and a USB data cable. The phone runs LightBlue. The resistor's own leads and the piezo's attached wires make the connections.

A passive piezo needs a changing voltage to vibrate. GP15 supplies that repeating signal through the resistor; the other piezo lead returns to ground. The resistor limits charging and discharging current into the piezo. Its colour bands are yellow, violet, brown and gold.

<figure class="project-evidence">
  <a href="/images/pico-tone/breadboard-wiring.png" aria-label="Open the breadboard wiring illustration at full size">
    <img src="/images/pico-tone/breadboard-wiring.png" alt="Breadboard map with Pico headers in columns c and h, a resistor between b20 and b37, red piezo wire at a37 and black wire at a18." width="3200" height="3120" loading="lazy" />
  </a>
  <figcaption>Wiring illustration matching the final photographed placement. The coloured strips show which holes connect internally. The side power rails are unused.</figcaption>
</figure>

Disconnect USB before placing components. With USB at the top, GP15 is **physical pin 20**, the bottom pin on the left header. GND is **physical pin 18**, two pins above it. GPIO numbers and physical pin numbers describe different things.

<div class="project-results">
  <table>
    <thead><tr><th>Connection</th><th>Hole in this build</th><th>Electrical role</th></tr></thead>
    <tbody>
      <tr><td>First resistor lead</td><td><code>b20</code></td><td>Shares GP15's row</td></tr>
      <tr><td>Second resistor lead</td><td><code>b37</code></td><td>Connects to the piezo's red wire</td></tr>
      <tr><td>Red piezo wire</td><td><code>a37</code></td><td>Shares the second resistor lead's row</td></tr>
      <tr><td>Black piezo wire</td><td><code>a18</code></td><td>Shares GND's row</td></tr>
    </tbody>
  </table>
</div>

These positions assume the Pico's physical pin 1 starts in breadboard row 1 and its headers occupy columns `c` and `h`. Each numbered row connects holes `a` through `e` internally. If you place the board elsewhere, shift the example rows together while keeping the same electrical connections.

<div class="project-visuals tone-photos">
  <figure>
    <a href="/images/pico-tone/wiring-closeup.webp" aria-label="Open the original wiring closeup">
      <img src="/images/pico-tone/wiring-closeup.webp" alt="Original close photograph showing the Pico headers, black ground wire, long resistor leads and red piezo wire." width="1152" height="1536" loading="lazy" />
    </a>
    <figcaption><strong>The actual connections.</strong> The resistor bridges separate numbered rows. The piezo's wires share the resistor output and ground strips.</figcaption>
  </figure>
  <figure>
    <a href="/images/pico-tone/breadboard-overview.webp" aria-label="Open the original overall breadboard photograph">
      <img src="/images/pico-tone/breadboard-overview.webp" alt="Original overhead photograph of the entire single breadboard assembly and piezo disc." width="1152" height="1536" loading="lazy" />
    </a>
    <figcaption><strong>One board, three components.</strong> USB provides power and the serial console. Bluetooth carries the phone commands.</figcaption>
  </figure>
</div>

## What makes the pitch change

PWM repeatedly switches GP15 between low and high. The pin's PWM peripheral contains a counter. The firmware configures its clock to **1 MHz**, giving one counter tick per microsecond:

```c
float divider = clock_get_hz(clk_sys) / 1000000.0f;
pwm_set_clkdiv(pwm_slice, divider);
```

At a configured system clock of 150 MHz, the divider is 150. The program reads the clock setting rather than hardcoding that divider.

For a 1000 Hz tone, one period is 1000 microseconds long. The counter runs from zero through 999, so its wrap value is 999. A compare level of 500 keeps the output high for half the period. For 2000 Hz, the period is 500 microseconds, the wrap value is 499, and the level is 250.

<figure class="project-evidence">
  <a href="/images/pico-tone/pwm-timing.svg" aria-label="Open the calculated PWM timing diagram">
    <img src="/images/pico-tone/pwm-timing.svg" alt="Calculated nominal GPIO waveforms: a 1 millisecond period at 1000 Hz, a half millisecond period at 2000 Hz, and a constant low level when muted." width="1200" height="800" loading="lazy" />
  </a>
  <figcaption>Calculated waveforms at the configured 1 MHz counter clock, with nominal 0 V and 3.3 V levels. The hardware videos record the piezo's sound.</figcaption>
</figure>

The reusable function performs the calculation:

```c
unsigned int ticks = 1000000 / frequency_hz;
pwm_set_wrap(slice, ticks - 1);
pwm_set_gpio_level(pin, ticks / 2);
```

The program treats zero as a request for silence. It handles that case before dividing, sets the output level to zero, and returns. A later tone command restores a nonzero compare level.

The helper is used with 0, 1000 and 2000. Those values fit the counter and give exact integer periods. The pitch changes with frequency; the acoustic loudness also depends on the piezo and how it is mounted.

Once PWM is enabled, the peripheral keeps switching the pin while the C program does other work or sleeps. The application's loop speed is separate from the tone frequency.

## Carry a setting over Bluetooth

Advertising makes **Pico Tone** appear in the phone's scan. Connecting gives LightBlue access to a service containing one writable characteristic. A service groups related values; a characteristic is an individual value with permissions such as read or write.

The service is described in `tone_control.gatt`:

```text
PRIMARY_SERVICE, c0d0a001-8f72-4f4d-8a6c-17c8f4e3b901
CHARACTERISTIC, c0d0a002-8f72-4f4d-8a6c-17c8f4e3b901, WRITE | DYNAMIC,
```

The UUIDs identify the service and characteristic. `WRITE` allows a phone to send a value; `DYNAMIC` passes the write to the application's C handler. CMake converts this file into `tone_control.h`, which contains the service database and names for its entries.

The firmware registers the handler with:

```c
att_server_init(profile_data, NULL, tone_write_callback);
```

The function name is passed without parentheses so BTstack can call it when a write arrives. The callback checks the target characteristic and message form, reads the command byte, and records the requested frequency. The main loop applies that setting to PWM.

<figure class="project-evidence">
  <a href="/images/pico-tone/command-flow.svg" aria-label="Open the command flow diagram">
    <img src="/images/pico-tone/command-flow.svg" alt="Phone writes enter through the wireless driver and BTstack callback, USB enters through the main loop, and the requested setting reaches PWM and the piezo." width="1200" height="1060" loading="lazy" />
  </a>
  <figcaption>Bluetooth carries a one byte command. The Pico generates the sound locally using the same tone function as USB control.</figcaption>
</figure>

The SDK handles Bluetooth in the background. The callback and main loop share one requested frequency value. That separation keeps PWM register updates in the main loop while radio processing records incoming requests.

## Try the phone interface

After loading the firmware, enable Bluetooth and open [LightBlue](https://punchthrough.com/lightblue/). Connect to **Pico Tone**, open the service beginning `c0d0a001`, then its characteristic beginning `c0d0a002`.

Choose a normal write with response. In text mode, send `h`, `l` or `s`. In hex mode, send `68`, `6C` or `73`. Text `h` and hex `68` are the same single byte; text `68` is two characters. Send one command without a newline. This characteristic accepts direct writes without requiring pairing.

<figure class="project-evidence tone-media tone-media--phone">
  <video controls playsinline preload="none" width="512" height="1112" aria-label="Silent LightBlue screen walkthrough showing Pico Tone discovery and characteristic writes">
    <source src="/videos/pico-tone/lightblue-walkthrough.mp4" type="video/mp4" />
    <a href="/videos/pico-tone/lightblue-walkthrough.mp4">Download the LightBlue screen recording</a>
  </video>
  <figcaption>Original phone screen recording. It shows discovery, the custom characteristic and hex writes. This interface walkthrough is silent; the hardware recording above includes sound.</figcaption>
</figure>

## Follow the build

The development setup used Linux, VS Code with the Raspberry Pi Pico extension, **Pico SDK 2.3.1**, and the **Pico 2 W Arm** board configuration. The application is C; the generated build configuration also enables the SDK's C++ and assembly support.

1. Download the source ZIP, or clone the [portfolio repository](https://github.com/devindakulatunge/devindakulatunge.github.io) and open its `projects/pip` folder in VS Code.
2. Import the project with the Pico extension, select Pico 2 W and your installed SDK, and build `ble_tone`.
3. Hold BOOTSEL while connecting USB, then release it once the boot drive appears.
4. Copy `build/ble_tone.uf2` to the drive. The Pico restarts into the application.
5. Connect from LightBlue and send a command from the table above.

The repository includes command line build instructions for an existing Pico SDK toolchain. It also explains USB serial control and the role of each source file.

## Keep the counter responsive

The USB counter prints approximately once per second, but the main loop checks commands more often. A hardware timestamp determines when another second has elapsed, and the loop sleeps for 10 milliseconds between passes.

That allows tone requests to be applied on intervening iterations. The 10 millisecond sleep is the application's polling interval; it is separate from the time taken by the phone, Bluetooth connection and console output.

The [source and tutorial](https://github.com/devindakulatunge/devindakulatunge.github.io/tree/main/projects/pip) cover the PWM calculations, advertising data, generated service table, write callback, shared frequency setting and timer based loop. Everything is small enough to follow through a single C file.
