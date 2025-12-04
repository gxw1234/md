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
                             QScrollArea, QSizePolicy, QGraphicsOpacityEffect)
from PyQt5.QtCore import QTimer, pyqtSignal, QThread, Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPalette, QLinearGradient, QBrush, QPainter, QIcon
import pyqtgraph as pg
import collections

from usb_Power import *
from usb_device import *

class CurrentDataThread(QThread):
    """电流数据读取线程"""
    data_received = pyqtSignal(list)  # 信号：电流值列表
    
    def __init__(self, serial_param):
        super().__init__()
        self.serial_param = serial_param
        self.running = False
        
    def run(self):
        """线程主循环"""
        while self.running:
            try:
                buffer_size = 500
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
                        # 只发送数据，时间戳由绘图组件管理
                        self.data_received.emit(current_values)
                # 固定的读取间隔
                time.sleep(0.06)  # 50ms读取一次，更稳定
                
            except Exception as e:
                print(f"读取数据错误: {e}")
                time.sleep(0.1)  # 出错时等待100ms
    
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

class ProfessionalPyQtGraphWidget(QWidget):
    """专业PyQtGraph绘图组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 创建PyQtGraph绘图组件
        self.plot_widget = pg.PlotWidget()
        
        # 设置布局
        layout = QVBoxLayout()
        layout.addWidget(self.plot_widget)
        self.setLayout(layout)
        
        # 初始化数据缓存
        self.max_time_window = 30.0  # 显示最近30秒的数据
        self.data_buffer = collections.deque(maxlen=100000)  # 存储电流值
        self.time_buffer = collections.deque(maxlen=100000)  # 存储对应的时间
        self.start_time = time.time()
        self.sample_interval = 0.001  # 假设1ms采样间隔
        self.current_time = 0.0  # 当前时间计数器
        
        # 设置专业图形样式
        self.setup_professional_plot()
        
    def setup_professional_plot(self):
        """设置专业图形样式"""
  
        self.plot_widget.setBackground('w')  # 白色背景
        self.plot_widget.setTitle('实时电流测量', color='#2c3e50', size='14pt')
        self.plot_widget.setLabel('left', '电流 (mA)', color='#34495e', size='12pt')
        self.plot_widget.setLabel('bottom', '时间 (秒)', color='#34495e', size='12pt')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setXRange(0, self.max_time_window)
        self.plot_widget.setYRange(0, 100)  # 初始电流范围
        self.curve = self.plot_widget.plot([], [], pen=pg.mkPen('#3498db', width=1), name='电流')
        self.plot_widget.addLegend()
        
        # 添加两根测量线
        self.measurement_line1 = pg.InfiniteLine(angle=90, movable=True, pen='r')
        self.measurement_line2 = pg.InfiniteLine(angle=90, movable=True, pen='r')
        self.plot_widget.addItem(self.measurement_line1, ignoreBounds=True)
        self.plot_widget.addItem(self.measurement_line2, ignoreBounds=True)

        # 设置初始位置（x=3 和 x=7）
        self.measurement_line1.setPos(3)
        self.measurement_line2.setPos(7)
        
        # 连接信号以更新测量信息
        self.measurement_line1.sigPositionChanged.connect(self.update_measurement)
        self.measurement_line2.sigPositionChanged.connect(self.update_measurement)
        
        # 创建标签以显示测量信息
        self.distance_label = pg.TextItem(text="", anchor=(0.5, 1))
        self.plot_widget.addItem(self.distance_label)
        
        # 初始化测量信息
        self.update_measurement()
    
    def update_measurement(self):
        """更新测量信息 - 计算两线之间的距离和平均值"""
        # 获取两根线的位置
        x1 = self.measurement_line1.pos().x()
        x2 = self.measurement_line2.pos().x()
        
        # 计算距离
        distance = abs(x2 - x1)
        
        # 计算在两根线之间的点数和平均值
        points_count, average_y = self.get_points_and_average_in_range(x1, x2)
        
        # 更新标签
        self.distance_label.setText(f"距离: {distance:.2f}s, 点数: {points_count}, 平均值: {average_y:.2f}mA")
        self.distance_label.setPos((x1 + x2) / 2, self.get_label_y_position())
    
    def get_points_and_average_in_range(self, x1, x2):
        """获取在 x1 和 x2 之间的索引"""
        if len(self.data_buffer) == 0 or len(self.time_buffer) == 0:
            return 0, 0.0
        
        times = list(self.time_buffer)
        values = list(self.data_buffer)
        
        # 获取在 x1 和 x2 之间的数据
        min_x, max_x = min(x1, x2), max(x1, x2)
        range_values = []
        
        for i, t in enumerate(times):
            if min_x <= t <= max_x:
                range_values.append(values[i])
        
        # 计算在范围内的点的数量
        points_count = len(range_values)
        
        # 计算在范围内的 y 值的平均值
        if points_count > 0:
            average_y = sum(range_values) / points_count
        else:
            average_y = 0  # 没有点时的默认值
        
        return points_count, average_y
    
    def get_label_y_position(self):
        """获取标签的Y位置"""
        try:
            view_range = self.plot_widget.plotItem.vb.viewRange()
            y_range = view_range[1]
            return y_range[1] - (y_range[1] - y_range[0]) * 0.1  # 位于顶部10%的位置
        except:
            return 100
        
    def update_data(self, new_data):
        """更新数据 - 使用连续时间序列"""
        if not new_data:
            return
        for current_value in new_data:
            self.data_buffer.append(current_value)
            self.time_buffer.append(self.current_time)
            self.current_time += self.sample_interval  # 每个点递增1ms
        if len(self.data_buffer) > 0:
            times = list(self.time_buffer)
            values = list(self.data_buffer)
            
            # 只显示时间窗口内的数据
            if self.current_time > self.max_time_window:
                # 找到时间窗口的起始索引
                start_time = self.current_time - self.max_time_window
                start_idx = 0
                for i, t in enumerate(times):
                    if t >= start_time:
                        start_idx = i
                        break
                
                display_times = times[start_idx:]
                display_values = values[start_idx:]
            else:
                display_times = times
                display_values = values
            
            # 更新主曲线
            self.curve.setData(display_times, display_values)
            
            # 动态调整X轴范围（滚动显示）
            if self.current_time > self.max_time_window:
                self.plot_widget.setXRange(self.current_time - self.max_time_window, self.current_time)
            else:
                self.plot_widget.setXRange(0, max(self.max_time_window, self.current_time + 1))
            
            # 动态调整Y轴范围
            if display_values:
                min_val, max_val = min(display_values), max(display_values)
                margin = (max_val - min_val) * 0.1 if max_val != min_val else 10
                self.plot_widget.setYRange(min_val - margin, max_val + margin)
        
    def set_y_range(self, y_min, y_max):
        """设置Y轴范围"""
        self.plot_widget.setYRange(y_min, y_max)
        
    def set_max_points(self, max_points):
        """设置最大显示点数"""
        # 调整时间窗口
        time_window_map = {
            100: 0.1,       # 100ms -> 0.1s
            1000: 1.0,      # 1s -> 1s  
            3000: 3.0,      # 3s -> 3s
            10000: 10.0,    # 10s -> 10s
            30000: 30.0,  # 10s -> 10s
            60000: 60.0,    # 1min -> 60s
            600000: 600.0   # 10min -> 600s
        }
        
        self.max_time_window = time_window_map.get(max_points, 30.0)
        
    def get_visible_data(self):
        """获取当前显示窗口内的数据"""
        if len(self.data_buffer) == 0:
            return []
        
        times = list(self.time_buffer)
        values = list(self.data_buffer)
        
        # 获取当前显示的时间范围
        if self.current_time > self.max_time_window:
            start_time = self.current_time - self.max_time_window
            # 找到时间窗口内的数据
            visible_values = []
            for i, t in enumerate(times):
                if t >= start_time:
                    visible_values.extend(values[i:])
                    break
            return visible_values
        else:
            return values
    
    def clear_data(self):
        """清空数据"""
        self.data_buffer.clear()
        self.time_buffer.clear()
        self.current_time = 0.0
        self.curve.setData([], [])
        self.plot_widget.setXRange(0, self.max_time_window)
        self.plot_widget.setYRange(0, 100)

    def toggle_measurement_tools(self, show):
        try:
            if show:
                view_range = self.plot_widget.plotItem.vb.viewRange()[0]
                x_min, x_max = view_range[0], view_range[1]
                center = (x_min + x_max) / 2.0
                pos1 = max(x_min, min(center - 2.0, x_max))
                pos2 = max(x_min, min(center + 2.0, x_max))
                self.measurement_line1.setPos(pos1)
                self.measurement_line2.setPos(pos2)
                self.measurement_line1.setVisible(True)
                self.measurement_line2.setVisible(True)
                self.distance_label.setVisible(True)
                self.update_measurement()
            else:
                self.measurement_line1.setVisible(False)
                self.measurement_line2.setVisible(False)
                self.distance_label.setVisible(False)
        except Exception:
            pass

    def toggle_crosshair(self, show):
        pass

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

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_inspection)  # 连接定时器超时信号到槽函数
        
    def init_ui(self):
        """初始化专业UI"""
        self.setWindowTitle('U2X 0.1.5: 电流测量系统')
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
        self.mode_group = QGroupBox("测量模式")
        self.mode_group.setVisible(False)  # 初始隐藏，连接设备后显示
        mode_layout = QVBoxLayout()
        self.mode_group.setLayout(mode_layout)
        
        self.source_mode_btn = QPushButton("开启测量模式")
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
        self.source_mode_btn.setChecked(False)  # 初始未开启
        self.source_mode_btn.clicked.connect(self.toggle_measurement_mode)
        mode_layout.addWidget(self.source_mode_btn)
        
        layout.addWidget(self.mode_group)
        
        # 电源设置
        self.power_group = QGroupBox("电源设置")
        self.power_group.setVisible(False)  # 初始隐藏
        power_layout = QVBoxLayout()
        self.power_group.setLayout(power_layout)
        
        # 电压设置
        voltage_layout = QHBoxLayout()
        voltage_layout.addWidget(QLabel("电压:"))
        self.voltage_slider = QSlider(Qt.Horizontal)
        self.voltage_slider.setRange(0, 5000)
        self.voltage_slider.setValue(3000)
        self.voltage_slider.valueChanged.connect(self.update_voltage_display)
        voltage_layout.addWidget(self.voltage_slider)
        
        # 电压输入（可编辑）
        self.voltage_input = QSpinBox()
        self.voltage_input.setRange(0, 5000)
        self.voltage_input.setSuffix(" mV")
        self.voltage_input.setValue(3000)
        self.voltage_input.setSingleStep(10)
        self.voltage_input.setMinimumWidth(90)
        self.voltage_input.valueChanged.connect(self.on_voltage_input_changed)
        voltage_layout.addWidget(self.voltage_input)
        power_layout.addLayout(voltage_layout)
        
        # 电源输出开关
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("启用输出:"))
        self.output_toggle = QCheckBox()
        self.output_toggle.setChecked(False)
        self.output_toggle.stateChanged.connect(self.toggle_output)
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
        
        layout.addWidget(self.power_group)
        
        # 采样参数
        self.sample_group = QGroupBox("采样参数")
        self.sample_group.setVisible(False)  # 初始隐藏
        sample_layout = QVBoxLayout()
        self.sample_group.setLayout(sample_layout)
        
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
        
        layout.addWidget(self.sample_group)
        
        # 控制按钮
        self.control_group = QGroupBox("控制")
        self.control_group.setVisible(False)  # 初始隐藏
        control_layout = QVBoxLayout()
        self.control_group.setLayout(control_layout)
        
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
        
        layout.addWidget(self.control_group)
        
        # 显示选项
        self.display_group = QGroupBox("显示选项")
        self.display_group.setVisible(False)  # 初始隐藏
        display_layout = QVBoxLayout()
        self.display_group.setLayout(display_layout)
        
        # 时间戳
        timestamp_layout = QHBoxLayout()
        timestamp_layout.addWidget(QLabel("时间戳:"))
        self.timestamp_toggle = QCheckBox()
        self.timestamp_toggle.setChecked(True)
        timestamp_layout.addWidget(self.timestamp_toggle)
        timestamp_layout.addStretch()
        display_layout.addLayout(timestamp_layout)
        
        # 测量工具控制
        measure_layout = QHBoxLayout()
        measure_layout.addWidget(QLabel("测量线:"))
        self.measure_toggle = QCheckBox()
        self.measure_toggle.setChecked(False)
        self.measure_toggle.stateChanged.connect(self.toggle_measurement_display)
        measure_layout.addWidget(self.measure_toggle)
        measure_layout.addStretch()
        display_layout.addLayout(measure_layout)
        
        # 十字光标控制
        crosshair_layout = QHBoxLayout()
        crosshair_layout.addWidget(QLabel("十字光标:"))
        self.crosshair_toggle = QCheckBox()
        self.crosshair_toggle.setChecked(False)
        self.crosshair_toggle.stateChanged.connect(self.toggle_crosshair_display)
        crosshair_layout.addWidget(self.crosshair_toggle)
        crosshair_layout.addStretch()
        display_layout.addLayout(crosshair_layout)
        
        # 导出按钮
        export_layout = QHBoxLayout()
        self.save_btn = QPushButton("保存/导出")
        self.save_btn.clicked.connect(self.save_data)
        export_layout.addWidget(self.save_btn)
        
        self.screenshot_btn = QPushButton("屏幕快照")
        self.screenshot_btn.clicked.connect(self.take_screenshot)
        export_layout.addWidget(self.screenshot_btn)
        display_layout.addLayout(export_layout)
        
        layout.addWidget(self.display_group)
        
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

    def toggle_output(self, state):
        if state == 2:
            POWER_PowerOn(self.serial_param,POWER_CHANNEL_1)

            value =self.voltage_slider.value()

            POWER_SetVoltage(self.serial_param, POWER_CHANNEL_1, value)
        else:
            POWER_PowerOff(self.serial_param,POWER_CHANNEL_1)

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
        
        # 时间范围标题和当前范围显示
        time_range_header = QHBoxLayout()
        time_range_title = QLabel("时间范围:")
        time_range_title.setStyleSheet("font-weight: bold; color: #2c3e50;")
        time_range_header.addWidget(time_range_title)
        
        self.current_range_label = QLabel("当前: 30s")
        self.current_range_label.setStyleSheet("""
            QLabel {
                background-color: #007bff;
                color: white;
                padding: 4px 8px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        time_range_header.addWidget(self.current_range_label)
        time_range_header.addStretch()
        chart_layout.addLayout(time_range_header)
        
        # 时间范围按钮
        time_range_layout = QHBoxLayout()
        time_ranges = ["100ms", "1s", "3s", "10s", "30s", "1min", "10min"]
        self.time_range_buttons = []
        for range_text in time_ranges:
            btn = QPushButton(range_text)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, r=range_text: self.set_time_range(r))
            # 设置按钮样式
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #f8f9fa;
                    color: #495057;
                    border: 2px solid #dee2e6;
                    padding: 8px 12px;
                    border-radius: 6px;
                    font-weight: bold;
                    min-width: 50px;
                }
                QPushButton:hover {
                    background-color: #e9ecef;
                    border-color: #007bff;
                }
                QPushButton:checked {
                    background-color: #007bff;
                    color: white;
                    border-color: #007bff;
                }
                QPushButton:pressed {
                    background-color: #0056b3;
                }
            """)
            self.time_range_buttons.append(btn)
            time_range_layout.addWidget(btn)
        
        # 默认选择30s（索引4）
        self.time_range_buttons[4].setChecked(True)
        
        chart_layout.addLayout(time_range_layout)
        
        # PyQtGraph图表
        self.chart_widget = ProfessionalPyQtGraphWidget()
        chart_layout.addWidget(self.chart_widget)
        
        # 在chart_widget创建后设置默认时间范围
        self.set_time_range("30s")
        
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
        self.show_measure_btn = QPushButton("显示测量线")
        self.show_measure_btn.clicked.connect(lambda: self.chart_widget.toggle_measurement_tools(True))
        select_layout.addWidget(self.show_measure_btn)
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
        """电压滑块变化 -> 同步到输入框并下发电压"""
        # 同步到输入框，避免递归信号
        if hasattr(self, 'voltage_input') and self.voltage_input.value() != value:
            try:
                self.voltage_input.blockSignals(True)
                self.voltage_input.setValue(value)
            finally:
                self.voltage_input.blockSignals(False)
        POWER_SetVoltage(self.serial_param, POWER_CHANNEL_1, value)

    def on_voltage_input_changed(self, value):
        """电压输入变化 -> 同步到滑块并下发电压"""
        if hasattr(self, 'voltage_slider') and self.voltage_slider.value() != value:
            try:
                self.voltage_slider.blockSignals(True)
                self.voltage_slider.setValue(value)
            finally:
                self.voltage_slider.blockSignals(False)
        POWER_SetVoltage(self.serial_param, POWER_CHANNEL_1, value)

        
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
        # 更新按钮选中状态，确保只有一个按钮被选中
        for btn in self.time_range_buttons:
            is_selected = btn.text() == range_text
            btn.setChecked(is_selected)
        
        # 更新当前范围显示标签
        self.current_range_label.setText(f"当前: {range_text}")
        
        # 根据时间范围调整显示点数（按1ms采样间隔计算）
        range_map = {
            "100ms": 100,      # 100ms = 100个点
            "1s": 1000,        # 1s = 1000个点
            "3s": 3000,        # 3s = 3000个点
            "10s": 10000,      # 10s = 10000个点
            "30s": 30000,  # 10s = 10000个点
            "1min": 60000,     # 1min = 60000个点
            "10min": 600000    # 10min = 600000个点
        }
        
        if range_text in range_map:
            self.chart_widget.set_max_points(range_map[range_text])
    
    def toggle_measurement_display(self, state):
        """切换测量工具显示"""
        self.chart_widget.toggle_measurement_tools(state == 2)
    
    def toggle_crosshair_display(self, state):
        """切换十字光标显示"""
        self.chart_widget.toggle_crosshair(state == 2)



    def update_inspection(self):
        # 如果没有连接设备，不需要检查
        if self.serial_param is None:
            return
            
        try:
            max_devices = 10
            devices = (DeviceInfo * max_devices)()

            result = USB_ScanDevices(ctypes.byref(devices), max_devices)

            if result <= 0:
                print("未扫描到设备，设备可能已断开")
                self.handle_device_disconnection()
                return

            # 检查当前设备是否还在列表中
            current_serials = []
            for i in range(result):
                device = devices[i]
                serial = device.serial.decode('utf-8', errors='ignore').strip('\x00')
                current_serials.append(serial)

            current_device_serial = self.serial_param.decode('utf-8', errors='ignore').strip('\x00')
            if current_device_serial not in current_serials:
                print(f"设备 {current_device_serial} 已断开连接")
                self.handle_device_disconnection()
                
        except Exception as e:
            print(f"检查设备连接时出错: {str(e)}")
            # 连续出错也认为设备可能断开
            self.handle_device_disconnection()
    
    def handle_device_disconnection(self):
        """处理设备断开连接"""
        try:
            print("处理设备断开连接...")

            # 最优先尝试关闭输出（若设备仍可响应）
            try:
                if self.serial_param:
                    POWER_PowerOff(self.serial_param, POWER_CHANNEL_1)
            except Exception:
                pass

            # 关闭设备
            try:
                if self.serial_param:
                    USB_CloseDevice(self.serial_param)
            except Exception:
                pass
            
            # 停止定时器
            if self.timer.isActive():
                self.timer.stop()
            
            # 停止监控
            if self.is_monitoring:
                self.stop_monitoring()
            
            # 强制停止数据线程
            if self.data_thread:
                print("强制停止数据读取线程...")
                self.data_thread.stop_reading()
                if self.data_thread.isRunning():
                    self.data_thread.wait(2000)  # 等待最多2秒
                self.data_thread = None
                print("数据读取线程已停止")
            
            # 重置状态
            self.is_monitoring = False
            
            # 输出UI恢复默认
            try:
                if hasattr(self, 'output_toggle'):
                    self.output_toggle.blockSignals(True)
                    self.output_toggle.setChecked(False)
                    self.output_toggle.blockSignals(False)
                if hasattr(self, 'voltage_slider'):
                    self.voltage_slider.blockSignals(True)
                    self.voltage_slider.setValue(3000)
                    self.voltage_slider.blockSignals(False)
                if hasattr(self, 'voltage_input'):
                    self.voltage_input.blockSignals(True)
                    self.voltage_input.setValue(3000)
                    self.voltage_input.blockSignals(False)
            except Exception:
                pass
            
            # 更新UI状态
            self.device_status_label.setText("设备已断开")
            self.device_status_label.setStyleSheet("color: #dc3545; font-weight: bold;")
            self.device_info_label.setText("设备: 未连接")
            self.status_info_label.setText("状态: 设备断开")
            
            # 重置按钮状态
            self.connect_btn.setText("重新连接")
            self.connect_btn.setEnabled(True)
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
            
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(False)
            
            # 清空版本信息
            self.version_label.setText("设备已断开")
            self.build_label.setText("")
            
            # 清空序列号
            self.serial_param = None
            
            # 隐藏测量模式按钮和功能区域
            self.mode_group.setVisible(False)
            self.power_group.setVisible(False)
            self.sample_group.setVisible(False)
            self.control_group.setVisible(False)
            self.display_group.setVisible(False)
            
            # 重置测量模式按钮状态
            self.source_mode_btn.setChecked(False)
            self.source_mode_btn.setText("开启测量模式")
            self.source_mode_btn.setStyleSheet("""
                QPushButton {
                    background-color: #007bff;
                    color: white;
                    font-weight: bold;
                    padding: 12px;
                    border-radius: 6px;
                }
            """)

            # 显示断开提示
            QMessageBox.warning(self, '设备断开', '检测到USB设备已断开连接，请检查设备连接状态。')
            
        except Exception as e:
            print(f"处理设备断开时出错: {str(e)}")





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
            # 重置所有状态（重要！）
            self.is_monitoring = False
            self.data_thread = None
            
            # 重置按钮状态
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)

            # 输出UI恢复默认（不下发命令）
            try:
                if hasattr(self, 'output_toggle'):
                    self.output_toggle.blockSignals(True)
                    self.output_toggle.setChecked(False)
                    self.output_toggle.blockSignals(False)
                if hasattr(self, 'voltage_slider'):
                    self.voltage_slider.blockSignals(True)
                    self.voltage_slider.setValue(3000)
                    self.voltage_slider.blockSignals(False)
                if hasattr(self, 'voltage_input'):
                    self.voltage_input.blockSignals(True)
                    self.voltage_input.setValue(3000)
                    self.voltage_input.blockSignals(False)
            except Exception:
                pass
            
            # 连接成功后读取并显示版本信息
            self.update_version_info()

            # 显示测量模式按钮（带动画）
            self.animate_show_widget(self.mode_group)

            self.timer.start(1000)

            
        except Exception as e:
            QMessageBox.critical(self, '连接错误', f'连接设备失败: {str(e)}')
    
    def start_monitoring(self):
        """开始监控"""

        if self.serial_param is None:
            print("错误: 设备未连接")
            QMessageBox.warning(self, '错误', '请先连接设备')
            return
        
        try:
            # 清空之前的数据
            self.all_current_values.clear()
            self.total_samples = 0
            try:
                self.update_statistics()
            except Exception as stats_e:
                print(f"更新统计信息时出错: {str(stats_e)}")
            # 重新启动电流读取
            result = POWER_StartCurrentReading(self.serial_param, POWER_CHANNEL_1)
            if result != 0:
                QMessageBox.critical(self, '启动失败', f'启动电流读取失败，错误代码: {result}')
                return
            

            self.data_thread = CurrentDataThread(self.serial_param)
            self.data_thread.data_received.connect(self.on_data_received)
            self.data_thread.start_reading()

            self.is_monitoring = True
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.status_info_label.setText("状态: 监控中")

            
        except Exception as e:
            print(f"启动监控时发生异常: {str(e)}")
            import traceback
            traceback.print_exc()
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
    
    def on_data_received(self, current_values):
        """处理接收到的数据"""
        try:
            # 更新图表
            if self.realtime_toggle.isChecked():
                self.chart_widget.update_data(current_values)

            # 更新统计
            self.total_samples += len(current_values)
            self.all_current_values.extend(current_values)
            
            # 更新统计信息
            self.update_statistics()

        except Exception as e:
            print(f"处理数据错误: {str(e)}")
    
    def update_statistics(self):
        """更新统计信息 - 基于当前显示窗口"""
        # 获取当前显示窗口的数据
        visible_data = self.chart_widget.get_visible_data()
        
        if visible_data and len(visible_data) > 0:
            avg_current = sum(visible_data) / len(visible_data)
            max_current = max(visible_data)
            min_current = min(visible_data)
            
            # 计算功率和能量
            voltage = self.voltage_slider.value() / 1000.0  # 转换为V
            power = avg_current * voltage  # mW
            energy = power * len(visible_data) * 0.001 / 3600  # mWh (1ms采样间隔)
            
            self.avg_label.setText(f"平均: {avg_current:.5f} mA")
            self.max_label.setText(f"最大: {max_current:.5f} mA")
            self.min_label.setText(f"最小: {min_current:.5f} mA")
            self.time_label.setText(f"窗口时间: {len(visible_data) * 0.001:.3f}s")
            self.power_label.setText(f"功率: {power:.3f} mW")
            self.energy_label.setText(f"能量: {energy:.6f} mWh")
        else:
            # 没有数据时显示默认值
            self.avg_label.setText("平均: 0.00 mA")
            self.max_label.setText("最大: 0.00 mA")
            self.min_label.setText("最小: 0.00 mA")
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
    
    def animate_show_widget(self, widget):
        """动画显示组件"""
        widget.setVisible(True)
        
        # 创建透明度效果
        opacity_effect = QGraphicsOpacityEffect()
        widget.setGraphicsEffect(opacity_effect)
        
        # 创建透明度动画
        opacity_animation = QPropertyAnimation(opacity_effect, b"opacity")
        opacity_animation.setDuration(600)  # 600ms动画
        opacity_animation.setEasingCurve(QEasingCurve.OutBack)  # 弹性效果
        opacity_animation.setStartValue(0.0)
        opacity_animation.setEndValue(1.0)
        opacity_animation.start()
        
        # 保存动画引用防止被垃圾回收
        if not hasattr(self, 'animations'):
            self.animations = []
        self.animations.append(opacity_animation)
    
    def animate_show_groups(self):
        """动画显示四个功能组"""
        groups = [self.power_group, self.sample_group, self.control_group, self.display_group]
        
        for i, group in enumerate(groups):
            # 延迟显示每个组，创建滚动上来的效果
            def show_group(g):
                self.animate_show_widget(g)
            
            QTimer.singleShot(i * 250, lambda g=group: show_group(g))
    
    def toggle_measurement_mode(self):
        """切换测量模式"""
        if self.source_mode_btn.isChecked():
            # 开启测量模式
            if self.serial_param:
                try:
                    result = POWER_StartTestMode(self.serial_param, POWER_CHANNEL_1)
                    if result != 0:
                        QMessageBox.critical(self, '错误', f'开启测量模式失败，错误代码: {result}')
                        self.source_mode_btn.setChecked(False)
                        return
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'开启测量模式失败: {str(e)}')
                    self.source_mode_btn.setChecked(False)
                    return
            else:
                QMessageBox.warning(self, '错误', '请先连接设备')
                self.source_mode_btn.setChecked(False)
                return
            
            self.source_mode_btn.setText("关闭测量模式")
            self.source_mode_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc3545;
                    color: white;
                    font-weight: bold;
                    padding: 12px;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background-color: #c82333;
                }
            """)
            self.status_info_label.setText("状态: 测量模式已开启")
            
            # 显示四个功能区域
            self.animate_show_groups()
            
        else:
            # 关闭测量模式
            if self.serial_param:
                try:
                    result = POWER_StopTestMode(self.serial_param, POWER_CHANNEL_1)
                    if result != 0:
                        QMessageBox.warning(self, '警告', f'关闭测量模式失败，错误代码: {result}')
                except Exception as e:
                    QMessageBox.warning(self, '警告', f'关闭测量模式失败: {str(e)}')
            
            self.source_mode_btn.setText("开启测量模式")
            self.source_mode_btn.setStyleSheet("""
                QPushButton {
                    background-color: #007bff;
                    color: white;
                    font-weight: bold;
                    padding: 12px;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background-color: #0056b3;
                }
            """)
            self.status_info_label.setText("状态: 测量模式已关闭")
            
            # 隐藏四个功能区域
            groups = [self.power_group, self.sample_group, self.control_group, self.display_group]
            for group in groups:
                group.setVisible(False)
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        try:
            if self.data_thread:
                self.data_thread.stop_reading()
            
            if self.serial_param:
                POWER_StopCurrentReading(self.serial_param, POWER_CHANNEL_1)
                USB_CloseDevice(self.serial_param)
            
            if self.timer:
                self.timer.stop()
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
