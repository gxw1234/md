"""
I2S层：封装 I2S 相关接口，分层方式参考 USB2SPI_Test。
"""

from ctypes import *
from usb_device import USB_Lib

# 添加缺失的常量
POWER_CHANNEL_1 = 1




def POWER_SetVoltage(serial_param, CHANNE, value):
    return USB_Lib.POWER_SetVoltage(serial_param, CHANNE, value)

def POWER_StartCurrentReading(serial_param, CHANNE):
    return USB_Lib.POWER_StartCurrentReading(serial_param, CHANNE)

def POWER_StopCurrentReading(serial_param, CHANNE):
    return USB_Lib.POWER_StopCurrentReading(serial_param, CHANNE)


def POWER_ReadCurrentData(serial_param, CHANNE,buffer, buffer_size):
    return USB_Lib.POWER_ReadCurrentData(serial_param,CHANNE, buffer, buffer_size)
    
def POWER_PowerOn(serial_param, CHANNE):
    return USB_Lib.POWER_PowerOn(serial_param, CHANNE)

def POWER_PowerOff(serial_param, CHANNE):
    return USB_Lib.POWER_PowerOff(serial_param, CHANNE)

def POWER_StartTestMode(serial_param, CHANNE):
    return USB_Lib.POWER_StartTestMode(serial_param, CHANNE)

def POWER_StopTestMode(serial_param, CHANNE):
    return USB_Lib.POWER_StopTestMode(serial_param, CHANNE)