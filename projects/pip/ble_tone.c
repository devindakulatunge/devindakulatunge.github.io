#include <stdio.h>
#include "pico/stdlib.h"
#include "hardware/pwm.h"
#include "hardware/clocks.h"
#include "pico/cyw43_arch.h"
#include "btstack.h"
#include <stdint.h>
#include "pico/async_context.h"
#include "tone_control.h"
#include "hardware/timer.h"

static uint8_t advertising_data[] = {
    0x02, BLUETOOTH_DATA_TYPE_FLAGS, 0x06,
    0x0A, BLUETOOTH_DATA_TYPE_COMPLETE_LOCAL_NAME,
    'P', 'i', 'c', 'o', ' ', 'T', 'o', 'n', 'e'
};

static volatile unsigned int requested_frequency_hz = 1000;

void set_tone(unsigned int pin, unsigned int frequency_hz)
{
    if (frequency_hz == 0) {
        pwm_set_gpio_level(pin, 0);
        return;
    }

    unsigned int ticks = 1000000 / frequency_hz;
    unsigned int slice = pwm_gpio_to_slice_num(pin);

    pwm_set_wrap(slice, ticks - 1);
    pwm_set_gpio_level(pin, ticks / 2);
}

static int tone_write_callback(
    hci_con_handle_t connection_handle,
    uint16_t attribute_handle,
    uint16_t transaction_mode,
    uint16_t offset,
    uint8_t *buffer,
    uint16_t buffer_size)
{
    (void)connection_handle;

    if (attribute_handle !=
        ATT_CHARACTERISTIC_c0d0a002_8f72_4f4d_8a6c_17c8f4e3b901_01_VALUE_HANDLE) {
        return 0;
    }

    if (transaction_mode != ATT_TRANSACTION_MODE_NONE) {
        return ATT_ERROR_REQUEST_NOT_SUPPORTED;
    }

    if (offset != 0) {
        return ATT_ERROR_INVALID_OFFSET;
    }

    if (buffer_size != 1) {
        return ATT_ERROR_INVALID_ATTRIBUTE_VALUE_LENGTH;
    }

    if (buffer[0] == 'h') {
        requested_frequency_hz = 2000;
    } else if (buffer[0] == 'l') {
        requested_frequency_hz = 1000;
    } else if (buffer[0] == 's') {
        requested_frequency_hz = 0;
    } else {
        return ATT_ERROR_VALUE_NOT_ALLOWED;
    }

    return 0;
}

int main(void)
{
    stdio_init_all();

    if (cyw43_arch_init() != 0) {
        printf("Wireless initialisation failed\n");
        return 1;
    }

    cyw43_arch_gpio_put(CYW43_WL_GPIO_LED_PIN, 1);

    unsigned int counter = 0;
    const unsigned int piezo_pin = 15;

    gpio_set_function(piezo_pin, GPIO_FUNC_PWM);
    unsigned int pwm_slice = pwm_gpio_to_slice_num(piezo_pin);
    float divider = clock_get_hz(clk_sys) / 1000000.0f;

    pwm_set_clkdiv(pwm_slice, divider);
    set_tone(piezo_pin, 1000);
    pwm_set_enabled(pwm_slice, true);

    bd_addr_t unused_address = {0};

    async_context_acquire_lock_blocking(cyw43_arch_async_context());

    l2cap_init();
    sm_init();
    att_server_init(profile_data, NULL, tone_write_callback);

    gap_advertisements_set_params(
        160, 160, 0, 0, unused_address, 0x07, 0
    );
    gap_advertisements_set_data(
        sizeof(advertising_data), advertising_data
    );
    gap_advertisements_enable(1);
    hci_power_control(HCI_POWER_ON);

    async_context_release_lock(cyw43_arch_async_context());

    uint64_t last_count_us = time_us_64();

    while (true) {
        int command = stdio_getchar_timeout_us(0);
        if (command == 'r') {
            counter = 0;
        }
        if (command == 'h') {
            requested_frequency_hz = 2000;
        }
        if (command == 'l') {
            requested_frequency_hz = 1000;
        }
        if (command == 's') {
            requested_frequency_hz = 0;
        }

        set_tone(piezo_pin, requested_frequency_hz);

        uint64_t now_us = time_us_64();
        if (now_us - last_count_us >= 1000000) {
            printf("Count: %u\n", counter);
            counter = counter + 1;
            last_count_us = now_us;
        }

        sleep_ms(10);
    }
}
