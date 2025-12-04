


"""

低功耗测试


"""

import datetime
from PyQt5.QtWidgets import QApplication, QPushButton, QMessageBox

from common.read_case_yaml import read_yaml,M_CASE_DIR,read_all_case
TEST_FILE_NAME ='version_data.yaml'
from getcom.Generation_protocol import *
from run_thread.Audioplaqyer import AudioPlayer
from getcom.stm32_cmd import Mystm32

import time
RUN__ = "run"
STATIC__ = "static"
STM32_COM ="COM12"

NUMBER_TEST  = 1000

def case_decorator(key):
    def decorator(func):
        def wrapper(self, *args, **kwargs):
            value = self.Test_case.get(key)
            if value is not None:
                return func(self, value, *args, **kwargs)
            else:
                self.print_result(f"Key '{key}' not found in Test_case.")
                return None
        return wrapper
    return decorator
def run_if_tagged(tag):
    def decorator(func):
        func._tag = tag
        return func
    return decorator
#正向用例
class MyFunctions_dormancy:
    def __init__(self, serialReceiver,print_log,print_result):
        self.my_serialReceiver = serialReceiver
        self.Test_case  = (read_all_case(TEST_FILE_NAME))
        self.print_log= print_log   #日志
        self.print_result = print_result

        self.audio =  r'D:\py\md\dox\hello.wav'
        # 获取版本

    @run_if_tagged(STATIC__)
    @case_decorator('Get_version_02_0')
    def MD_Get_version_01(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()

        self.print_log(f'结果：{reuls}')
        if reuls == value[0]['assert']:
            self.print_log("结果正常")
            reuls = True
        else:
            self.print_log("结果异常")
            reuls = False
        return reuls

    # 获取版本
    @run_if_tagged(RUN__)
    @case_decorator('Get_version_02_1')
    def MD_Get_version_01_1(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        v_cmd = get_version()
        print(v_cmd)
        self.my_serialReceiver.write_hex(value[0]['cmd_type'])
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        if reuls == value[0]['assert']:
            self.print_log("结果正常")
            reuls = True
        else:
            self.print_log("结果异常")
            reuls = False
        return reuls

    # 获取版本
    @run_if_tagged(RUN__)
    @case_decorator('Get_version_02_2')
    def MD_Get_version_01_2(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        v_cmd = get_version()
        self.my_serialReceiver.write_hex(v_cmd)
        self.my_serialReceiver.write_hex(v_cmd)
        self.my_serialReceiver.write_hex(v_cmd)
        time.sleep(2)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        if reuls == value[0]['assert']:
            self.print_log("结果正常")
            reuls = True
        else:
            self.print_log("结果异常")
            reuls = False
        return reuls

    #日志等级设置 0x03
    @run_if_tagged(STATIC__)
    @case_decorator('Log_level_setting_03')
    def MD_Get_log_03(self, value):
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")
            get_version_cmd = i['cmd_type']
            self.my_serialReceiver.write_hex(set_log_level(get_version_cmd))
            time.sleep(4)
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls ==(i['assert']):
                self.print_log("结果正常")
            else:
                self.print_log("结果异常")

    #心跳0xFF
    @run_if_tagged(STATIC__)
    @case_decorator('Set_esr_ff')
    def MD_Setheartbeat_ff(self, value):
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")
            self.my_serialReceiver.write_hex(set_heart_beat())
            time.sleep(1)
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls ==(i['assert']):
                self.print_log("结果正常")
            else:
                self.print_log("结果异常")



    #算法参数设置 0x04  0x02 设置ESR超时
    @run_if_tagged(STATIC__)
    @case_decorator('Set_esr_04_02')
    def MD_Set_esr_04_02(self, value):

        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()
        self.my_serialReceiver.write_hex(set_Power_state(1))
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")
            self.my_serialReceiver.write_hex(set_esr(i['time_out']))
            time.sleep(1)

            self.player_thread = AudioPlayer(self.audio)
            self.player_thread.start()
            time.sleep(2)

            my_stm32.stm32_close()
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls ==(i['assert']):
                self.print_log("结果正常")
            else:
                self.print_log("结果异常")



    #算法参数设置 0x04  0x02 设置ESR超时
    @run_if_tagged(STATIC__)
    @case_decorator('Set_esr_04_02')
    def MD_Set_esr_04_02_1(self, value):

        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()


        self.my_serialReceiver.write_hex(set_Power_state(1))
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")

            time.sleep(1)

            self.player_thread = AudioPlayer(self.audio)
            self.player_thread.start()
            time.sleep(2)
            self.my_serialReceiver.write_hex(set_esr(i['time_out']))

            time.sleep(20)

            self.player_thread = AudioPlayer(self.audio)
            self.player_thread.start()




            my_stm32.stm32_close()
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls ==(i['assert']):
                self.print_log("结果正常")
            else:
                self.print_log("结果异常")








    #算法参数设置 0x04  0x03 算法模式
    @run_if_tagged(STATIC__)
    @case_decorator('Set_esr_04_03')
    def MD_Set_mode_04_03(self, value):
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")
            self.my_serialReceiver.write_hex(set_esr(i['mode']))
            time.sleep(1)
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls ==(i['assert']):
                self.print_log("结果正常")
            else:
                self.print_log("结果异常")

    #算法参数设置 0x04  0x04 唤醒灵敏度
    @run_if_tagged(STATIC__)
    @case_decorator('Set_esr_04_04')
    def MD_Set_mode_04_04(self, value):
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")
            self.my_serialReceiver.write_hex(set_rouse(i['sensitivity']))
            time.sleep(0.1)
            self.my_serialReceiver.write_hex(get_rouse(4))
            time.sleep(1)
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls ==(i['assert']):
                self.print_log("结果正常")
            else:
                self.print_log("结果异常")

    @run_if_tagged(RUN__)
    @case_decorator('Get_stability_01')
    def MD_Get_stability_01(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        pass_n = 0
        fail_n =0
        for i in range(NUMBER_TEST):
            my_stm32.stm32_power_off("断电")  # 断电
            time.sleep(2)
            my_stm32.stm32_ower_on("上电")  # 上电
            time.sleep(5)
            reuls = self.my_serialReceiver.get_cmd_assemble()
            self.print_log(f'结果：{reuls}')
            if reuls == value[0]['assert']:
                self.print_log("结果正常")
                reuls = True
                pass_n+=1
            else:
                self.print_log("结果异常")
                reuls = False
                fail_n +=1

            current_time = datetime.datetime.now()

            time_str = current_time.strftime("%H:%M:%S.%f")[:-3]

            print(f' ---时间：{time_str}   正常次数：{pass_n}   异常次数：{fail_n}--- ')
            if (reuls ==False):
                print(f'--------异常---------------')
                break

