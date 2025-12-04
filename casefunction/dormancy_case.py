


"""

低功耗测试


"""

STM32_COM ="COM12"
from PyQt5.QtWidgets import QApplication, QPushButton, QMessageBox

from common.read_case_yaml import read_yaml,M_CASE_DIR,read_all_case
TEST_FILE_NAME ='dormancy_data.yaml'
from getcom.Generation_protocol import *
from run_thread.Audioplaqyer import AudioPlayer
from getcom.stm32_cmd import Mystm32
import random
import time
RUN__ = "run"
STATIC__ = "static"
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
        self.l_voltage =25
        self.h_voltage =50
        self.h_status =1
        self.l_status =0
        self.d_status =2



    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_01')
    def MD_dormancy_08_1(self, value):

        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(2)
        self.my_serialReceiver.clear_data()


        self.print_log(f"----------title-------------: {value[0]['title']}")
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(0.5)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(0.5)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(4)

        my_stm32.stm32_voltage(5)
        time.sleep(10)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls



    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_02')
    def MD_dormancy_08_2(self, value):

        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()
        self.my_serialReceiver.write_hex(set_Power_state(self.h_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())

        self.print_log(f"----------title-------------: {value[0]['title']}")
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(0.5)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(0.5)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(1)
        my_stm32.stm32_voltage(5)
        time.sleep(10)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_03')
    def MD_dormancy_08_3(self, value):
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()
        self.my_serialReceiver.write_hex(set_Power_state(self.d_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())
        self.print_log(f"----------title-------------: {value[0]['title']}")
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(0.5)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(0.5)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(1)
        my_stm32.stm32_voltage(5)
        time.sleep(10)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls



    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_04')
    def MD_dormancy_08_4(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()

        #设置高 获取高
        self.my_serialReceiver.write_hex(set_Power_state(self.h_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())


        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(0.5)

        # 设置低 获取低
        self.my_serialReceiver.write_hex(set_Power_state(self.h_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())



        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(20)
        my_stm32.stm32_voltage(5)

        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage >= self.h_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_05')
    def MD_dormancy_08_5(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()

        #设置高 获取高
        self.my_serialReceiver.write_hex(set_Power_state(self.h_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())

        # 设置低 获取低
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())
        self.my_serialReceiver.write_hex(get_version())
        self.my_serialReceiver.write_hex(set_heart_beat())
        time.sleep(0.5)

        # 设置动态 获取
        self.my_serialReceiver.write_hex(set_Power_state(self.d_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())



        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(20)
        my_stm32.stm32_voltage(5)

        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_07')
    def MD_dormancy_08_7(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()






        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(3)

        # 设置低 获取低
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(2)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')

        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    @run_if_tagged(RUN__)
    @case_decorator('set_dormancy_08')
    def MD_dormancy_08_8(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()


        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        print(f'-----')
        time.sleep(3)

        # 设置低 获取低
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))  #di
        time.sleep(0.1)
        self.my_serialReceiver.write_hex(set_Power_state(self.h_status)) #2y
        time.sleep(0.5)
        self.my_serialReceiver.write_hex(get_Power_state())

        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(10)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')

        if reuls ==value[0]['assert']  and  voltage >= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls
    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_09')
    def MD_dormancy_08_9(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(3)

        # 设置低 获取低
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))  #高
        time.sleep(1)
        self.my_serialReceiver.write_hex(set_Power_state(self.d_status)) #2动态
        time.sleep(2)
        self.my_serialReceiver.write_hex(get_Power_state())
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(20)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')

        if reuls ==value[0]['assert']  and  voltage >= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_09')
    def MD_dormancy_08_10(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()


        # 设置低 获取低
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))  #高
        time.sleep(1)
        self.my_serialReceiver.write_hex(set_Power_state(self.d_status)) #2动态
        time.sleep(2)
        self.my_serialReceiver.write_hex(get_Power_state())
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(20)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage >= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_11')
    def MD_dormancy_08_11(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()


        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(1)
        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))  #
        time.sleep(5)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()
        time.sleep(5)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage >= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_12')
    def MD_dormancy_08_12(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")

        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()



        cmd_h =set_Power_state(self.h_status)
        cmd_d =set_Power_state(self.d_status)
        cmd_l = set_Power_state(self.l_status)
        cmd_list = [cmd_h,cmd_d,cmd_l]

        for i in range(10):
            random.shuffle(cmd_list)
            for i in cmd_list:
                self.my_serialReceiver.write_hex(i)
                # time.sleep(0.5)




        time.sleep(4)
        self.my_serialReceiver.clear_data()
        time.sleep(1)


        self.my_serialReceiver.write_hex(set_Power_state(self.l_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())


        time.sleep(2)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()

        time.sleep(20)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls
    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_13')
    def MD_dormancy_08_13(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()



        cmd_h =set_Power_state(self.h_status)
        cmd_d =set_Power_state(self.d_status)
        cmd_l = set_Power_state(self.l_status)
        cmd_list = [cmd_h,cmd_d,cmd_l]

        for i in range(10):
            random.shuffle(cmd_list)
            for i in cmd_list:
                self.my_serialReceiver.write_hex(i)
                time.sleep(1)



        time.sleep(4)
        self.my_serialReceiver.clear_data()
        time.sleep(1)


        self.my_serialReceiver.write_hex(set_Power_state(self.h_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())

        time.sleep(2)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()

        time.sleep(20)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls ==value[0]['assert']  and  voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_14')
    def MD_dormancy_08_14(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()

        cmd_h = set_Power_state(self.h_status)
        cmd_d = set_Power_state(self.d_status)
        cmd_l = set_Power_state(self.l_status)
        cmd_list = [cmd_h, cmd_d, cmd_l]

        for i in range(10):
            random.shuffle(cmd_list)
            for i in cmd_list:
                self.my_serialReceiver.write_hex(i)
                time.sleep(1)

        time.sleep(4)
        self.my_serialReceiver.clear_data()
        time.sleep(1)

        self.my_serialReceiver.write_hex(set_Power_state(self.d_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())

        time.sleep(2)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()

        time.sleep(20)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls == value[0]['assert'] and voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls = True
        else:
            self.print_log("结果异常")
            reuls = False
        return reuls


    @run_if_tagged(STATIC__)
    @case_decorator('set_dormancy_15')
    def MD_dormancy_08_15(self, value):

        self.print_log(f"----------title-------------: {value[0]['title']}")
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()



        self.my_serialReceiver.write_hex(set_Power_state(self.d_status))
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_Power_state())

        time.sleep(2)
        self.player_thread = AudioPlayer(value[0]["wav_path"])
        self.player_thread.start()

        time.sleep(20)
        my_stm32.stm32_voltage(5)
        time.sleep(6)
        self.my_serialReceiver.write_hex(get_Power_state())
        time.sleep(1)
        voltage = (my_stm32.read_v())
        print(f'电压 毫安：{voltage}')
        my_stm32.stm32_close()
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        print(f'reuls:{reuls}')
        if reuls == value[0]['assert'] and voltage <= self.l_voltage:
            self.print_log("结果正常")
            reuls = True
        else:
            self.print_log("结果异常")
            reuls = False
        return reuls
