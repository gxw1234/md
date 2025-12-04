paht = r"D:\py\md\dox\hello.wav"

import sys
from PyQt5.QtCore import QThread, QObject, pyqtSignal
import wave
import pyaudio

class AudioPlayer(QThread):
    finished = pyqtSignal()

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
        self.stopped = False
    def stop_audio(self):
        self.stopped = True

    def run(self):
        wf = wave.open(self.file_path, 'rb')
        p = pyaudio.PyAudio()
        stream = p.open(format=p.get_format_from_width(wf.getsampwidth()),
                        channels=wf.getnchannels(),
                        rate=wf.getframerate(),
                        output=True)
        data = wf.readframes(1024)

        while data and not self.stopped:
            stream.write(data)
            data = wf.readframes(1024)
        stream.stop_stream()
        stream.close()
        p.terminate()
        if self.stopped:
            print("Audio playback stopped.")
        else:
            print("Audio playback finished.")
        self.finished.emit()