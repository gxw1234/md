#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import struct
import time
import numpy as np
import ctypes
from ctypes import c_int, c_char, c_char_p, c_ubyte, c_ushort, c_uint, byref, Structure, POINTER, create_string_buffer
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QMessageBox, 
                             QTextEdit, QSplitter, QGroupBox, QGridLayout, QLineEdit,
                             QSpinBox, QDoubleSpinBox, QCheckBox, QSlider, QFrame,
                             QScrollArea, QSizePolicy)
from PyQt5.QtCore import QTimer, pyqtSignal, QThread, Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush, QPainter, QIcon
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
matplotlib.use("Qt5Agg")

# 设置中文字体支持
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

from usb_Power import *
from usb_device import *

class CurrentDataThread(QThread):
    """电流数据读取线程"""
    data_received = pyqtSignal(int, list)  # 信号：采样点数量, 电流值列表
    
    def __init__(self, serial_param):
        super().__init__()
        self.serial_param = serial_param
        self.running = False
        
    def run(self):
        """线程主循环"""
        while self.running:
            try:
                buffer_size = 1024
                buffer = (c_ubyte * buffer_size)()
                read_result = POWER_ReadCurrentData(self.serial_param, POWER_CHANNEL_1, buffer, buffer_size)
                
                if read_result > 0:
                    sample_count = read_result // 4  # 每个float占4字节
                    if sample_count > 0:
                        current_values = []
                        for i in range(sample_count):
                            float_bytes = bytes(buffer[i*4:(i+1)*4])
                            current_value = struct.unpack('<f', float_bytes)[0]  # 小端序float
                            current_values.append(current_value)
                        # 发送数据信号
                        self.data_received.emit(sample_count, current_values)
                elif read_result == 0:
                    # 没有数据时短暂等待
                    time.sleep(0.01)
                time.sleep(0.001)  # 50ms读取一次
                
            except Exception as e:
                print(f"读取数据错误: {e}")
                time.sleep(1)
    
    def start_reading(self):
        """开始读取"""
        if not self.running:
            self.running = True
            self.start()
    
    def stop_reading(self):
        """停止读取"""
        self.running = False
        if self.isRunning():
            self.wait(1000)  # 等待1秒

