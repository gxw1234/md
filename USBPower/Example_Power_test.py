#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
I2S音频传输测试程序
读取WAV音频文件，实现音频数据的队列传输和I2S播放
"""
import platform
from usb_device import *
from usb_Power import *
import os
import ctypes
import time
import struct
from ctypes import c_int, c_char, c_char_p, c_ubyte, c_ushort, c_uint, byref, Structure, POINTER, create_string_buffer

def main():


    print("成功加载DLL")
    max_devices = 10
    devices = (DeviceInfo * max_devices)()
    print("调用 USB_ScanDevice 函数...")
    result = USB_ScanDevices(ctypes.byref(devices), max_devices)
    print(f"扫描结果: {result}")
    if result <= 0:
        print("未扫描到设备")
        return




    print(f"找到 {result} 个USB设备:")
    for i in range(result):
        serial = devices[i].serial.decode('utf-8', errors='ignore').strip('\x00')
        desc = devices[i].description.decode('utf-8', errors='ignore').strip('\x00')
        manufacturer = devices[i].manufacturer.decode('utf-8', errors='ignore').strip('\x00')
        print(f"设备 {i + 1}: {serial} - {desc} ({manufacturer})")
    # 打开第一个设备
    print(f"打开设备: {devices[0].serial.decode('utf-8', errors='ignore').strip('\x00')}")
    serial_param = devices[0].serial
    handle = USB_OpenDevice(serial_param)
    time.sleep(1)
    if handle < 0:
        print(f"设备打开失败，错误代码: {handle}")
        return
    POWER_CHANNEL_1 = 0x01
    POWER_PowerOn(serial_param, POWER_CHANNEL_1)
    time.sleep(1)
    POWER_SUCCESS = 0
    voltage_mv = 5000
    print(f"设备打开成功，句柄: {handle}")
    print(f"设置电压: 通道={POWER_CHANNEL_1}, 电压={voltage_mv}mV")
    power_result = POWER_SetVoltage(serial_param, POWER_CHANNEL_1, voltage_mv)
    if power_result == POWER_SUCCESS:
        print(f"成功发送设置电压命令，")
    else:
        print(f"设置电压失败，错误代码: {power_result}")



    # 测试获取设备详细信息
    dev_info = DEVICE_INFO()
    func_str = ctypes.create_string_buffer(256)
    info_result = USB_GetDeviceInfo(serial_param, ctypes.byref(dev_info), func_str)
    if info_result == 0:
        print(f"设备详细信息获取成功:")
        print(f"  接口层DLL名称: {dev_info.DllName.decode('utf-8', errors='ignore')}")
        dll_major = (dev_info.DllVersion >> 8) & 0xFF
        dll_minor = dev_info.DllVersion & 0xFF
        print(f"  接口层DLL版本: {dll_major}.{dll_minor}")
        print(f"  接口层DLL编译时间: {dev_info.DllBuildDate.decode('utf-8', errors='ignore')}")
        print(f"  固件名称: {dev_info.FirmwareName.decode('utf-8', errors='ignore')}")
        hw_major = (dev_info.HardwareVersion >> 8) & 0xFF
        hw_minor = dev_info.HardwareVersion & 0xFF
        print(f"  硬件版本: {hw_major}.{hw_minor}")

        fw_major = (dev_info.FirmwareVersion >> 8) & 0xFF
        fw_minor = dev_info.FirmwareVersion & 0xFF
        print(f"  固件版本: {fw_major}.{fw_minor}")
        print(f"  固件编译时间: {dev_info.FirmwareBuildDate.decode('utf-8', errors='ignore')}")
        print(f"  序列号: {[hex(sn) for sn in dev_info.SerialNumber]}")
        print(f"  功能标志: 0x{dev_info.Functions:04X}")
        print(f"  支持功能: {func_str.value.decode('utf-8', errors='ignore')}")
    else:
        print(f"获取设备信息失败: {info_result}")
    time.sleep(1)
    POWER_StartCurrentReading(serial_param, POWER_CHANNEL_1)
    for i in range(1):  # 增加循环次数
        time.sleep(2)  # 减少等待时间到0.5秒
        buffer_size = 102400
        buffer = (c_ubyte * buffer_size)()
        read_result = POWER_ReadCurrentData(serial_param, POWER_CHANNEL_1, buffer, buffer_size)
        print(f'read_result:{read_result}')

        # 显示所有电流采样点
        if read_result > 0:
            sample_count = read_result // 4  # 每个float占4字节
            if sample_count > 0:
                print(f"采样点数量: {sample_count}")

                # 初始化最大值和最小值
                max_value = float('-inf')
                min_value = float('inf')

                for i in range(sample_count):
                    float_bytes = bytes(buffer[i * 4:(i + 1) * 4])
                    current_value = struct.unpack('<f', float_bytes)[0]  # 小端序float
                    print(f"采样点 {i + 1}: {current_value:.6f} mA")

                    # 更新最大值和最小值
                    if current_value > max_value:
                        max_value = current_value
                    if current_value < min_value:
                        min_value = current_value

                print(f"最大值: {max_value:.6f} mA")
                print(f"最小值: {min_value:.6f} mA")


    POWER_StopCurrentReading(serial_param, POWER_CHANNEL_1)
    POWER_PowerOff(serial_param, POWER_CHANNEL_1)



    close_result = USB_CloseDevice(serial_param)
    if close_result == 0:
        print("设备关闭成功")

if __name__ == "__main__":
    main()
