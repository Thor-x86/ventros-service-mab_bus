import sys
import errno
from multiprocessing import Process, Manager

import gpio
import i2c
import api


def main(port):
    memoryManager = Manager()
    sharedMemory = memoryManager.dict()
    sharedMemory['gpio_online'] = False
    sharedMemory["gear"] = "N"
    sharedMemory["speed"] = 0.0
    sharedMemory["torque"] = 0.0
    sharedMemory["motor_current"] = 0.0
    sharedMemory["motor_temp"] = 0.0
    sharedMemory["mcu_temp"] = 0.0
    sharedMemory["mcu_input_current"] = 0.0
    sharedMemory["mcu_input_voltage"] = 0.0
    sharedMemory["key_on"] = False
    sharedMemory["key_start"] = False
    sharedMemory["display"] = False
    sharedMemory["handbrake"] = False
    sharedMemory["battery_cells"] = memoryManager.dict()
    sharedMemory["battery_soc"] = 0
    sharedMemory["battery_voltage"] = 0
    sharedMemory["battery_current"] = 0
    sharedMemory["battery_temp_high"] = 0
    sharedMemory["battery_temp_low"] = 0
    sharedMemory["battery_dcl"] = 0
    sharedMemory["battery_ccl"] = 0

    gpioThread = Process(target=gpio.handler, args=(sharedMemory,))
    i2cThread = Process(target=i2c.handler, args=(sharedMemory,))
    apiThread = Process(target=api.handler, args=(port, sharedMemory,))

    gpioThread.start()
    i2cThread.start()
    apiThread.start()

    print("Ready! Listening on port", port)

    gpioThread.join()
    i2cThread.join()
    apiThread.join()


if __name__ == "__main__":
    if len(sys.argv) >= 2:
        try:
            port = int(sys.argv[1])
            main(port)
            exit(0)
        except ValueError:
            print("ERROR: Port must be a number!")
            exit(errno.EINVAL)
    else:
        print("USAGE:\n  python main.py <port>")
        exit(1)
