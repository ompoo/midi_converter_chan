import mido
from mido import Message, MidiFile, MidiTrack, MetaMessage
from mcc import midi_manager

def _notes_chenger(mid,key):
    # key分全ての音を上げ下げする
    for i, track in enumerate(mid.get_tracks):
        changed_note = track.note + key #key分上げる
        print('Track {}: {}'.format(i, track.name),'->','Track {}: {}'.format(i, track.name))
        changed_mid = midi_manager()
        changed_mid.add_note(changed_note, track.velocity, track.time)
    changed_note.save("tmp.mid")

    

