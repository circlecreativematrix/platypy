from ShowTime import ShowTime
import yaml
import sys
import mido
import json
from ConvertNote import ConvertNote
import copy
class MamlReader():
    def __init__(self):
        self.args = self.argsToDict()
        self.header = {}
        self.melodies = []
        self.melody_names = {}
        self.songs = []
        
        self.show = ShowTime()
        self.main()

    def load_maml(self, loaded_yaml):
        self.header = loaded_yaml['header']
        self.melodies = loaded_yaml['melody']
        for melody in self.melodies:
            name = melody['name']
            sustain = melody.get('sustain', None)
            octave = int(melody.get("octave", None) or 0)
            if melody.get('type') == "beat_and_string":
                notes = list(map(float,[*melody['notes']]))
               
                melody_out = self.notes_beats_to_notes(notes, melody['beats'], self.header['tempo'],sustain, octave,  None)
                
                self.melody_names[name]= melody_out
              
            elif melody.get('type') == "beat_and_named":
                #print('got here')
                melody_out = self.named_beats_to_notes(melody['named'], melody['beats'], self.header['tempo'],sustain,octave, None)
                self.melody_names[name]= melody_out
            
            elif melody.get('type') == "beat_and_notes":
                #print('got here')
                melody_out = self.notes_beats_to_notes(melody['notes'], melody['beats'], self.header['tempo'],sustain,octave, None)
                self.melody_names[name]= melody_out
            else:
                self.melody_names[name]= melody['notes']
        self.songs = loaded_yaml['songs']
      

    def handle_songs(self):
        song_out = []
        i = 0 
        for song in self.songs:
            #print(type(song) , 'song', song)
            song_data = {}
            song_data['header'] = self.header
            song_data['ch']= song.get('channel', 1)
            song_data['commands'] = []
            if song.get('type') == "split_string":
                song['song'] = [*song['song']]
                print(song['song'])
            for key, val in song.items():
                if key == 'song':
                    for melody in val:
                        rest_all = False
                        if melody[0] == "_":
                            melody = melody[1:]
                            rest_all= True
                            print('restalltrue!!', melody)
                        finder = self.melody_names.get(melody)
                        print(self.melody_names.get(melody), 'melody!')
                        if finder:
                            found_copy = copy.deepcopy(finder)
                            for note in found_copy:
                                if rest_all:
                                  
                                    note['midi_note'] = -1
                                    #note['dur'] = note.get('dur') * -1
                                note['ch'] = song.get('channel', note.get('ch', 1))
                                song_data['commands'].append(note)
            song_out.append(copy.deepcopy(song_data))
            i+=1
        print(json.dumps(song_out, indent=3), 'sout')
        return song_out

    def main(self):
        
        yaml_path= self.args.get('input')
        loaded_yaml = None
        if yaml_path:
            loaded_yaml = self.show.use_file(yaml_path)
            self.load_maml(loaded_yaml)
            note_datas= self.handle_songs()
            results = []
            name = "IAC_DRIVER b1"
            if self.args.get('driver'):
                name = self.args.get('driver')
            #output_port = mido.get_output_names
            print('using', name)
            port = mido.open_output(name)
            for song in note_datas:
                show = ShowTime()
                results.append(show.thread_on(port, song))
                show.start()


    def named_beats_to_notes(self, named_notes, beats, tempo, sustain = 0 , octave = None, chord = None):
        note_output = []
        convert = ConvertNote()
        if not tempo: 
            tempo = self.header.tempo
        if chord and type(chord) == type(4):
            chord = [chord]
        #"chord": chord[i%len(chord)] 
        i = 0 
        print(beats, "outer")
        
        for note in named_notes:
            if octave: 
                if len(note) == 2:
                    note = note[0] + str(int(note[-1])+octave)
                elif len(note) == 3:
                    note = note[0] + str(int(note[1])+octave) + note[2]
            if chord:
                  note_output.append({
            "midi_note" : convert.midi_note[note],
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            "chord": chord[i%len(chord)] ,
            "sustain": sustain }
            )
            else:
                note_output.append( {
            "midi_note" : convert.midi_note[note],
            "sustain": sustain,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            
            }
            )
            i +=1 
        #print(note_output, "output")
        
        return note_output

    def notes_beats_to_notes(self, notes, beats, tempo, sustain = 0 , octave = None, chord = None):
        note_output = []
        if not tempo: 
            tempo = self.header.tempo
        if chord and type(chord) == type(4):
            chord = [chord]
        #"chord": chord[i%len(chord)] 
        i = 0 
        
        for note in notes:
            if type(note) == type([]):
                # make chord
                j = 0
                for cnote in note:
                    hold = 1
                    if j == len(note)-1:
                        hold = 0
                    note_output.append( {
                    "note" : float(cnote),
                    "sustain": sustain,
                    "hold":hold,
                     **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo)
                     })
                    j +=1
                continue
            if octave:
                note += 7*octave
            print(float(note), 'note')
            if chord:
                  note_output.append({
            "note" : float(note),
            "sustain": sustain,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            "chord": chord[i%len(chord)]  }
            )
            else:
                note_output.append( {
            "note" : float(note),
            "sustain": sustain,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            
            }
            )
            i +=1 
        #print(note_output, "output")
        
        return note_output

    def argsToDict(self):
        flags = {"input": False, 'driver': False}
        results = {}
        print(sys.argv)
        for arg in sys.argv:
            if flags['input']:
                flags['input'] = False
                results['input'] = arg
                continue
            if flags['driver']:
               
                flags['driver'] = False
                results['driver'] = arg
                continue
            if arg =='--input' or arg=='-i':
                flags['input'] = True
                continue
            if arg=='--use-driver':
                flags['driver'] = True
                continue
            if arg =='--list-drivers' or arg == '-l':
                print( mido.get_output_names())
                exit()
        print(results)
        return results


if __name__ == '__main__':
    maml = MamlReader()
    maml.main()  