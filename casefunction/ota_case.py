
"""

OTA


"""

from PyQt5.QtWidgets import QApplication, QPushButton, QMessageBox

from common.read_case_yaml import read_yaml,M_CASE_DIR,read_all_case
TEST_FILE_NAME ='ota_data.yaml'
from getcom.Generation_protocol import *
from run_thread.Audioplaqyer import AudioPlayer
from getcom.stm32_cmd import Mystm32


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

STM32_COM ="COM12"


#正向用例
class MyFunctions:
    def __init__(self, serialReceiver,print_log,print_result):
        self.my_serialReceiver = serialReceiver
        self.Test_case  = (read_all_case(TEST_FILE_NAME))
        self.print_log= print_log   #日志
        self.print_result = print_result

    def ota_bin_reset(self,ota_File_path):
        ...

    #获取版本
    @run_if_tagged(RUN__)
    @case_decorator('Get_version_02_0')
    def MD_Get_version_01(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    #获取版本
    @run_if_tagged(STATIC__)
    @case_decorator('Get_version_02_1')
    def MD_Get_version_01_1(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        v_cmd = get_version()
        print(v_cmd)
        self.my_serialReceiver.write_hex(value[0]['cmd_type'])
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        self.print_log(f'结果：{reuls}')
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    #获取版本
    @run_if_tagged(STATIC__)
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
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls
    #日志等级设置 0x03
    @run_if_tagged(STATIC__)
    @case_decorator('Log_level_setting_03')
    def MD_Get_version_03(self, value):
        for i  in value:
            print("-----")
            self.print_log(f"----------title-------------: {i['title']}")
            get_version_cmd = i['cmd_type']
            self.my_serialReceiver.write_hex(set_log_level(get_version_cmd))
            self.my_serialReceiver.write_hex(set_log_level(get_version_cmd))
            self.my_serialReceiver.write_hex(set_log_level(get_version_cmd))
            time.sleep(4)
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
        for i  in value:
            self.print_log(f"----------title-------------: {i['title']}")
            self.my_serialReceiver.write_hex(set_esr(i['time_out']))
            time.sleep(1)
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
    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota')
    def MD_Set_ota_06_1(self, value):
        ota_file = value[0]["bin_file"]
        self.print_log(f"----------title-------------: {value[0]['title']}")

        get_ota_state_cmd = get_ota_state()
        my_stm32 = Mystm32(STM32_COM)
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(4)
        self.my_serialReceiver.clear_data()

        ota_file_1 = value[0]["bin_file_1"]
        head_cmd_1 =start_ota_head(ota_file_1)
        data_cmd_1 =start_ota_data(ota_file)

        self.my_serialReceiver.write_hex(head_cmd_1)
        for i,k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        print(f'1  ota  end')

        self.my_serialReceiver.write_hex(get_ota_state_cmd)

        self.my_serialReceiver.write_hex(set_Power_state(2))

        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)

        self.my_serialReceiver.write_hex(head_cmd)
        for i,k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        print(f'ota  end')
        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        time.sleep(1)

        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False




        return  reuls


    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_2')
    def MD_Set_ota_06_2(self, value):
        ota_file = value[0]["bin_file"]
        self.print_log(f"----------title-------------: {value[0]['title']}")
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        get_ota_state_cmd = get_ota_state()
        self.my_serialReceiver.write_hex(head_cmd)
        for i,k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            print(f'Data packet:{i}')
            time.sleep(0.05)
        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        time.sleep(1)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)

        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_3')
    def MD_Set_ota_06_3(self, value):
        ota_file = value[0]["bin_file"]
        self.print_log(f"----------title-------------: {value[0]['title']}")

        ota_file_1 = value[0]["bin_file_1"]
        random_head_cmd = start_ota_head(ota_file_1)
        random_data_cmd = start_ota_data_random(ota_file_1)
        self.my_serialReceiver.write_hex(random_head_cmd)
        for i, k in enumerate(random_data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        get_ota_state_cmd = get_ota_state()
        self.my_serialReceiver.write_hex(head_cmd)
        for i,k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)
        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        time.sleep(1)

        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls
    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_5')
    def MD_Set_ota_06_5(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        ota_file_1 = value[0]["bin_file_1"]
        random_head_cmd = start_ota_head(ota_file_1)
        random_data_cmd = start_ota_data_random(ota_file_1)
        self.my_serialReceiver.write_hex(random_head_cmd)
        for i, k in enumerate(random_data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(2)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_6')
    def MD_Set_ota_06_6(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")

        #---OTA----

        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)

        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()

        # ---OTA----
        self.my_serialReceiver.write_hex(head_cmd_1)
        for i, k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)


        # ---OTA----
        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)


        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)


        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_7')
    def MD_Set_ota_06_7(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")

        #---OTA----

        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]

        head_cmd = start_ota_head(ota_file)
        head_cmd_1 = start_ota_head(ota_file_1)

        #OTA头
        self.my_serialReceiver.write_hex(head_cmd)

        # ---OTA----
        self.my_serialReceiver.write_hex(head_cmd_1)

        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(2)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls







    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_8')
    def MD_Set_ota_06_8(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")

        #---OTA----

        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]

        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)

        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()


        #OTA头
        self.my_serialReceiver.write_hex(head_cmd_1)

        # ---OTA----
        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)



        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)


        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_9')
    def MD_Set_ota_06_9(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")

        #---OTA----

        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]

        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)

        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()

        # self.my_serialReceiver.write_hex(head_cmd)
        # for i, k in enumerate(data_cmd):
        #     self.my_serialReceiver.write_hex(k)
        #     time.sleep(0.05)
        #
        # my_stm32 = Mystm32("COM12")
        # my_stm32.stm32_power_off("断电")  # 断电
        # time.sleep(2)
        # my_stm32.stm32_ower_on("上电")  # 上电
        # time.sleep(40)

        # #OTA头
        # self.my_serialReceiver.write_hex(head_cmd_1)
        #
        # # ---OTA----
        # self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)
        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)



        print("end")
        # my_stm32.stm32_power_off("断电") #断电
        # time.sleep(2)
        # my_stm32.stm32_ower_on("上电")  # 上电
        # time.sleep(40)
        # self.my_serialReceiver.write_hex(get_version())
        # time.sleep(1)
        # reuls = self.my_serialReceiver.get_cmd_assemble()
        # print(reuls)
        # del  reuls["01"]
        # print(f'结果：{reuls}')
        # self.print_log(f'结果：{reuls}')
        # my_stm32.stm32_close()
        # if reuls ==value[0]['assert']:
        #     self.print_log("结果正常")
        #     reuls= True
        # else:
        #     self.print_log("结果异常")
        #     reuls = False
        # return  reuls


    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_10')
    def MD_Set_ota_06_10(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")

        #---OTA----

        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]

        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)

        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()



        # #OTA头
        # self.my_serialReceiver.write_hex(head_cmd_1)
        #
        # # ---OTA----
        # self.my_serialReceiver.write_hex(head_cmd_1)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        self.my_serialReceiver.write_hex(head_cmd_1)
        for i, k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)



        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)


        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(reuls)
        del  reuls["01"]
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls


    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_11')
    def MD_Set_ota_06_11(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")


        #---OTA----
        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()



        self.my_serialReceiver.write_hex(head_cmd_1)
        for i, k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)



        # #OTA头
        # self.my_serialReceiver.write_hex(head_cmd_1)
        #
        # # ---OTA----


        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        # self.my_serialReceiver.write_hex(head_cmd_1)
        for i, k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)



        time.sleep(30)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(10)


        # my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(2)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()

        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_12')
    def MD_Set_ota_06_12(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        #---OTA----
        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()



        self.my_serialReceiver.write_hex(head_cmd_1)
        for i, k in enumerate(data_cmd_1):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)


        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)


        self.my_serialReceiver.write_hex(head_cmd)
        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        time.sleep(10)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)


        # my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电") #断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)
        self.my_serialReceiver.write_hex(get_version())
        time.sleep(1)
        reuls = self.my_serialReceiver.get_cmd_assemble()

        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls

    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_13')
    def MD_Set_ota_06_13(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        #---OTA----
        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()

        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(3)

        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)


        time.sleep(2)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        print("end")
        time.sleep(2)
        reuls = self.my_serialReceiver.get_cmd_assemble()

        print(f'结果：{reuls}')


        # my_stm32 = Mystm32("COM12")
        # my_stm32.stm32_power_off("断电")  # 断电
        # time.sleep(2)
        # my_stm32.stm32_ower_on("上电")  # 上电
        # time.sleep(40)
        #
        #
        #
        # self.my_serialReceiver.write_hex(head_cmd)
        # for i, k in enumerate(data_cmd):
        #     self.my_serialReceiver.write_hex(k)
        #     time.sleep(0.05)
        #
        # time.sleep(10)
        # self.my_serialReceiver.write_hex(get_ota_state_cmd)
        # self.my_serialReceiver.write_hex(get_version())
        # time.sleep(1)
        #
        #
        # # my_stm32 = Mystm32("COM12")
        # my_stm32.stm32_power_off("断电") #断电
        # time.sleep(2)
        # my_stm32.stm32_ower_on("上电")  # 上电
        # time.sleep(4)
        # my_stm32.stm32_power_off("断电")  # 断电
        # time.sleep(3)
        # my_stm32.stm32_power_off("上电")  # 断电
        # time.sleep(3)
        # my_stm32.stm32_power_off("断电")  # 断电
        # time.sleep(3)
        # my_stm32.stm32_power_off("上电")  # 断电
        # time.sleep(3)
        # my_stm32.stm32_power_off("断电")  # 断电
        # time.sleep(3)
        # my_stm32.stm32_power_off("上电")  # 断电
        # time.sleep(40)
        # self.my_serialReceiver.write_hex(get_version())
        # time.sleep(1)
        # reuls = self.my_serialReceiver.get_cmd_assemble()
        #
        # print(f'结果：{reuls}')
        # self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()
        # if reuls ==value[0]['assert']:
        #     self.print_log("结果正常")
        #     reuls= True
        # else:
        #     self.print_log("结果异常")
        #     reuls = False
        # return  reuls

    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_14')
    def MD_Set_ota_06_14(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        #---OTA----
        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()



        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)

        self.my_serialReceiver.write_hex(head_cmd)
        time.sleep(2)
        self.my_serialReceiver.write_hex(get_ota_state_cmd)
        self.my_serialReceiver.write_hex(get_version())
        print("end")
        time.sleep(2)


        my_stm32 = Mystm32("COM12")
        my_stm32.stm32_power_off("断电")  # 断电
        time.sleep(2)
        my_stm32.stm32_ower_on("上电")  # 上电
        time.sleep(40)


        reuls = self.my_serialReceiver.get_cmd_assemble()
        print(f'结果：{reuls}')
        self.print_log(f'结果：{reuls}')
        my_stm32.stm32_close()

        if reuls ==value[0]['assert']:
            self.print_log("结果正常")
            reuls= True
        else:
            self.print_log("结果异常")
            reuls = False
        return  reuls
    #OTA
    @run_if_tagged(STATIC__)
    @case_decorator('Bin_ota_15')
    def MD_Set_ota_06_15(self, value):
        self.print_log(f"----------title-------------: {value[0]['title']}")
        #---OTA----
        ota_file = value[0]["bin_file"]
        ota_file_1 = value[0]["bin_file_1"]
        head_cmd = start_ota_head(ota_file)
        data_cmd = start_ota_data(ota_file)
        head_cmd_1 = start_ota_head(ota_file_1)
        data_cmd_1 = start_ota_data(ota_file_1)
        get_ota_state_cmd = get_ota_state()



        self.my_serialReceiver.write_hex(head_cmd)
        for i, k in enumerate(data_cmd):
            self.my_serialReceiver.write_hex(k)
            time.sleep(0.05)



        print(f'--end--')


        # time.sleep(2)
        # self.my_serialReceiver.write_hex(get_ota_state_cmd)
        # self.my_serialReceiver.write_hex(get_version())
        # print("end")
        # time.sleep(2)
        #
        #
        # my_stm32 = Mystm32("COM12")
        # my_stm32.stm32_power_off("断电")  # 断电
        # time.sleep(2)
        # my_stm32.stm32_ower_on("上电")  # 上电
        #
        # time.sleep(3)
        # self.my_serialReceiver.write_hex(get_ota_state_cmd)
        #
        # self.my_serialReceiver.write_hex(set_heart_beat())
        # self.my_serialReceiver.write_hex(get_version())
        #
        # time.sleep(30)
        #
        #
        # reuls = self.my_serialReceiver.get_cmd_assemble()
        # print(f'结果：{reuls}')
        # self.print_log(f'结果：{reuls}')
        # my_stm32.stm32_close()
        #
        # if reuls ==value[0]['assert']:
        #     self.print_log("结果正常")
        #     reuls= True
        # else:
        #     self.print_log("结果异常")
        #     reuls = False
        # return  reuls




    #唤醒
    @run_if_tagged(STATIC__)
    @case_decorator('rouse_case')
    def MD_Set_mode_04_05(self, value):
        for i in range(value[0]['test_bumber']):
            for i  in value:
                self.print_log(f"----------title-------------: {i['title']}")
                self.player_thread = AudioPlayer(i["wav_path"])
                self.player_thread.start()
                time.sleep(10)
                reuls = self.my_serialReceiver.get_cmd_assemble()
                self.print_log(f'结果：{reuls}')
                print(f'结果：{reuls}')
                if reuls == (i['assert']):
                    print("pass")
                else:
                    print("fail")
                    with open('file.txt', 'a') as file:
                        file.write(str(reuls) +"\n")