class ProfessionalMatplotlibWidget(QWidget):
    """专业matplotlib绘图组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 创建matplotlib图形
        self.figure = Figure(figsize=(12, 8), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        
        # 创建子图
        self.ax = self.figure.add_subplot(111)
        
        # 设置布局
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
        
        # 初始化数据
        self.x_data = []
        self.y_data = []
        self.max_points = 10000
        
        # 设置专业图形样式
        self.setup_professional_plot()
        
    def setup_professional_plot(self):
        """设置专业图形样式"""
        # 设置背景色
        self.figure.patch.set_facecolor('#f8f9fa')
        self.ax.set_facecolor('#ffffff')
        
        # 设置标题和标签
        self.ax.set_title('实时电流测量', fontsize=7, fontweight='bold', color='#2c3e50', pad=20)
        self.ax.set_xlabel('时间 (s)', fontsize=12, color='#34495e')
        self.ax.set_ylabel('电流 (uA)', fontsize=12, color='#34495e')
        
        # 设置网格
        self.ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.3, color='#bdc3c7')
        self.ax.set_axisbelow(True)
        
        # 设置坐标轴（nA单位）
        self.ax.set_ylim(0, 120)  # 0-120 nA范围
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.spines['left'].set_color('#bdc3c7')
        self.ax.spines['bottom'].set_color('#bdc3c7')
        
        # 设置线条样式（连续线条，按时间轴往前推）
        self.line, = self.ax.plot([], [], color='#3498db', linewidth=2, alpha=0.8)
        self.trend_line, = self.ax.plot([], [], color='#87ceeb', linewidth=1, alpha=0.6, linestyle='--')
        
        # 调整布局
        self.figure.tight_layout()
        
    def update_data(self, new_data):
        """更新数据"""
        if not new_data:
            return
        # 添加新数据（转换为nA，X轴为时间）
        self.y_data.extend([val * 1000 for val in new_data])  # mA转nA
        
        # X轴为时间（毫秒），每个采样点间隔50ms
        current_time = len(self.x_data) * 0.05  # 50ms间隔
        new_times = [current_time + i * 0.05 for i in range(len(new_data))]
        self.x_data.extend(new_times)
        
        # 限制数据长度
        if len(self.x_data) > self.max_points:
            self.x_data = self.x_data[-self.max_points:]
            self.y_data = self.y_data[-self.max_points:]
        
        # 更新线条图（按时间轴往前推）
        self.line.set_data(self.x_data, self.y_data)
        
        # 计算趋势线（移动平均）
        if len(self.y_data) > 10:
            window_size = min(50, len(self.y_data) // 10)
            trend_data = []
            for i in range(len(self.y_data)):
                start_idx = max(0, i - window_size // 2)
                end_idx = min(len(self.y_data), i + window_size // 2)
                trend_data.append(sum(self.y_data[start_idx:end_idx]) / (end_idx - start_idx))
            self.trend_line.set_data(self.x_data, trend_data)
        
        # 自动调整坐标轴
        if self.x_data:
            # X轴基于时间范围
            time_window = 10.0  # 显示最近10秒的数据
            self.ax.set_xlim(max(0, self.x_data[-1] - time_window), self.x_data[-1] + 0.5)
            
            # 自动调整Y轴范围
            y_min, y_max = min(self.y_data), max(self.y_data)
            margin = (y_max - y_min) * 0.1
            self.ax.set_ylim(max(0, y_min - margin), y_max + margin)
        # 刷新画布
        self.canvas.draw()
        
    def set_y_range(self, y_min, y_max):
        """设置Y轴范围"""
        self.ax.set_ylim(y_min, y_max)
        self.canvas.draw()
        
    def set_max_points(self, max_points):
        """设置最大显示点数"""
        self.max_points = max_points
        
        # 如果当前数据超过最大点数，截取最新的数据
        if len(self.x_data) > max_points:
            self.x_data = self.x_data[-max_points:]
            self.y_data = self.y_data[-max_points:]
            self.update_data([])  # 触发重绘
        
    def clear_data(self):
        """清空数据"""
        self.x_data.clear()
        self.y_data.clear()
        self.line.set_data([], [])
        self.trend_line.set_data([], [])
        self.ax.set_xlim(0, 10)  # 10秒时间窗口
        self.ax.set_ylim(0, 120)
        self.canvas.draw()

class ProfessionalCurrentMonitor(QMainWindow):
    """专业电流监控界面"""
    
    def __init__(self):
        super().__init__()
        self.serial_param = None
        self.data_thread = None
        self.init_ui()
        
        # 数据存储
        self.all_current_values = []
        self.total_samples = 0
        self.is_monitoring = False
        
        # 初始化统计信息显示
        self.init_statistics()
        
    def init_ui(self):
        """初始化专业UI"""
        self.setWindowTitle('U2X 3.5.4: 电流测量系统')
        self.setGeometry(100, 100, 1400, 900)
        
        # 设置应用样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: #495057;
            }
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
            QSlider::groove:horizontal {
                border: 1px solid #dee2e6;
                height: 8px;
                background: #e9ecef;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #007bff;
                border: 1px solid #007bff;
                width: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }
            QSlider::handle:horizontal:hover {
                background: #0056b3;
            }
        """)
        
        # 主窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 创建分割器
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # 左侧控制面板
        self.setup_left_panel(splitter)
        
        # 右侧数据面板
        self.setup_right_panel(splitter)
        
        # 设置分割器比例
        splitter.setSizes([400, 1000])
        
    def setup_left_panel(self, parent):
        """设置左侧控制面板"""
        left_panel = QWidget()
        left_panel.setMaximumWidth(400)
        left_panel.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-right: 1px solid #dee2e6;
            }
        """)
        
        layout = QVBoxLayout()
        left_panel.setLayout(layout)
        
        # 应用标题
        title_layout = QHBoxLayout()
        title_label = QLabel("⚡ U2X")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #007bff;
                padding: 10px;
            }
        """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        # 设备信息
        device_group = QGroupBox("设备状态")
        device_layout = QVBoxLayout()
        device_group.setLayout(device_layout)
        
        self.device_status_label = QLabel("未连接")
        self.device_status_label.setStyleSheet("color: #dc3545; font-weight: bold;")
        device_layout.addWidget(self.device_status_label)
        
        self.connect_btn = QPushButton("连接设备")
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                min-height: 20px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004085;
            }
        """)
        self.connect_btn.clicked.connect(self.connect_device)
        device_layout.addWidget(self.connect_btn)
        
        layout.addWidget(device_group)
        
        # 测量模式
        mode_group = QGroupBox("测量模式")
        mode_layout = QVBoxLayout()
        mode_group.setLayout(mode_layout)
        
        self.source_mode_btn = QPushButton("源测量模式")
        self.source_mode_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                font-weight: bold;
                padding: 12px;
                border-radius: 6px;
            }
        """)
        self.source_mode_btn.setCheckable(True)
        self.source_mode_btn.setChecked(True)
        mode_layout.addWidget(self.source_mode_btn)
        
        layout.addWidget(mode_group)
        
        # 电源设置
        power_group = QGroupBox("电源设置")
        power_layout = QVBoxLayout()
        power_group.setLayout(power_layout)
        
        # 电压设置
        voltage_layout = QHBoxLayout()
        voltage_layout.addWidget(QLabel("电压:"))
        self.voltage_slider = QSlider(Qt.Horizontal)
        self.voltage_slider.setRange(0, 5000)
        self.voltage_slider.setValue(4000)
        self.voltage_slider.valueChanged.connect(self.update_voltage_display)
        voltage_layout.addWidget(self.voltage_slider)
        
        self.voltage_label = QLabel("4000 mV")
        self.voltage_label.setMinimumWidth(80)
        voltage_layout.addWidget(self.voltage_label)
        power_layout.addLayout(voltage_layout)
        
        # 电源输出开关
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("启用输出:"))
        self.output_toggle = QCheckBox()
        self.output_toggle.setChecked(True)
        self.output_toggle.setStyleSheet("""
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
            }
            QCheckBox::indicator:checked {
                background-color: #007bff;
                border: 2px solid #007bff;
                border-radius: 10px;
            }
        """)
        output_layout.addWidget(self.output_toggle)
        output_layout.addStretch()
        power_layout.addLayout(output_layout)
        
        layout.addWidget(power_group)
        
        # 采样参数
        sample_group = QGroupBox("采样参数")
        sample_layout = QVBoxLayout()
        sample_group.setLayout(sample_layout)
        
        # 采样率
        rate_layout = QHBoxLayout()
        rate_layout.addWidget(QLabel("采样率:"))
        self.rate_slider = QSlider(Qt.Horizontal)
        self.rate_slider.setRange(1000, 10000)
        self.rate_slider.setValue(10000)
        self.rate_slider.valueChanged.connect(self.update_rate_display)
        rate_layout.addWidget(self.rate_slider)
        
        self.rate_label = QLabel("10000 Hz")
        self.rate_label.setMinimumWidth(80)
        rate_layout.addWidget(self.rate_label)
        sample_layout.addLayout(rate_layout)
        
        # 采样时间
        time_layout = QHBoxLayout()
        time_layout.addWidget(QLabel("采样时间:"))
        self.time_slider = QSlider(Qt.Horizontal)
        self.time_slider.setRange(1, 60)
        self.time_slider.setValue(10)
        self.time_slider.valueChanged.connect(self.update_time_display)
        time_layout.addWidget(self.time_slider)
        
        self.time_label = QLabel("10 分钟")
        self.time_label.setMinimumWidth(80)
        time_layout.addWidget(self.time_label)
        sample_layout.addLayout(time_layout)
        
        # 内存估算
        self.memory_label = QLabel("估计需要内存: 24.0 MB")
        self.memory_label.setStyleSheet("color: #6c757d; font-size: 10px;")
        sample_layout.addWidget(self.memory_label)
        
        layout.addWidget(sample_group)
        
        # 控制按钮
        control_group = QGroupBox("控制")
        control_layout = QVBoxLayout()
        control_group.setLayout(control_layout)
        
        self.start_btn = QPushButton("▶ 开始测量")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 12px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.start_btn.clicked.connect(self.start_monitoring)
        self.start_btn.setEnabled(False)
        control_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("■ 停止测量")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                font-size: 14px;
                font-weight: bold;
                padding: 12px;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.stop_btn.clicked.connect(self.stop_monitoring)
        self.stop_btn.setEnabled(False)
        control_layout.addWidget(self.stop_btn)
        
        layout.addWidget(control_group)
        
        # 显示选项
        display_group = QGroupBox("显示选项")
        display_layout = QVBoxLayout()
        display_group.setLayout(display_layout)
        
        # 时间戳
        timestamp_layout = QHBoxLayout()
        timestamp_layout.addWidget(QLabel("时间戳:"))
        self.timestamp_toggle = QCheckBox()
        self.timestamp_toggle.setChecked(True)
        timestamp_layout.addWidget(self.timestamp_toggle)
        timestamp_layout.addStretch()
        display_layout.addLayout(timestamp_layout)
        
        # 导出按钮
        export_layout = QHBoxLayout()
        self.save_btn = QPushButton("保存/导出")
        self.save_btn.clicked.connect(self.save_data)
        export_layout.addWidget(self.save_btn)
        
        self.screenshot_btn = QPushButton("屏幕快照")
        self.screenshot_btn.clicked.connect(self.take_screenshot)
        export_layout.addWidget(self.screenshot_btn)
        display_layout.addLayout(export_layout)
        
        layout.addWidget(display_group)
        
        # 版本信息
        version_group = QGroupBox("版本信息")
        version_layout = QVBoxLayout()
        version_group.setLayout(version_layout)
        
        self.version_label = QLabel("")
        self.version_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 12px;
                font-weight: bold;
                padding: 5px;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
        """)
        version_layout.addWidget(self.version_label)
        
        self.build_label = QLabel("")
        self.build_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 10px;
                padding: 2px;
            }
        """)
        version_layout.addWidget(self.build_label)
        
        self.author_label = QLabel("Author: USB2XXX Team")
        self.author_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 10px;
                padding: 2px;
            }
        """)
        version_layout.addWidget(self.author_label)
        
        self.device_info_label = QLabel("设备: 未连接")
        self.device_info_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 10px;
                padding: 2px;
            }
        """)
        version_layout.addWidget(self.device_info_label)
        
        self.status_info_label = QLabel("状态: 就绪")
        self.status_info_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 10px;
                padding: 2px;
            }
        """)
        version_layout.addWidget(self.status_info_label)
        
        layout.addWidget(version_group)
        
        layout.addStretch()
        parent.addWidget(left_panel)
        
    def setup_right_panel(self, parent):
        """设置右侧数据面板"""
        right_panel = QWidget()
        layout = QVBoxLayout()
        right_panel.setLayout(layout)
        
        # 数据记录标题
        title_layout = QHBoxLayout()
        title_label = QLabel("数据记录")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
            }
        """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # 实时视图开关
        realtime_layout = QHBoxLayout()
        realtime_layout.addWidget(QLabel("实时视图:"))
        self.realtime_toggle = QCheckBox()
        self.realtime_toggle.setChecked(True)
        realtime_layout.addWidget(self.realtime_toggle)
        title_layout.addLayout(realtime_layout)
        
        layout.addLayout(title_layout)
        
        # 图表控件
        chart_group = QGroupBox()
        chart_group.setStyleSheet("QGroupBox { border: none; }")
        chart_layout = QVBoxLayout()
        chart_group.setLayout(chart_layout)
        
        # 时间范围按钮
        time_range_layout = QHBoxLayout()
        time_ranges = ["100ms", "1s", "3s", "10s", "1min", "10min"]
        self.time_range_buttons = []
        for range_text in time_ranges:
            btn = QPushButton(range_text)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, r=range_text: self.set_time_range(r))
            self.time_range_buttons.append(btn)
            time_range_layout.addWidget(btn)
        
        # 默认选择10s
        self.time_range_buttons[3].setChecked(True)
        
        chart_layout.addLayout(time_range_layout)
        
        # matplotlib图表
        self.chart_widget = ProfessionalMatplotlibWidget()
        chart_layout.addWidget(self.chart_widget)
        
        layout.addWidget(chart_group)
        
        # 数据窗口
        data_window = QGroupBox("数据窗口")
        data_layout = QVBoxLayout()
        data_window.setLayout(data_layout)
        
        # 统计数据显示
        stats_layout = QGridLayout()
        
        self.avg_label = QLabel("平均: 0.00 mA")
        self.max_label = QLabel("最大: 0.00 mA")
        self.min_label = QLabel("最小: 0.00 mA")
        self.time_label = QLabel("时间: 0.000s")
        self.power_label = QLabel("功率: 0.00 mW")
        self.energy_label = QLabel("能量: 0.00 mWh")
        
        stats_labels = [self.avg_label, self.max_label, self.min_label, 
                       self.time_label, self.power_label, self.energy_label]
        
        for i, label in enumerate(stats_labels):
            label.setStyleSheet("""
                QLabel {
                    padding: 8px 12px;
                    background-color: #f8f9fa;
                    border: 1px solid #dee2e6;
                    border-radius: 4px;
                    font-family: 'Courier New', monospace;
                    font-size: 11px;
                    margin: 2px;
                }
            """)
            stats_layout.addWidget(label, i // 2, i % 2)
        
        data_layout.addLayout(stats_layout)
        
        # 选择控制
        select_layout = QHBoxLayout()
        select_layout.addWidget(QLabel("选择:"))
        self.select_all_btn = QPushButton("全选")
        self.clear_btn = QPushButton("清除")
        self.clear_btn.clicked.connect(self.clear_data)
        select_layout.addWidget(self.select_all_btn)
        select_layout.addWidget(self.clear_btn)
        select_layout.addStretch()
        data_layout.addLayout(select_layout)
        
        # 操作提示
        hint_label = QLabel("按住SHIFT+鼠标左键单击并拖动以进行选择")
        hint_label.setStyleSheet("color: #6c757d; font-size: 10px;")
        data_layout.addWidget(hint_label)
        
        layout.addWidget(data_window)
        
        parent.addWidget(right_panel)
        
    def update_version_info(self):
        """读取设备与DLL/固件版本信息并更新到UI"""
        try:
            if self.serial_param is None:
                return
            dev_info = DEVICE_INFO()
            func_str = ctypes.create_string_buffer(256)
            info_result = USB_GetDeviceInfo(self.serial_param, ctypes.byref(dev_info), func_str)
            if info_result == 0:
                dll_major = (dev_info.DllVersion >> 8) & 0xFF
                dll_minor = dev_info.DllVersion & 0xFF
                fw_major = (dev_info.FirmwareVersion >> 8) & 0xFF
                fw_minor = dev_info.FirmwareVersion & 0xFF
                hw_major = (dev_info.HardwareVersion >> 8) & 0xFF
                hw_minor = dev_info.HardwareVersion & 0xFF

                dll_build = dev_info.DllBuildDate.decode('utf-8', errors='ignore')
                fw_build = dev_info.FirmwareBuildDate.decode('utf-8', errors='ignore')
                dll_name = dev_info.DllName.decode('utf-8', errors='ignore')
                fw_name = dev_info.FirmwareName.decode('utf-8', errors='ignore')

                self.version_label.setText(
                    f"DLL  v{dll_major}.{dll_minor} | FW {fw_name} v{fw_major}.{fw_minor} | HW {hw_major}.{hw_minor}"
                )
                self.build_label.setText(
                    f"DLL Build: {dll_build} | FW Build: {fw_build}"
                )
                # 设备描述信息
                desc = dev_info.Description.decode('utf-8', errors='ignore') if hasattr(dev_info, 'Description') else ''
                mfr = dev_info.Manufacturer.decode('utf-8', errors='ignore') if hasattr(dev_info, 'Manufacturer') else ''
                serial_text = self.serial_param.decode('utf-8', errors='ignore')
                extra = f" - {desc} ({mfr})" if (desc or mfr) else ""
                self.device_info_label.setText(f"设备: {serial_text}{extra}")
            else:
                self.version_label.setText("读取设备信息失败")
        except Exception as e:
            self.version_label.setText(f"读取设备信息错误: {str(e)}")

    def init_statistics(self):
        """初始化统计信息显示"""
        self.avg_label.setText("平均: 0.00 nA")
        self.max_label.setText("最大: 0.00 nA")
        self.min_label.setText("最小: 0.00 nA")
        self.time_label.setText("时间: 0.000s")
        self.power_label.setText("功率: 0.000 mW")
        self.energy_label.setText("能量: 0.000000 mWh")
        
    def update_voltage_display(self, value):
        """更新电压显示"""
        self.voltage_label.setText(f"{value} mV")
        
    def update_rate_display(self, value):
        """更新采样率显示"""
        self.rate_label.setText(f"{value} Hz")
        self.update_memory_estimate()
        
    def update_time_display(self, value):
        """更新采样时间显示"""
        self.time_label.setText(f"{value} 分钟")
        self.update_memory_estimate()
        
    def update_memory_estimate(self):
        """更新内存估算"""
        rate = self.rate_slider.value()
        time_min = self.time_slider.value()
        memory_mb = (rate * time_min * 60 * 4) / (1024 * 1024)  # 4字节per sample
        self.memory_label.setText(f"估计需要内存: {memory_mb:.1f} MB")
        
    def set_time_range(self, range_text):
        """设置时间范围"""
        for btn in self.time_range_buttons:
            btn.setChecked(btn.text() == range_text)
        
        # 根据时间范围调整显示点数
        range_map = {
            "100ms": 1000,
            "1s": 10000,
            "3s": 30000,
            "10s": 100000,
            "1min": 600000,
            "10min": 6000000
        }
        
        if range_text in range_map:
            self.chart_widget.set_max_points(range_map[range_text])
        
    def connect_device(self):
        """连接设备"""
        try:
            # 扫描设备
            max_devices = 10
            devices = (DeviceInfo * max_devices)()
            device_count = USB_ScanDevices(ctypes.byref(devices), max_devices)
            
            if device_count <= 0:
                QMessageBox.warning(self, '错误', '未找到USB设备')
                return
            
            # 打开第一个设备
            self.serial_param = devices[0].serial
            handle = USB_OpenDevice(self.serial_param)
            
            if handle < 0:
                QMessageBox.warning(self, '错误', f'无法打开设备，错误代码: {handle}')
                return


            self.device_status_label.setText("已连接")
            self.device_status_label.setStyleSheet("color: #28a745; font-weight: bold;")
            self.device_info_label.setText(f"设备: {self.serial_param.decode('utf-8')}")
            self.status_info_label.setText("状态: 已连接")
            self.connect_btn.setText("已连接")
            self.connect_btn.setEnabled(False)
            self.connect_btn.setStyleSheet("""
                QPushButton {
                    background-color: #28a745;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                    min-height: 20px;
                }
            """)
            self.start_btn.setEnabled(True)
            # 连接成功后读取并显示版本信息
            self.update_version_info()
            
        except Exception as e:
            QMessageBox.critical(self, '连接错误', f'连接设备失败: {str(e)}')
    
    def start_monitoring(self):
        """开始监控"""
        if self.serial_param is None:
            QMessageBox.warning(self, '错误', '请先连接设备')
            return
        
        try:
            # 清空之前的数据
            self.all_current_values.clear()
            self.total_samples = 0
            self.update_statistics()
            
            # 重新启动电流读取
            result = POWER_StartCurrentReading(self.serial_param, POWER_CHANNEL_1)
            
            # 创建数据读取线程
            self.data_thread = CurrentDataThread(self.serial_param)
            self.data_thread.data_received.connect(self.on_data_received)
            self.data_thread.start_reading()
            
            self.is_monitoring = True
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.status_info_label.setText("状态: 监控中")
            
        except Exception as e:
            QMessageBox.critical(self, '启动错误', f'启动监控失败: {str(e)}')
    
    def stop_monitoring(self):
        """停止监控"""
        try:
            if self.data_thread:
                self.data_thread.stop_reading()
                self.data_thread = None
            
            if self.serial_param:
                POWER_StopCurrentReading(self.serial_param, POWER_CHANNEL_1)
            
            self.is_monitoring = False
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.status_info_label.setText("状态: 已停止")
            
        except Exception as e:
            QMessageBox.critical(self, '停止错误', f'停止监控失败: {str(e)}')
    
    def on_data_received(self, sample_count, current_values):
        """处理接收到的数据"""
        try:
            # 更新图表
            if self.realtime_toggle.isChecked():
                self.chart_widget.update_data(current_values)

            # 更新统计
            self.total_samples += sample_count
            self.all_current_values.extend(current_values)
            
            # 更新统计信息
            self.update_statistics()



        except Exception as e:
            print(f"处理数据错误: {str(e)}")
    
    def update_statistics(self):
        """更新统计信息"""
        if self.all_current_values:
            avg_current = sum(self.all_current_values) / len(self.all_current_values)
            max_current = max(self.all_current_values)
            min_current = min(self.all_current_values)
            
            # 计算功率和能量（假设电压为4V）
            voltage = self.voltage_slider.value() / 1000.0  # 转换为V
            power = avg_current * voltage  # mW
            energy = power * len(self.all_current_values) * 0.05 / 3600  # mWh (假设50ms采样间隔)
            
            self.avg_label.setText(f"平均: {avg_current:.5f} mA")
            self.max_label.setText(f"最大: {max_current:.5f} nmA")
            self.min_label.setText(f"最小: {min_current:.5f} nmA")


            self.time_label.setText(f"时间: {len(self.all_current_values) * 0.05:.3f}s")
            self.power_label.setText(f"功率: {power:.3f} mW")
            self.energy_label.setText(f"能量: {energy:.6f} mWh")
        else:
            # 没有数据时显示默认值
            self.avg_label.setText("平均: 0.00 nA")
            self.max_label.setText("最大: 0.00 nA")
            self.min_label.setText("最小: 0.00 nA")
            self.time_label.setText("时间: 0.000s")
            self.power_label.setText("功率: 0.000 mW")
            self.energy_label.setText("能量: 0.000000 mWh")
    
    def clear_data(self):
        """清空数据"""
        self.chart_widget.clear_data()
        self.all_current_values.clear()
        self.total_samples = 0
        self.update_statistics()
    
    def save_data(self):
        """保存数据"""
        QMessageBox.information(self, '保存', '数据保存功能待实现')
    
    def take_screenshot(self):
        """截屏"""
        QMessageBox.information(self, '截屏', '截屏功能待实现')
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        try:
            if self.data_thread:
                self.data_thread.stop_reading()
            
            if self.serial_param:
                POWER_StopCurrentReading(self.serial_param, POWER_CHANNEL_1)
                USB_CloseDevice(self.serial_param)
            
            event.accept()
        except Exception as e:
            print(f"关闭设备错误: {str(e)}")
            event.accept()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle('Fusion')
    
    # 创建主窗口
    window = ProfessionalCurrentMonitor()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
