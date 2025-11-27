import os
import time
import sys
import pigpio


PIN_DISPLAY = 12
PIN_MAIN_CONTACTOR = 22
PIN_PRECHARGE_CONTACTOR = 26
PIN_VCU_ONLINE_SIGNAL = 5
PIN_AIRCON_RELAY = 6
PIN_AIRCON_ENABLE_SIGNAL = 19
PIN_DEFROST_RELAY = 27
PIN_KEY_ON = 21
PIN_KEY_START = 20
PIN_HANDBRAKE = 25
PIN_COOL_FAN = 17
PIN_COOL_PUMP = 24


def handler(sharedMemory: dict):
    gpio = pigpio.pi()
    if not gpio.connected:
        print("ERROR: GPIO daemon is inaccessible")
        return

    gpio.set_mode(PIN_DISPLAY, pigpio.OUTPUT)
    gpio.set_mode(PIN_MAIN_CONTACTOR, pigpio.OUTPUT)
    gpio.set_mode(PIN_PRECHARGE_CONTACTOR, pigpio.OUTPUT)
    gpio.set_mode(PIN_VCU_ONLINE_SIGNAL, pigpio.OUTPUT)
    gpio.set_mode(PIN_AIRCON_RELAY, pigpio.OUTPUT)
    gpio.set_mode(PIN_AIRCON_ENABLE_SIGNAL, pigpio.OUTPUT)
    gpio.set_mode(PIN_DEFROST_RELAY, pigpio.OUTPUT)
    gpio.set_mode(PIN_KEY_ON, pigpio.INPUT)
    gpio.set_mode(PIN_KEY_START, pigpio.INPUT)
    gpio.set_mode(PIN_HANDBRAKE, pigpio.INPUT)
    gpio.set_mode(PIN_COOL_FAN, pigpio.OUTPUT)
    gpio.set_mode(PIN_COOL_PUMP, pigpio.OUTPUT)

    gpio.write(PIN_DISPLAY, 0)
    gpio.write(PIN_MAIN_CONTACTOR, 0)
    gpio.write(PIN_PRECHARGE_CONTACTOR, 0)
    gpio.write(PIN_VCU_ONLINE_SIGNAL, 0)
    gpio.write(PIN_AIRCON_RELAY, 0)
    gpio.write(PIN_AIRCON_ENABLE_SIGNAL, 0)
    gpio.write(PIN_DEFROST_RELAY, 0)
    gpio.write(PIN_COOL_FAN, 0)
    gpio.write(PIN_COOL_PUMP, 0)

    sharedMemory['gpio_online'] = True

    lastKeyOn = False
    lastDisplay = False
    lastKeyStart = False
    lastHandbrake = False
    while gpio.connected:
        currentKeyOn = bool(gpio.read(PIN_KEY_ON))
        #currentKeyOn = True
        if lastKeyOn != currentKeyOn:
            sharedMemory["key_on"] = currentKeyOn
            sharedMemory["display"] = currentKeyOn
            if currentKeyOn:
                gpio.write(PIN_PRECHARGE_CONTACTOR, 1)
                time.sleep(1)
                gpio.write(PIN_MAIN_CONTACTOR, 1)
                time.sleep(0.1)
                gpio.write(PIN_PRECHARGE_CONTACTOR, 0)
                gpio.write(PIN_DISPLAY, 1)
                gpio.write(PIN_VCU_ONLINE_SIGNAL, 1)
                #gpio.write(PIN_AIRCON_RELAY, 1)
                #gpio.write(PIN_DEFROST_RELAY, 1)
                #gpio.write(PIN_COOL_FAN, 1)
                #gpio.write(PIN_COOL_PUMP, 1)
            else:
                gpio.write(PIN_MAIN_CONTACTOR, 0)
                gpio.write(PIN_DISPLAY, 0)
                gpio.write(PIN_VCU_ONLINE_SIGNAL, 0)
                gpio.write(PIN_AIRCON_RELAY, 0)
                gpio.write(PIN_DEFROST_RELAY, 0)
                gpio.write(PIN_COOL_FAN, 0)
                gpio.write(PIN_COOL_PUMP, 0)
            lastKeyOn = currentKeyOn

        currentDisplay = sharedMemory["display"]
        if lastDisplay != currentDisplay:
            if currentDisplay:
                gpio.write(PIN_DISPLAY, 1)
            else:
                gpio.write(PIN_DISPLAY, 0)
            lastDisplay = currentDisplay

        currentKeyStart = bool(gpio.read(PIN_KEY_START))
        if lastKeyStart != currentKeyStart:
            sharedMemory["key_start"] = currentKeyStart
            lastKeyStart = currentKeyStart

        currentHandbrake = bool(gpio.read(PIN_HANDBRAKE))
        if lastHandbrake != currentHandbrake:
            sharedMemory["handbrake"] = currentHandbrake
            lastHandbrake = currentHandbrake

        time.sleep(0.25)

    sharedMemory['gpio_online'] = False
    print("ERROR: GPIO daemon crashes")
