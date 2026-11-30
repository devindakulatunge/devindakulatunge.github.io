# From a phone command to a vibrating piezo

The controller grew from a USB hello world program into a small Bluetooth controller. This guide follows the same progression: wire an output, understand its timing, give it commands, and carry those commands over Bluetooth.

The complete C program is in [`ble_tone.c`](../ble_tone.c). The [README](../README.md) contains the parts list, build instructions and phone setup.

## 1. Understand the electrical path

The circuit connects GP15 through a 470 Ω resistor to one piezo lead. The other piezo lead connects to GND. The two attached piezo wires provide the connections to the disc.

![Final wiring illustration](images/breadboard-wiring.png)

A passive piezo changes shape when the voltage across it changes. Repeating those changes makes it vibrate and produce sound. The resistor limits charging and discharging current into this largely capacitive load.

The Pico's USB input supplies its onboard regulator. GP15 drives a nominal 3.3 V logic signal. The breadboard's side power rails have no role in this build.

The photographed resistor spans rows 20 and 37. Its long leads bridge those separate strips. The red wire shares row 37 with the lower resistor lead, and the black wire shares row 18 with the Pico's GND pin.

![Close photograph of the actual Pico headers, resistor and piezo wire connections](images/wiring-closeup.webp)

**GP15 means GPIO number 15. Its physical header pin number is 20.** Keep those two numbering systems separate when reproducing the circuit.

## 2. Let a hardware counter produce the tone

PWM repeatedly switches an output between low and high. Its frequency determines the repetition rate. Its duty cycle describes the fraction of each period spent high.

First, assign the pin to the PWM peripheral:

```c
gpio_set_function(piezo_pin, GPIO_FUNC_PWM);
unsigned int pwm_slice = pwm_gpio_to_slice_num(piezo_pin);
```

A PWM slice contains a counter and compare registers. The pin mapping tells the SDK which slice and channel drive GP15.

The system clock is much faster than the desired tone. This line calculates a divider that gives the PWM counter a 1 MHz clock:

```c
float divider = clock_get_hz(clk_sys) / 1000000.0f;
pwm_set_clkdiv(pwm_slice, divider);
```

At a configured system clock of 150 MHz, the divider is 150. One PWM counter tick then represents one microsecond.

The counter starts at zero and wraps after reaching its configured top value. A top value of 999 therefore gives 1000 ticks per period:

```c
pwm_set_wrap(pwm_slice, 999);
pwm_set_gpio_level(piezo_pin, 500);
```

The output is high while the counter is below 500. That gives 500 microseconds high and 500 microseconds low: a 1 millisecond period, or **1000 Hz**, with a 50% duty cycle.

For 2000 Hz, use a top of 499 and a level of 250. Each period is then 500 microseconds long.

![Calculated GPIO waveforms for 1000 Hz, 2000 Hz and the muted state](images/pwm-timing.svg)

These are calculated waveforms using the configured 1 MHz counter clock and nominal GPIO levels. The microphone recordings capture the piezo's acoustic output.

Once PWM is enabled, this hardware keeps counting and switching the pin. The C program can sleep while the tone continues.

## 3. Turn the calculation into a function

`set_tone()` converts a frequency into the two PWM settings:

```c
unsigned int ticks = 1000000 / frequency_hz;
pwm_set_wrap(slice, ticks - 1);
pwm_set_gpio_level(pin, ticks / 2);
```

The first line calculates the number of microsecond ticks per period. Subtracting one accounts for the counter starting at zero. Half the tick count gives a 50% duty cycle for the two tone frequencies used here.

The program assigns a special meaning to frequency zero: silence. Handle that case before dividing:

```c
if (frequency_hz == 0) {
    pwm_set_gpio_level(pin, 0);
    return;
}
```

A zero compare level keeps the pin low. PWM remains enabled, and a later `h` or `l` command restores a nonzero compare level.

The helper is used with **0, 1000 and 2000**. Its integer calculation is designed around this small command set. Extending it to accept arbitrary frequencies would require a defined range and checks that the calculated period fits the PWM counter.

## 4. Make USB commands work first

USB provides a simple way to exercise the tone code before adding the radio. `stdio_init_all()` initialises the enabled console backends; CMake enables USB and disables UART for this project.

The loop checks for a byte without waiting for one:

```c
int command = stdio_getchar_timeout_us(0);
```

A received `h`, `l` or `s` updates `requested_frequency_hz`. The same loop calls `set_tone()` with that value. A USB `r` resets the software counter.

Character constants such as `'h'` are numeric byte values in C. For this command, the byte is hexadecimal `68`. That is why the phone can send either text `h` or hex `68`.

## 5. Separate finding the device from writing to it

Advertising lets nearby phones find the Pico. The advertising data contains flags and the complete local name, **Pico Tone**.

Each advertising field begins with a length byte. In the name field, `0x0A` means ten following bytes: one byte describing the field type and nine characters in the name, including the space.

