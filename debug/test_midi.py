from mcc import midi_manager as m
from mcc.midi import octave_chenger as ac

mid = m.MidiManager()
mid.add_note(64, 127, 0,100)

mid.save('./debug/test_midi.mid')

ac.notes_down(mid)



