import mido
from mido import Message, MidiFile, MidiTrack, MetaMessage


class MidiManager:
    def __init__(self):
        self.mid = MidiFile() # Create a new midi file
        self.track = MidiTrack()
        self.mid.tracks.append(self.track)
        
    @classmethod
    def load_midi(self,path):
        try:
            self.mid = MidiFile(path)
        except Exception:
            print("error")
        self.track = MidiTrack()
        self.mid.tracks.append(self.track)

    def add_track(self, track):
        self.mid.tracks.append(track)

    def add_note(self, note, velocity, time):
        self.track.append(Message('note_on', note=note, velocity=velocity, time=time))
        self.track.append(Message('note_off', note=note, time=time))

    def get_track(self, index):
        return self.mid.tracks[index]
    
    def get_tracks(self):
        return self.mid.tracks
        
    def save(self, filename):
        self.mid.save(filename)
        