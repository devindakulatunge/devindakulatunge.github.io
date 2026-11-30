# Building a Bluetooth Tone Controller on the Raspberry Pi Pico 2 W

Control a piezo's pitch from a phone over Bluetooth Low Energy. A Raspberry Pi Pico 2 W receives a single character and generates the sound locally with hardware PWM. The firmware is written in C with the Raspberry Pi Pico SDK and BTstack.

<img src="docs/images/assembly.webp" width="420" alt="The assembled Bluetooth tone controller breadboard with a Pico 2 W, resistor and wired piezo disc" />

| Command | Hex byte | Output |
| --- | --- | --- |
| `l` | `6C` | 1000 Hz tone |
| `h` | `68` | 2000 Hz tone |
| `s` | `73` | Silence |

The supplied firmware and recorded LightBlue walkthrough use the Bluetooth device name **Pico Tone**.

The same commands work over USB serial. USB also accepts `r` to reset the printed counter. On startup, the tone is 1000 Hz and the onboard LED is on.

**[Read the illustrated tutorial](docs/tutorial.md)** · **[View the portfolio page](https://devinda.io/work/pip/)**

## Watch and listen

- [Hardware demonstration with sound](https://devinda.io/videos/pico-tone/pico-tone-demo.mp4): low, high and muted states, assembled from three separately recorded clips. All three use the same playback gain increase.
- [LightBlue screen walkthrough](https://devinda.io/videos/pico-tone/lightblue-walkthrough.mp4): finding Pico Tone, opening its characteristic and writing the command bytes. This screen recording is silent.

The clips show the working breadboard and phone interface. The hardware demonstration uses the original recorded sound.

## What you need

| Part | Quantity | Detail |
| --- | --- | --- |
| Raspberry Pi Pico 2 W with headers | 1 | Board target `pico2_w`; RP2350 Arm configuration |
| Breadboard | 1 | The photographed build uses an 830 point board |
| Passive piezo disc | 1 | 20 mm disc with two attached wires |
| 470 Ω resistor | 1 | Yellow, violet, brown, gold |
| USB data cable | 1 | Powers the Pico and provides USB serial |
| Phone with LightBlue | 1 | Sends BLE characteristic writes |

The resistor's own leads and the piezo's attached wires make the connections. The side power rails are unused.

## Wire the circuit

Disconnect USB while placing components. With USB at the top, GP15 is **physical pin 20**, at the bottom of the left header. GND is **physical pin 18**, two pins above it.

| Connection | Position in the photographed build |
| --- | --- |
| First resistor lead, connected to GP15 | `b20` |
| Second resistor lead | `b37` |
| Red piezo wire, sharing the second resistor lead's row | `a37` |
| Black piezo wire, connected to GND | `a18` |

These row numbers assume physical pin 1 starts in breadboard row 1 and the headers occupy columns `c` and `h`. Holes `a` through `e` on each numbered row are connected internally. Shift the rows together if you place the Pico elsewhere.

![Breadboard illustration showing the resistor between b20 and b37, red piezo wire at a37 and black wire at a18](docs/images/breadboard-wiring.png)

[Open the original wiring closeup](docs/images/wiring-closeup.webp).

## Build and load

The supplied project was developed on Linux using the Raspberry Pi Pico VS Code extension, Pico SDK **2.3.1**, the Arm toolchain **15_2_Rel1**, and the **Pico 2 W** board setting. USB console output is enabled.

1. Clone this repository:

   ```sh
   git clone https://github.com/devindakulatunge/devindakulatunge.github.io.git
   cd devindakulatunge.github.io/projects/pip
   ```

2. Open it in VS Code and use the Raspberry Pi Pico extension's project import workflow. Select **Pico 2 W**, the **Arm** architecture and your installed SDK. Build the `ble_tone` target.

   For an existing command line Pico toolchain, point `PICO_SDK_PATH` to an SDK checkout with its submodules initialised, and make the Arm compiler available on `PATH`:

   ```sh
   cmake -S . -B build -G Ninja -DPICO_BOARD=pico2_w
   cmake --build build
   ```

   See the [official SDK setup instructions](https://github.com/raspberrypi/pico-sdk#quick-start-your-own-project) for toolchain installation. `pico_sdk_import.cmake` reads `PICO_SDK_PATH` from the environment or CMake cache.

3. Unplug the Pico. Hold **BOOTSEL**, connect USB, and release the button once the boot drive appears.
4. Copy `build/ble_tone.uf2` to that drive. The drive disappears and the firmware starts.

An ordinary USB reconnection starts the installed firmware. BOOTSEL is for loading a UF2. A flash erase is unnecessary between normal firmware updates.

## Send a phone command

1. Enable Bluetooth and open [LightBlue](https://punchthrough.com/lightblue/).
2. Scan for **Pico Tone** and connect from the app.
3. Open service `c0d0a001-8f72-4f4d-8a6c-17c8f4e3b901`.
4. Open its writable characteristic, `c0d0a002-8f72-4f4d-8a6c-17c8f4e3b901`.
5. Write one character in text mode, or its single byte equivalent in hex mode, using the command table above. Use a normal write with response.

For example, text `h` and hex `68` both send one byte. Text `68` sends two characters, so it is a different message. Send a command without a newline. This characteristic accepts direct writes without requiring pairing.

## USB console

On the original Linux setup the device appeared as `/dev/ttyACM0`; the number can vary. In one terminal:

```sh
stty -F /dev/ttyACM0 raw -echo
cat /dev/ttyACM0
```

In another terminal, send individual commands:

```sh
printf 'h' > /dev/ttyACM0
printf 'l' > /dev/ttyACM0
printf 's' > /dev/ttyACM0
printf 'r' > /dev/ttyACM0
```

The counter prints approximately once per second. Ctrl+C stops the terminal reader; the Pico continues running.

## Find your way through the source

| File | Purpose |
| --- | --- |
| [`ble_tone.c`](ble_tone.c) | PWM setup, Bluetooth advertising, write callback and main loop |
| [`tone_control.gatt`](tone_control.gatt) | Device name, custom service and writable characteristic |
| [`btstack_config.h`](btstack_config.h) | BTstack feature and buffer configuration |
| [`CMakeLists.txt`](CMakeLists.txt) | Board selection, SDK libraries, USB console and GATT header generation |
| [`pico_sdk_import.cmake`](pico_sdk_import.cmake) | Locates the Pico SDK |
| [`docs/tutorial.md`](docs/tutorial.md) | Explanation from breadboard connections to Bluetooth and PWM |

`tone_control.h` is generated during the build. Keep the `.gatt` source under version control and let CMake regenerate its header. Build directories and machine specific editor settings are excluded.

## References

- [Raspberry Pi Pico SDK](https://github.com/raspberrypi/pico-sdk)
- [Official Pico BLE temperature server](https://github.com/raspberrypi/pico-examples/tree/master/bluetooth/ble_temp_sensor), used as a reference for BTstack integration
- [Official shared BTstack configuration](https://github.com/raspberrypi/pico-examples/blob/master/bluetooth/config/btstack_config_common.h), used for this project's configuration
- [BTstack GATT database format](https://bluekitchen-gmbh.com/btstack/profiles/#gatt-database)
- [Pico 2 W pinout](https://datasheets.raspberrypi.com/picow/pico-2-w-pinout.pdf)

The SDK import helper retains its original Raspberry Pi copyright and redistribution notice. Raspberry Pi Pico SDK and BTstack are third party dependencies with their own licence terms.
