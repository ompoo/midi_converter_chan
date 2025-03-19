import mido
from mido import Message, MidiFile, MidiTrack, MetaMessage
from mcc import midi_manager

def _notes_chenger(mid,key):
    # key分全ての音を上げ下げする
    changed_mid = midi_manager.MidiManager()
    for i, track in enumerate(mid.track):
        changed_note = track.note + key #key分上げる
        print('Track {}: {}'.format(i, track),'->','Track {}: {}'.format(i, track))
        changed_mid.add_note(changed_note, track.velocity, track.time)
    changed_mid.save("tmp.mid")


def notes_up(mid,n):
    _notes_chenger(mid,int(12*n))# nオクターブ上げる

def notes_down(mid,n):
    _notes_chenger(mid,int((-12)*n))# nオクターブ下げる


