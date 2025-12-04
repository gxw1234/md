import pyaudio
import wave

# 录音参数
FORMAT = pyaudio.paInt16  # 音频格式
CHANNELS = 1               # 单声道
RATE = 16000               # 采样率 16KHz
CHUNK = 1024               # 每个缓冲区的样本数量
WAVE_OUTPUT_FILENAME = "output.pcm"  # 输出文件名

# 创建PyAudio对象
p = pyaudio.PyAudio()

# 打开音频流
stream = p.open(format=FORMAT,
                channels=CHANNELS,
                rate=RATE,
                input=True,
                frames_per_buffer=CHUNK)

print("开始录音...")

frames = []

# 录音时间设置（例如录制5秒）
record_seconds = 5

for i in range(0, int(RATE / CHUNK * record_seconds)):
    data = stream.read(CHUNK)
    frames.append(data)

print("录音结束.")

# 停止录音
stream.stop_stream()
stream.close()
p.terminate()

# 将录制的数据写入PCM文件
with open(WAVE_OUTPUT_FILENAME, 'wb') as wf:
    wf.write(b''.join(frames))

print(f"录音已保存为 {WAVE_OUTPUT_FILENAME}")
