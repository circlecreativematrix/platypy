from MidiHolder import MidiHolder


midi = MidiHolder(1, 67)
notes = [57 ,76,56,45,66,33,25,77]
dur = [500, 1000, 250, 125, 750]
track  = 0
for i in range (0, len(notes)):
    midi.add_note(track,notes[i],dur[i%len(dur)])

midi.save("./output.mid")