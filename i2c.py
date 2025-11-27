import smbus2
import time


WHEEL_DIAMETER = 1.8  # in Meters


def handler(sharedMemory: dict):
    lastKeyOn = False
    while True:
        try:
            with smbus2.SMBus(1) as i2cBus:
                while True:
                    rawData = i2cBus.read_i2c_block_data(0x10, 0, 13)

                    if bool(rawData[0] & 0b00001000):
                        sharedMemory['gear'] = 'R'
                    elif bool(rawData[0] & 0b00000100):
                        sharedMemory['gear'] = 'D'
                    else:
                        sharedMemory['gear'] = 'N'

                    rpm = (rawData[1] << 8) | rawData[2]
                    rpm = abs(rpm - 15000)
                    speed = 0.1885 * rpm * WHEEL_DIAMETER
                    sharedMemory['speed'] = speed

                    torque = (rawData[3] << 8) | rawData[4]
                    torque = abs(torque - 5000)
                    sharedMemory['torque'] = torque

                    motorCurrent = (rawData[5] << 8) | rawData[6]
                    motorCurrent = float(motorCurrent) * 0.1
                    sharedMemory['motor_current'] = motorCurrent

                    sharedMemory['motor_temp'] = float(rawData[7]) - 40
                    sharedMemory['mcu_temp'] = float(rawData[8]) - 40

                    mcuInputCurrent = (rawData[9] << 8) | rawData[10]
                    mcuInputCurrent = abs(mcuInputCurrent - 1000)
                    sharedMemory['mcu_input_current'] = mcuInputCurrent

                    mcuInputVoltage = (rawData[11] << 8) | rawData[12]
                    mcuInputVoltage = float(mcuInputVoltage * 0.1)
                    sharedMemory['mcu_input_voltage'] = mcuInputVoltage

                    currentCell = rawData[13]

                    cellVoltage = (rawData[14] << 8) | rawData[15]
                    cellVoltage = float(cellVoltage) * 0.0001

                    cellShunt = (rawData[16] << 8) | rawData[17]
                    if cellShunt & 0b10000000:
                        cellShunt &= 0b01111111
                    else:
                        cellShunt = 0.0
                    cellShunt = float(cellShunt) * 0.00001
                    
                    sharedMemory["battery_cells"][currentCell] = {
                        "voltage": cellVoltage,
                        "shunt": cellShunt,
                    }

                    sharedMemory["battery_soc"] = rawData[18]
                    sharedMemory["battery_voltage"] = (rawData[19] << 8) | rawData[20]
                    sharedMemory["battery_current"] = (rawData[21] << 8) | rawData[22]
                    sharedMemory["battery_temp_high"] = rawData[23]
                    sharedMemory["battery_temp_low"] = rawData[24]
                    sharedMemory["battery_dcl"] = (rawData[25] << 8) | rawData[26]
                    sharedMemory["battery_ccl"] = (rawData[27] << 8) | rawData[28]

                    time.sleep(0.25)

                    currentKeyOn = sharedMemory['key_on']
                    if lastKeyOn != currentKeyOn:
                        if currentKeyOn:
                            i2cBus.write_block_data(0x10, 0, [1])
                        else:
                            i2cBus.write_block_data(0x10, 0, [0])
                        lastKeyOn = currentKeyOn
                        time.sleep(0.25)  # Wait till flushed
        except IOError:
            time.sleep(1)