The configured advertising intervals are 160 units of 0.625 milliseconds, or a nominal 100 milliseconds. Bluetooth also adds its normal advertising delay. Advertising type zero allows connections, and channel map `0x07` uses all three primary advertising channels.

The advertising buffer lives at file scope because BTstack retains its address. It must remain valid while the radio uses it.

After connecting, the phone discovers services and characteristics. A service groups related values; a characteristic is an individual value with permissions such as read or write.

## 6. Describe one writable tone characteristic

Open [`tone_control.gatt`](../tone_control.gatt). The first two service groups provide standard Bluetooth information. The last group is the project's own tone service:

```text
PRIMARY_SERVICE, c0d0a001-8f72-4f4d-8a6c-17c8f4e3b901
CHARACTERISTIC, c0d0a002-8f72-4f4d-8a6c-17c8f4e3b901, WRITE | DYNAMIC,
```

The UUIDs identify the service and its characteristic. `WRITE` allows the phone to send a value. `DYNAMIC` directs writes to the application's C callback.

CMake runs the GATT compiler:

```cmake
pico_btstack_make_gatt_header(ble_tone PRIVATE
    "${CMAKE_CURRENT_LIST_DIR}/tone_control.gatt"
)
```

This generates `tone_control.h`, containing `profile_data` and names for the characteristic handles. A handle is the database entry number BTstack uses to identify a value inside this device. The long generated name in the C callback identifies the tone characteristic's value handle.

## 7. Let the callback record the request

`att_server_init(profile_data, NULL, tone_write_callback)` installs the database and registers the write handler. The function name is passed without parentheses so BTstack can call it when a write arrives.

BTstack supplies the connection, target handle, write mode, offset, data pointer and data length. The callback accepts a normal write containing one byte at offset zero, then maps that byte to a requested frequency:

| Received byte | Requested frequency |
| --- | --- |
| `'h'` | 2000 |
| `'l'` | 1000 |
| `'s'` | 0 |

It returns zero to accept a supported write, or an ATT error for an unsupported value or message form.

The requested frequency is a file scope variable shared with `main()`. `volatile` tells the compiler that background processing can change this value. This simple program shares one frequency setting; a more complex shared data structure would need explicit synchronisation.

![Command flow from phone and USB through the requested frequency to the PWM peripheral and piezo](images/command-flow.svg)

The callback records the setting, and the main loop performs the PWM register updates. Both Bluetooth and USB therefore feed the same tone function.

## 8. Understand the SDK's background work

`cyw43_arch_init()` initialises the Pico's wireless driver and, with the linked Bluetooth libraries, the SDK's BTstack integration. `l2cap_init()` prepares Bluetooth's logical data channels. `sm_init()` initialises its security manager.

The `pico_cyw43_arch_none` library supplies the driver without a Wi-Fi IP stack. In this configuration, the SDK services Bluetooth through its background asynchronous context. That is why Bluetooth can receive a write while the application loop is sleeping.

The lock around the initial BTstack configuration serialises that setup against background processing. The code releases it after enabling advertising and powering on Bluetooth.

The onboard LED is controlled through `cyw43_arch_gpio_put()` because the wireless Pico's LED is attached to the wireless chip. The piezo uses GP15 on the RP2350.

## 9. Give the counter and commands different schedules

Originally, a one second sleep placed a long gap between command checks. The final loop sleeps for 10 milliseconds and uses the hardware timer to schedule the printed counter:

```c
uint64_t now_us = time_us_64();
if (now_us - last_count_us >= 1000000) {
    printf("Count: %u\n", counter);
    counter = counter + 1;
    last_count_us = now_us;
}
sleep_ms(10);
```

The timer advances independently of the software counter. Subtracting the previous print time gives elapsed microseconds. The print runs approximately once per second, while tone requests can be applied on intervening loop iterations.

The 10 millisecond sleep is a polling interval, rather than a measured guarantee of end to end Bluetooth latency. USB output and other work also take time.

## 10. Follow the demonstration

Connect in LightBlue and open the custom writable characteristic. Choose text mode for `h`, `l` or `s`, or hex mode for `68`, `6C` or `73`. Write one byte at a time.

The [phone walkthrough](https://devinda.io/videos/pico-tone/lightblue-walkthrough.mp4) shows the interface. The [hardware demonstration](https://devinda.io/videos/pico-tone/pico-tone-demo.mp4) presents separately recorded low, high and muted states with their original audio and a uniform playback gain increase.

The sound's loudness depends on the piezo, its mounting and the recording position as well as drive frequency. This project controls the frequency and silence state.

For an unfamiliar SDK function, follow its declaration in the [Pico SDK source](https://github.com/raspberrypi/pico-sdk/tree/master/src/rp2_common) or the [BTstack source](https://github.com/bluekitchen/btstack). The [official Pico BLE server example](https://github.com/raspberrypi/pico-examples/tree/master/bluetooth/ble_temp_sensor) is a useful companion to this smaller command based design.
