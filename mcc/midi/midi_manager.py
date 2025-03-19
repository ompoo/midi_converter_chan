import mido
from mido import Message, MidiFile, MidiTrack, MetaMessage

class MidiManager:
    def __init__(self):
        self.mid = MidiFile()  # 新しい MIDI ファイルの作成
        self.track = MidiTrack()
        self.mid.tracks.append(self.track)
        
    @classmethod
    def load_midi(cls, path):
        instance = cls()
        try:
            instance.mid = MidiFile(path)
        except Exception as e:
            print("error:", e)
        instance.track = MidiTrack()
        instance.mid.tracks.append(instance.track)
        return instance

    def add_track(self, track):
        self.mid.tracks.append(track)

    def add_note_on(self, note, time, velocity=64):
        """
        note_on イベントは delay だけ待って追加され、
        note_off イベントは note_on から duration 後に追加されます。
        delay: note_on までのデルタタイム（ticks）
        duration: note_on 後に note_off までのデルタタイム（ticks）
        ms
        """
        self.track.append(Message('note_on', note=note, velocity=velocity, time=time))
        # note_off は note_on から duration tick 後に発生
    
    def add_note_off(self, note, time):
        self.track.append(Message('note_off', note=note, velocity=0, time=time))

    def get_track(self, index):
        return self.mid.tracks[index]
    
    def get_tracks(self):
        return self.mid.tracks
        
    def save(self, filename):
        self.mid.save(filename)
