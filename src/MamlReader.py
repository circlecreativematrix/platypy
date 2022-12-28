from ShowTime import ShowTime
import yaml
import sys
import mido
import json
from ConvertNote import ConvertNote
import copy
import re
from urllib.parse import parse_qs
import math
class MamlReader():
    def __init__(self):
        self.args = self.argsToDict()
        self.header = {}
        self.melodies = []
        self.melody_names = {}
        self.songs = []
        self.prev_beat = 1.4
        self.show = ShowTime()
        self.flags = {'staccatto': 'stac' , 'flags': 'fl', 'offset': 'of', 'multiply': 'mu', 'rest': 're'}
        #self.main()

    def load_maml(self, loaded_yaml):
        print(loaded_yaml)
        try:
            self.header = loaded_yaml['header']
        except: 
            raise Exception("Check a validator to make sure your yaml is valid and has header, melody, songs")
        self.melodies = loaded_yaml['melody']
        for melody in self.melodies:
            name = melody['name']
            sustain = melody.get('sustain', None)
            octave = int(melody.get("octave", 0))
            offset = melody.get('offset', [0])
            if melody.get('type') == "syscall":
                melody_out = [{"command":"sys_call", "value": melody['call']}]
                self.melody_names[name]= melody_out
            elif melody.get('type') == "beat_and_string":
                notes = list(map(float,[*melody['notes']]))
               
                melody_out = self.notes_beats_to_notes(notes, melody['beats'], self.header['tempo'],sustain, octave,  None)
                
                self.melody_names[name]= melody_out
                
            elif melody.get('type') == "beat_and_named":
               
                melody_out = self.named_beats_to_notes(melody['named'], melody['beats'], self.header['tempo'],sustain,octave, None)
                self.melody_names[name]= melody_out
            
            elif melody.get('type') == "beat_and_notes":
                
                melody_out = self.notes_beats_to_notes(melody['notes'], melody['beats'], self.header['tempo'],sustain,octave, None)
                self.melody_names[name]= melody_out
        
            elif melody.get('type') == "note_beats":
              
                melody_out = self.notes_to_notes(melody['notes'], self.header['tempo'],sustain,octave, None, offset)
                self.melody_names[name]= melody_out
            else:
                self.melody_names[name]= melody['notes']
        self.songs = loaded_yaml['songs']

    def handle_multiply(self, string_melodies , multiply= 1):
        result_output = []
        note_output = []
        for i in range(0, multiply):
            result_output += string_melodies
        # put notes in 
        for melody in result_output:
            finder = self.melody_names.get(melody)
            if finder:
                found_copy = copy.deepcopy(finder)
               
                note_output += found_copy
        return note_output

    def handle_melody_flags(self, melody):
        # find object with flags in it 
        multiply = 1
        rest = False
        strings = []
        note_output = []
        for item in melody:
            if type(item) == type({}):
                if item.get(self.flags.get('multiply')):
                    multiply = item.get(self.flags.get('multiply'))
                elif item.get('multiply'):
                    multiply = item.get(self.flags.get('multiply'))
                if item.get(self.flags.get('rest')):
                    rest = item.get(self.flags.get('rest'))
                elif item.get('_') or item.get('rest'):
                    rest = item.get(self.flags.get('multiply'))
            if type(item) == type("string"):
                strings.append(item)
        
        if multiply: 
            note_output += self.handle_multiply( strings, multiply )


        return note_output
        # append out strings
    def handle_songs(self):
        song_out = []
        i = 0 
        for song in self.songs:
           
            song_data = {}
            song_data['header'] = self.header
            song_data['ch']= song.get('channel', 1)
            song_data['commands'] = []
            if song.get('type') == "split_string":
                song['song'] = [*song['song']]
            note_output = []
            for key, val in song.items():
                if key == 'song':
                    for melody in val:
                        rest_all = False
                        if type(melody) == type([]):
                            note_output = self.handle_melody_flags(melody)
                            for note in note_output:
                                note['name'] = melody
                                note['ch'] = song.get('channel', note.get('ch', 1))
                                song_data['commands'].append(note)
                            continue
                        if melody[0] == "_":
                            melody = melody[1:]
                            rest_all= True
                          
                        finder = self.melody_names.get(melody)
                       
                        if finder:
                            found_copy = copy.deepcopy(finder)
                            for note in found_copy:
                                if rest_all:
                                  
                                    note['midi_note'] = -1
                                    #note['dur'] = note.get('dur') * -1
                                note['name'] = melody
                                note['ch'] = song.get('channel', note.get('ch', 1))
                                song_data['commands'].append(note)
            song_out.append(copy.deepcopy(song_data))
            i+=1
      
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
            print('using', name, note_datas, 'note datas')
            port = mido.open_output(name)

            for song in note_datas:
                results.append(self.show.thread_on(port, song))
                self.show.start()

    def handle_chord(self,note_beat, tempo= None, octave = 0,offset=0):
        if not tempo : 
           tempo =  self.header['tempo']
        # take array [1,"3","2:44", ]
        note_output =[]
        if type(note_beat) != type([]):
            raise Exception("chord is not in an list")
        for note in note_beat:
            noter = {}
            print(type(note), "typer should be string or num" )
            if type(note) == type("string"):
               noter = self.note_beat_split(note)

            # if number :
            elif type(note) == type(999):
                noter = self.note_beat_split(str(note))
            else:
                raise Exception("Could not find notebeat:"+ note + ":" + str(type(note)))
            print('note', noter['note'], octave, 'octave!', offset, 'offset')
            note_output.append({
                "note": noter['note']+octave*7+offset,
                **self.show.convert_beat_to_dur_single(noter['beat'], tempo),
                "hold": 1,
                 **noter['flags']
                }
                )
            
        return note_output
        # if string: 
            # "2", or "1:1.4" or 1:1.4:_ (previous flags)

    def handle_flags(self,flag_str):
        key = self.flags['flags']
        result = {}
        flags = parse_qs(flag_str)
        if flags.get(key, None):
            for flag in flags.get(key):
                if flag == 'st' or flag == 'staccatto':
                     result[self.flags['staccatto']] = 1
        if flags.get(self.flags['offset'], None) or flags.get("offset",None) :
            result[self.flags['offset']] = int(flags[self.flags['offset']][0])
                   
        return result

    def note_beat_split(self, note_beat):
        noter = note_beat.split(":")
        length = len(noter)
        note = None
        beat = None
        flags = None
        if length == 1:
            note = float(noter[0])
            beat = self.prev_beat

        elif length == 2: 
            note = float(noter[0])
            beat = float(noter[1])
            self.prev_beat = beat
        elif length == 3: 
            note = float(noter[0])
            if noter[1] == '':
                 beat = self.prev_beat
            else:
                beat = float(noter[1])
            flags= self.handle_flags(str(noter[2]))
        else: 
            pass
        return {'note': note, 'beat': beat, 'flags': flags or {}} 
    def handle_staccatto(self,noter, tempo= None, octave=0,offset=0):
        if not tempo:
            tempo = self.header['tempo']
        note_output = []
        beat = round(float(noter['beat']-1.0)*2.0+1.0, 4)
        note_output.append({
            "note": noter['note']+octave*7+offset,
             **self.show.convert_beat_to_dur_single(beat, tempo),
            }
            )
        note_output.append({
            "note": noter['note'], # this is going to be rest, not will not matter
             **self.show.convert_beat_to_dur_single(-beat, tempo),
             }
               )
        print(note_output, 'note_output', noter, 'noter', 'beat')
        return note_output

    def add_note(self, noter,tempo = None, octave = 0, offset = 0):
        if not tempo : 
           tempo =  self.header['tempo']
        note_output = []
        note_output.append({
            "note": noter['note']+octave*7+offset,
            **self.show.convert_beat_to_dur_single(noter['beat'], tempo),
            **noter['flags']
            }
            )
        return note_output
    def handle_note_string(self,notes, tempo = None, octave=0, offset = 0):
        if not tempo : 
           tempo =  self.header['tempo']
        # take string "1:1.4:flags=pizzacato" or "1" or "1:1.4" or 1:1.4:_
        note_output = []

        note_beats = re.split('\s+', notes)
        for note_beat in note_beats:
            noter  = self.note_beat_split(note_beat) 
            flags = noter.get('flags', None) 
            if flags and flags.get(self.flags['staccatto'],None): 
                note_output += self.handle_staccatto(noter,None, octave, offset)
            if flags and flags.get(self.flags['offset'],None): 
                flag_offset = flags.get(self.flags['offset'],0)
                note_output += self.add_note(noter,None, octave,offset+flag_offset)
            else: 
                note_output += self.add_note(noter,None, octave,offset)
        return note_output

    def handle_number(self,note_beat,octave=0,offset=0):
         return self.handle_note_string(str(note_beat),None, octave,offset)


    def notes_to_notes(self, note_beats, tempo, sustain = 0 , octave = 0, chord = None, offset=[]):
        note_output = []
        convert = ConvertNote()
        if not tempo: 
            tempo = self.header['tempo']
        len_offset = len(offset)
        if  len_offset == 0 : 
            offset = [0]
        if chord and type(chord) == type(4):
            chord = [chord] # if number, make array with that number
        i = 0 
        for note_beat in note_beats:
            if type(note_beat) == type([]):
                note_output += self.handle_chord(note_beat,tempo, octave, offset[i%len_offset])
                
            elif type(note_beat) == type("string"):
                note_output += self.handle_note_string(note_beat,tempo, octave,offset[i%len_offset])
            elif type(note_beat) == type(0):
                note_output += self.handle_number(note_beat,tempo, octave,offset[i%len_offset])

            # if chord:
            #       note_output.append({
            #  "note": note,
            # **self.show.convert_beat_to_dur_single(beat, tempo),
            # "chord": chord[i%len(chord)] ,
            # "sustain": sustain }
            # )
            # else:
            #     note_output.append( {
            # 'note': note,
            # "sustain": sustain,
            # **self.show.convert_beat_to_dur_single(beat, tempo),
            
            # }
            # )
            i +=1 
       
        
        return note_output


    def named_beats_to_notes(self, named_notes, beats, tempo, sustain = 0 , octave = None, chord = None):
        note_output = []
        convert = ConvertNote()
        if not tempo: 
            tempo = self.header['tempo']
        if chord and type(chord) == type(4):
            chord = [chord]
        #"chord": chord[i%len(chord)] 
        i = 0 
    
        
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
       
        
        return note_output

    def notes_beats_to_notes(self, notes, beats, tempo, sustain = 0 , octave = None, chord = None):
        note_output = []
        if not tempo: 
            tempo = self.header['tempo']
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
                i +=1
                continue
            if octave:
                note += 7*octave
           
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
        #print(results)
        return results


if __name__ == '__main__':
    maml = MamlReader()
    maml.main()  