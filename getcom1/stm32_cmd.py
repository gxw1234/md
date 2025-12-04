
import serial
import time
#上电
Power_on ="58 46 0E 00 00 54 F0 00 02 00 01 00 00 0D"
#断电
Power_off ="58 46 0E 00 00 54 F0 00 02 00 00 00 00 0E"
from getcom.Generation_protocol import *
FRAME_TAG_LOW = 0x58
FRAME_TAG_HIGH = 0x46



class Mystm32:
    def __init__(self, port):
        self.stm32_serial_port = serial.Serial(port, 1000000, timeout=0.4)
    def stm32_ower_on(self,info: str = ""):
        self.write_hex(Power_on)
        if info !="":
            print(info)
    def stm32_power_off(self,info: str = ""):
        self.write_hex(Power_off)
        if info !="":
            print(info)

    def stm32_voltage(self,number):
        cmd = stm32_get_read_voltage_cmd(number)



        self.write_hex(cmd)

    def write_hex(self, hex_string):
        try:
            byte_data = bytes.fromhex(hex_string)
            self.stm32_serial_port.write(byte_data)
            return True
        except ValueError:
            return False
    def stm32_close(self):
        self.stm32_serial_port.close()

    def read_v(self):
        cmd = self.stm32_serial_port.read_all()

        voltage = self.data_analysis(cmd)
        return voltage

    def data_analysis(self, data_bytes):

        voltage = 0

        while True:

            if b'\x58\x46' in data_bytes:
                try:
                    if data_bytes[0] == FRAME_TAG_LOW and data_bytes[1] == FRAME_TAG_HIGH:
                        line_len = int.from_bytes(data_bytes[2:4], 'little')

                        if line_len <= len(data_bytes):
                            data_type = data_bytes[8]

                            if 169 == data_type:
                                ...
                            elif 0x05 == data_type:
                                target_bytes = data_bytes[10:14]
                                result = int.from_bytes(target_bytes, byteorder='little')
                                voltage = int(result / 10000)

                            data_bytes = data_bytes[line_len:]


                        else:
                            # print(f'当前数据不全，继续接收数据并追加到待解析数据中')
                            line_len = 0
                            break
                    else:
                        print("串口数据异常")
                        # 当前数据开头未检测到58 46，继续检测后面的数据
                        data_bytes = data_bytes[1:]
                except:
                    break
            else:
                # print(f'当前数据中未检测到58 46')
                break
        return voltage
if __name__ == '__main__':
    my_stm32 = Mystm32("COM12")

    my_stm32.stm32_power_off()  # 断电
    time.sleep(2)
    my_stm32.stm32_ower_on()  # 上电
