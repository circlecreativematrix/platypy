from ShowTime import ShowTime
from ruamel import yaml
import sys
from sys import exit
import mido
import mido.backends.rtmidi
import json
import time
import rtmidi
import uuid
from ConvertNote import ConvertNote
import copy
import re
import threading
from MidiHolder import MidiHolder
from urllib.parse import parse_qs
import math
class MamlReader():
    def __init__(self): 
        self.args = self.argsToDict()
        self.header = {}
        self.melodies = []
        self.melody_names = {}
        self.melody_original = {}
        self.songs = []
        self.prev_beat = "1.4"
        self.convert = ConvertNote()
        self.show = ShowTime(self.convert)
        self.melody_types = { "note_beats", 'beat_and_string',"beat_and_named" ,"beat_and_notes"}
        self.flags = {'staccatto': 'stac' , 'flags': 'fl', 'offset': 'off', 'multiply': 'mu', 'rest': 'rest',
        'beats': 'beats', 'notes': 'notes', 'chord': 'chord', 'up': 'up'}
        #self.main()

    def load_maml(self, loaded_yaml):
       
        try:
            self.header = loaded_yaml['header']
            self.convert.set_key_type(self.header['key_type'])
            self.convert.set_start_note(self.header['start_key'])
        except: 
            raise Exception("Check a validator to make sure your yaml is valid and has header, melody, songs")
        self.melodies = loaded_yaml['melody']
        for melody in self.melodies:
            name = melody['name']
            self.melody_original[name] = melody
            sustain = melody.get('sustain', None)
            chord = melody.get('chord', None)
            octave = int(melody.get("octave", 0))
            offset = melody.get('offset', [0])
            if melody.get('type') == "syscall":
                melody_out = [{"command":"sys_call", "value": melody['call']}]
                self.melody_names[name]= melody_out
            elif melody.get('type') == "beat_and_string":
                notes = list(map(float,[*melody['notes']]))
               
                melody_out = self.notes_beats_to_notes(notes, melody['beats'], self.header['tempo'],sustain, octave,  chord)
                
                self.melody_names[name]= melody_out
                
            elif melody.get('type') == "beat_and_named":
               
                melody_out = self.named_beats_to_notes(melody['named'], melody['beats'], self.header['tempo'],sustain,octave, chord)
                self.melody_names[name]= melody_out
            
            elif melody.get('type') == "beat_and_notes":
                
                melody_out = self.notes_beats_to_notes(melody['notes'], melody['beats'], self.header['tempo'],sustain,octave, chord)
                self.melody_names[name]= melody_out
        
            elif melody.get('type') == "note_beats":
              #notes_to_notes(self,                  note_beats,         tempo, sustain = 0 , octave = 0, chord = None, offset=[0],is_output_note_beat_obj = False):
                melody_out = self.notes_to_notes(melody['notes'], self.header['tempo'],sustain, octave, chord, offset, False)
                self.melody_names[name]= melody_out

            elif melody.get('type') == "note_offsets":
         
                melody_out = self.offsets_to_notes(melody['notes'], self.header['tempo'],sustain, octave, chord, offset, False)
                self.melody_names[name]= melody_out 
        
            elif melody.get('type') == "process_notes":
                melody_out = self.process_notes(melody['notes'], self.header['tempo'],sustain, octave, chord, offset)
                self.melody_names[name]= melody_out 
            elif melody.get('type') == "accuracte":
                melody_out = self.accurate_notes(melody['notes'], self.header['tempo'],sustain, octave, chord, offset)
                self.melody_names[name]= melody_out 
            else:
                #print('default!', name, melody['notes'])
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

   
    def register_song_flags(self, item):
        # find object with flags in it 
        note_output = []
        flag_out= {}
        flag_out['melody'] = []
            
        if item.get(self.flags.get('multiply')):
            flag_out['multiply'] = item.get(self.flags.get('multiply'),1)
        elif item.get('multiply'):
                flag_out['multiply'] = item.get(self.flags.get('multiply'))
        if item.get(self.flags.get('rest')):
            flag_out['rest'] = item.get(self.flags.get('rest'))
        elif item.get('_') or item.get('rest'):
            flag_out['rest'] = item.get(self.flags.get('rest'))
        if item.get(self.flags.get('notes')):
            flag_out['notes'] = item.get(self.flags.get('notes'))
        if item.get(self.flags.get('beats')):
            flag_out['beats'] =  item.get(self.flags.get('beats'))
        if item.get(self.flags.get('offset')):
            flag_out['offset'] =  item.get(self.flags.get('offset'))
        try:
            flag_out['melody'] = item.get('melodies', item['mel'])
        except:
            raise Exception("Must have a melody for:"+ item)
        return flag_out
        # append out strings
        # this only works with note_beats
    def get_replacement_notes_beats(self, str_names, header, offset=None):
       
        if not offset:
            offset = [0]
        if type(str_names) == type("string"):
            str_names = [str_names]
        melody = {'notes': [] , 'beats': []}
        for name in str_names:    
            melody_in = self.melody_original.get(name)
            if not melody_in:
                raise Exception("melody not found but in song: "+ name)
            melody['notes'] += melody_in['notes']
            get_notes_beats = True
       
        if melody.get('notes'): 
          
            #self, note_beats, tempo, sustain = 0 , octave = 0, chord = None, offset=[0],is_output_note_beat_obj = False):
            notes_to_notes =  self.notes_to_notes(melody['notes'],header['tempo'],melody.get('sustain', 0),melody.get('octave', 0 ), None, offset, get_notes_beats)
            if not notes_to_notes:
                raise Exception("notes_to_notes did not work for" + str_names)
            
            return notes_to_notes
        else: 
            raise Exception("melody not found in melody_original:" +  str_names)

    def handle_process_notes(self, melody_in, offset=[0]):
        i = 0
        for obj in melody_in:
            if obj['type'] != 'process_note':
                raise Exception("type is not process_notes but rather:"+obj['type'])
            obj['note'] += offset[i%len(offset)]
            i +=1
        return melody_in
    def add_offset_to_melody(self, str_names, header,offset):
        octave = 0
        #print(str_names, header, offset, 'oof')
        if not offset:
            offset = melody.get('offset', [0])
        if type(str_names) == type("string"):
            str_names = [str_names]
        melody = {'notes': [] }
        for name in str_names:    
            melody_in = self.melody_original.get(name)
            print('melody_in!', melody_in['type'])
            if melody_in['type'] == 'process_notes':
                print('process notes!')
                print(melody_in['notes'], 'notes')
                return self.handle_process_notes(melody_in['notes'], offset)
            else:
                melody['notes'] += melody_in['notes']
            octave = melody_in.get('octave', 0)
            get_notes_beats = True
        if melody.get('notes'): 
            #print(melody, 'mel')
            #self, note_beats, tempo, sustain = 0 , octave = 0, chord = None, offset=[0],is_output_note_beat_obj = False):
            
            note_beats =  self.notes_to_notes(melody['notes'],header['tempo'],melody.get('sustain', 0),melody.get('octave', octave ), None, offset, False)
            ## this gives offset instead of notes
            #notes_to_notes =  self.offsets_to_notes(melody['notes'],header['tempo'],melody.get('sustain', 0),melody.get('octave', octave ), None, offset, get_notes_beats)
            print("offset_to_notes_callxx!", note_beats)
            if not note_beats:
                raise Exception("notes_to_notes did not work for" + str(str_names))
            return note_beats
        else: 
            raise Exception("melody not found in melody_original:" +  str(str_names))

    def swap_process_notes(self, notes, melody, swap = {'notes'}):
        note_array = []
        melody_array =[]
        if type(notes) == type("string"):
            notes = [notes]
        if type(melody) == type("string"):
            melody = [melody]
        for name in notes:
            note_array += copy.deepcopy(self.melody_names[name])
        for name in melody:
            melody_array += copy.deepcopy(self.melody_names[name])
       

        if 'notes' in swap:     
            j = 0 
            for i  in range(0, len(melody_array)):
                print('i', i , 'j', j, j%len(note_array))
                melody_array[i]['note'] = note_array[j%len(note_array)]['note']
                j+=1
            
        if 'beats' in swap:     
            for i  in range(0, len(melody_array)):
                melody_array[i]['dur'] = note_array[i%len(note_array)]['dur']

        print(melody_array,'melodyarr')
        return melody_array
    def hold_and_offset_tick_handle_for_songs(self,note, channel, ts_hold):
        previous_ts =  note.get('ts', 0)
        midi_type = note.get('midi_type',None)
        ts_offset = note.get('ts_offset',None)
        hold = note.get('ts_hold',None)
        if ts_offset:
            ts_hold['ts_sum'] += ts_offset
            ts_hold['value'] = ts_hold['ts_sum']
            return None
        if hold:
            ts_hold['count'] = (int(hold)-1)*2
            ts_hold['value'] = ts_hold['ts_sum']
            ts_hold['is_dirty'] = True
            ts_hold['value'] -= note.get('dur',0)/1000 
            return None
        note['ch'] = channel
        if note['type'] in { "note_beats",'note_string', 'beat_and_string',"beat_and_named" ,"beat_and_notes"}:
            if ts_hold['count'] > 0 :
                print('in on')
                
                note['ts'] = ts_hold['value'] 
                ts_hold['count'] -= 1
            else:
                note['ts'] = ts_hold['ts_sum'] 
                ts_hold['ts_sum'] += note.get('dur',0)/1000 
        elif note['type'] == "accurate":
            ts_hold['ts_sum'] += previous_ts
            note['ts'] = ts_hold['ts_sum']
            
        if not midi_type:
            note['midi_type'] = 'note_on'
            note_off = copy.deepcopy(note)
            note_off['midi_type'] = 'note_off'
            if ts_hold['count'] > 0 :
                print('in off')
                note['ts'] = ts_hold['value'] #+note.get('dur',0)/1000 
                ts_hold['count'] -= 1
            else:
                if ts_hold['is_dirty']:
                    print('isdirty')
                    ts_hold['ts_sum'] += note.get('dur',0)/1000 
                    ts_hold['is_dirty'] = False
                    ts_hold['count'] = 0 
                    ts_hold['value'] = ts_hold['ts_sum']
                note_off['ts'] = ts_hold['ts_sum']
        return [note, note_off]

    def handle_songs(self):
        song_out = []
        ts_sum = 0 
        ts_hold = {"count": 0, "value": ts_sum, "is_dirty": False, 'ts_sum':0}
        i = 0 
        for song in self.songs:
           
            song_data = {}
            song_data['header'] = self.header
            song_data['ch']= song.get('channel', 1)
            song_data['commands'] = []
            song_data['name'] = song.get('name', "TRACK_"+str(song_data['ch']))
            if song.get('type') == "split_string":
                song['song'] = [*song['song']]
            
            song_in = song.get('song', None)
            
            if song_in:  
                #print(i, 'song_number')
                for melody in song_in:
                    note_output = []
                    rest_all = False
                    if type(melody) == type({}):
                        is_filled = False
                        flags = self.register_song_flags(melody)
                        if flags.get('rest') :
                            rest_all = True 
                        if flags.get('offset'):
                            offset = flags.get('offset')
                            note_output += self.add_offset_to_melody(flags.get('melody', None),self.header, offset) 
                            #print('note_output', note_output, "output")
                            is_filled = True
                        if flags.get('notes'):
                            
                            notes = flags.get('notes')
                            # if type(notes) == type([]):
                            #     print(notes[0])
                            #     #original = self.melody_original[notes[0]]
                            #     #if original['type'] == 'process_notes':
                            #     note_output += self.swap_process_notes(notes, flags.get('melody', None), {'notes'})
                            #     if note_output:
                            #         is_filled = True
                                #print('array!')
                                # note = notes[0] 
                                # if type(note) == type("string"):
                                  
                                #     sustain = 0 
                                #     octave = 0 
                                #     chord= None
                                #     note_beat_obj= self.replace_notes_beats( notes, melody, {'notes'})
                                #     note_output += self.notes_beats_to_notes(note_beat_obj['notes'], note_beat_obj['beats'], self.header['tempo'],sustain, octave,  chord)
                                #     print(note_output, 'output2!')
                        
                            note_output += self.swap_process_notes(notes, flags.get('melody', None), {'notes'})
                            if note_output:
                                is_filled = True
                                # print('hit_string2!')
                                # note_output += self.replace_notes_beats( notes, flags.get('melody', None), {'notes'})
                                # print(note_output, 'output!')
                                # is_filled = True
                        
                        if flags.get('beats'):
                            beats = flags.get('beats')
                            if type(beats) == type([]):
                                print('beats', beats)
                                note_output += self.swap_process_notes(beats, flags.get('melody', None), {'beats'})
                                if note_output:
                                    is_filled = True
                                  
                            #     beat = beats[0] 
                            #     if type(beat) == type("string"):
                            #         note_output += self.replace_notes_beats( beats, flags.get('melody', None), {'beats'})
                                 
                            # elif type(beats) == type("string"):
                            #     note_output += self.replace_notes_beats( beats, flags.get('melody', None), {'beats'})
                            #     is_filled = True
   
                        if not is_filled: 
                            note_output += self.handle_multiply( flags['melody'], flags.get('multiply',1))
                        melody = flags.get('melody', None)
                    elif type(melody == type("string")):
                        
                        if melody[0] == "_" :
                            melody = melody[1:]
                            rest_all= True
                        finder = self.melody_names.get(melody)
                        if finder:
                            note_output += copy.deepcopy(finder)
                   
                    for note in note_output:
                        # todo, put all of this in a handle_note_output_for_song 
                     ####
                        if rest_all:
                            #print('rest_all!', note)
                            note['rest'] = True
                            note['midi_note'] = -1 # this needs adjusting - new accurate way doesn't account for this
                        channel = song.get('channel', note.get('ch', 1))
                        result = self.hold_and_offset_tick_handle_for_songs(note,channel, ts_hold)
                        if result == None:
                            continue
                        [note_off, note_on] = result
                        song_data['commands'].append(note_on)
                        song_data['commands'].append(note_off)
                        note['name'] = melody
                        
                        song_data['commands'].append(copy.deepcopy(note))
                song_out.append(copy.deepcopy(song_data))
                rest_all = False
            i+=1
        def timeseconds(e):
            return e['ts'] 
        for song in song_out:
            song['commands'].sort(key=timeseconds)   
        print(song_out[0]['commands'],'sout')
        return song_out

    def replace_notes_beats(self,replacement_melody_names, base_melody_names, set_return={'notes', 'beats'}):
        note_beat_obj = {'notes': [], 'beats': []}
        if type(replacement_melody_names) == type('string'):
            replacement_melody_names = [replacement_melody_names]
        if not replacement_melody_names:
            raise Exception("replace note beats: need {notes|beats : string}")
      

        replacement_notes_beats  = self.get_replacement_notes_beats(replacement_melody_names, self.header)
        
        # combine all notes and beats together
        for melody_name in base_melody_names:
            note_beat_obj_in = self.get_replacement_notes_beats(melody_name, self.header)
            note_beat_obj['beats'] += note_beat_obj_in['beats']
            note_beat_obj['notes'] += note_beat_obj_in['notes']
        # replace 
   
        if 'notes' in set_return:
            for i in range(0, len(note_beat_obj['notes'])):
                note_beat_obj['notes'][i] = replacement_notes_beats['notes'][i %len(replacement_notes_beats['notes']) ]
        if 'beats' in set_return:   
            for i in range(0, len(note_beat_obj['beats'])):
                note_beat_obj['beats'][i] = replacement_notes_beats['beats'][i %len(replacement_notes_beats['beats']) ]
        return note_beat_obj   
    

    def main(self):
        use_midi_file = False
        if self.args.get('midi'):
            use_midi_file = True
        yaml_path= self.args.get('input')
        loaded_yaml = None
        if yaml_path:
            loaded_yaml = self.show.use_file(yaml_path)
            self.load_maml(loaded_yaml)
        
            note_datas= self.handle_songs()
            print(note_datas, 'data')
            port_name_defined = self.args.get('driver', None) #None "IAC_DRIVER b1"
            #output_port = mido.get_output_names
            #print('using', name, note_datas, 'note datas')
            port = None
            if port_name_defined:
                port = mido.open_output(port_name_defined)
            i =  0
       
            wait_to_complete = []
         
            if use_midi_file:
                song_count = len(note_datas)
                self.show.midi = MidiHolder(song_count, self.header['tempo'] )
                
                for song in note_datas:
                    track = i
                    print('made track', track)
                    track_name = "track_"+str(i) 
                   
                    self.show.midi.add_name( song.get('name', track_name), i, 0)
                    threader = threading.Thread(target=self.show.thread_on, args=(None, song,track))
                    wait_to_complete.append(threader)
                    threader.start()
                    i +=1 
                    for thread in wait_to_complete:
                        thread.join()
                print('saved to:',self.args.get('midi') )
                self.show.midi.save(self.args.get('midi'))
                wait_to_complete = []
            if port_name_defined:
                for song in note_datas:       
                    threader = threading.Thread(target=self.show.thread_on, args=(port, song, None))
                    threader.start()
                    wait_to_complete.append(threader)

            if use_midi_file and port_name_defined:
                for thread in wait_to_complete:
                        thread.join()
                #self.show.midi.save(self.args.get('midi'))
                print('saved song at beginning to:',self.args.get('midi') )


    # def handle_chord(self,note_beat, tempo= None, octave = 0,offset=0,is_output_note_beat_obj= False, type_in = 'stuff'):
    #     if not tempo : 
    #        tempo =  self.header['tempo']
    #     # take array [1,"3","2:44", ]
    #     note_output =[]
    #     chord_group_name = str(uuid.uuid4())
    #     if type(note_beat) != type([]):
    #         raise Exception("chord is not in an list")
    #     for note in note_beat:
    #         noter = {}
    #         #print(type(note), "typer should be string or num" )
    #         if type(note) == type("string"):
    #            noter = self.note_beat_split(note)
            
    #         # if number :
    #         elif type(note) == type(999):
    #             noter = self.note_beat_split(str(note))
    #         else:
    #             raise Exception("Could not find notebeat:"+ str(note) + ":" + str(type(note)))
    #         if not noter:
    #             continue
    #         ##print('note', noter['note'], octave, 'octave!', offset, 'offset')
    #         if is_output_note_beat_obj:
    #             return {  'notes': noter['note']+octave*7+offset, 'beats': noter['beat'], "chord_group": chord_group_name}
    #         note_output.append({
    #             "note": noter['note']+octave*7+offset,
    #             **self.show.convert_beat_to_dur_single(noter['beat'], tempo),
    #             "hold": 1,
    #             "type": type_in,
    #             "chord_group": chord_group_name,
    #              **noter['flags']
    #             }
    #             )
            
    #     return note_output
    #     # if string: 
    #         # "2", or "1:1.4" or 1:1.4:_ (previous flags)

    def handle_note_flags(self,flag_str):
        key = self.flags['flags']
        result = {}
        flags = parse_qs(flag_str)
        if flags.get(key, None):
            for flag in flags.get(key):
                if flag == 'st' or flag == 'staccatto':
                     result[self.flags['staccatto']] = 1
        if flags.get(self.flags['offset'], None) or flags.get("offset",None) :
            result[self.flags['offset']] = int(flags[self.flags['offset']][0]) # zero index of list because its pulling off of url-params-parse
        if flags.get(self.flags['chord'], None) or flags.get("chord",None) :
            result[self.flags['chord']] = int(flags[self.flags['chord']][0])
        if flags.get(self.flags['up'], None) or flags.get("up",None) :
            result[self.flags['up']] = int(flags[self.flags['up']][0])
                   
        return result

    def note_beat_split(self, note_beat):

        if note_beat.strip() == '':
            return None
        note_beat = note_beat.strip()
        noter = note_beat.split(":")
        length = len(noter)
        note = None
        beat = None
        flags = None
        prefix = None
        if note_beat[0] =='%' or note_beat[0] =='@':
            prefix = note_beat[0]
            return {'note': None, 'beat': None, 'flags': None or {}, 'prefix': prefix} 
        if length == 1:
            note = float(noter[0])
            beat = self.prev_beat

        elif length == 2: 
            note = float(noter[0])
            beat = str(noter[1])
            self.prev_beat = beat
        elif length == 3: 
            note = float(noter[0])
            if noter[1] == '':
                 beat = self.prev_beat
            else:
                beat = str(noter[1])
            flags= self.handle_note_flags(str(noter[2]))
        else: 
            pass
        return {'note': note, 'beat': beat, 'flags': flags or {}, 'prefix': prefix} 
    def handle_staccatto(self,noter, tempo= None, octave=0,offset=0, half_steps= 0,is_output_note_beat_obj= False):
        if not tempo:
            tempo = self.header['tempo']
        note_output = []
        beat = round(float(float(noter['beat'])-1.0)*2.0+1.0, 4)
        if is_output_note_beat_obj:
            note_beat_obj = {'notes': [], 'beats': []}
            
            note_beat_obj['notes'].append(noter['note']+octave*7+offset)
            note_beat_obj['beats'].append(beat)

            note_beat_obj['notes'].append(noter['note'])
            note_beat_obj['beats'].append(-beat)
            return note_beat_obj
        else:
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
       
        return note_output

    def add_note(self, noter,tempo = None, octave = 0, offset = 0 , chord_group = None, is_output_note_beat_obj= False, type_in = 'stuff'):
        if not tempo : 
           tempo =  self.header['tempo']
     
        up = noter.get('flags',{}).get('up', None) 
        chord = noter.get('flags',{}).get('chord', None)
        # if is_output_note_beat_obj:
        #     note_beat_obj = {'notes': [], 'beats': []}
            
        #     note_beat_obj['notes'].append(noter['note']+octave*7+offset)
        #     note_beat_obj['beats'].append(noter['beat'])
        #     ##print('noteadd', note_beat_obj)
        #     return note_beat_obj
        # else:    
        note_output = []
        print(noter, 'notcall')
        note_output.append({
            
            "note": float(noter['note'])+octave*7+offset,
            **self.show.convert_beat_to_dur_single(noter['beat'], tempo),
            **noter['flags'],
            'type': type_in
            }
            )
        return note_output
    def handle_note_string(self,notes, tempo = None, octave=0, offset = 0, is_output_note_beat_obj=False, type_in='stuff'):
        type_in = 'note_string'
        if not tempo : 
           tempo =  self.header['tempo']
        # take string "1:1.4:flags=pizzacato" or "1" or "1:1.4" or 1:1.4:_
        note_output = []
        note_beat_obj = {}
        # if is_output_note_beat_obj:
        #     note_beat_obj = {'notes': [], 'beats': []}
        
        note_beats = re.split('\s+', notes)
        for note_beat in note_beats:
            noter  = self.note_beat_split(note_beat)
           
            if not noter:
                continue
            if noter.get('prefix'):
                pre =  noter.get('prefix')
                note_beat = note_beat[1:]
                if pre == '@':
                    note_output.append({
                    'ts_offset': self.show.convert_beat_to_dur_number(note_beat, tempo), # todo, convert everything to this from convert_beat_to_dur
                    'type': type_in
                    }
                    )
                if pre == '%':
                    note_output.append({
                    'ts_hold': int(note_beat), # hold however many notes past this one to make a chord
                    'type': 'hold'+ type_in
                    }
                    )
                continue 
            flags = noter.get('flags', {}) 
            # #chord = flags.get("chord", None)
            # if is_output_note_beat_obj:
                
            #     if flags and flags.get(self.flags['staccatto'],None):
            #         note_beat_obj_in = self.handle_staccatto(noter,None, octave, offset,is_output_note_beat_obj=True, type_in = type_in )
            #         note_beat_obj['beats'] += note_beat_obj_in['beats']
            #         note_beat_obj['notes'] += note_beat_obj_in['notes']

            #     if flags and flags.get(self.flags['offset'],None):
            #         flag_offset = flags.get(self.flags['offset'],0)
            #         note_beat_obj_in = self.add_note(noter,None, octave,offset+flag_offset,None, is_output_note_beat_obj=True, type_in = type_in )
            #         note_beat_obj['beats'] += note_beat_obj_in['beats']
            #         note_beat_obj['notes'] += note_beat_obj_in['notes']
            #     else: 
            #         note_beat_obj_in =  self.add_note(noter,None, octave,offset,None, is_output_note_beat_obj= True, type_in = type_in)
            #         note_beat_obj['beats'] += note_beat_obj_in['beats']
            #         note_beat_obj['notes'] += note_beat_obj_in['notes']
            # else:
               
            if flags and flags.get(self.flags['offset'],None): 
                flag_offset = flags.get(self.flags['offset'],0)
                note_output += self.add_note(noter,None, octave,offset+flag_offset,None, False, type_in )

            # if flags and flags.get(self.flags['chord'],None):
            #     # chord_index= flags.get(self.flags['chord'],0)
            #     note_output = self.show.chord_maker(noter, None)
            if flags and flags.get(self.flags['staccatto'],None):
                note_output += self.handle_staccatto(noter,None, octave, offset,None,False, type_in)
                
            else: 
                #self, noter,tempo = None, octave = 0, offset = 0,half_steps= 0 , chord_group = None, is_output_note_beat_obj= False):
                note_output += self.add_note(noter,None, octave,offset,None, False, type_in)
        
        if is_output_note_beat_obj:
            return note_beat_obj
        return note_output
# self.handle_number(note_beat,tempo,octave,offset[i%len_offset],is_output_note_beat_obj)
    def handle_number(self,note_beat,octave=0,offset=0, is_output_note_beat_obj= False):
                                    #self,notes, tempo = None, octave=0, offset = 0, is_output_note_beat_obj=False
         return self.handle_note_string(str(note_beat),None, octave,offset,is_output_note_beat_obj)

    def split_note_and_beats_from_note_beats(self, notes):
        pass
    
    def calculate_offsets_note(self,note, current_note,octave):
            
        # [1,1,+1]
        
            if type(note) == type([]):
            #     result_notes = []
            #     for note_chord in note:
            #         if type(note) == type("string"):
            #             result_notes.append( float(note_chord) + current_note)
            #             pass
            #         else:
            #             # assume float 
            #            result_notes.append( float(note_chord) + current_note)
                return note ,current_note*octave
                
            elif type(note) == type("string"):
                if note[0] == "!":
                    current_note = note[1:]*octave
                    return note[1:], float(current_note.split(':')[0])
                # if note[0] == "&":
                #    self.show.convert.set_start_note(note[1:])
                #    return None
                split = note.split(":")
                number =  float(split[0]) + current_note
                if len(split) == 1:
                    return str(number), number
                if len(split) == 2:
                  return str(number) + ":"+split[1], number
                if len(split) == 3:
                  return str(number) + ":"+split[1] + ":"+split[2], number
            elif type(note) == type(0):
                 #print('notes!',note, current_note)
                 return note+current_note, (note+current_note)
            else: 
                #type(note) == type(0.0) float
                #print(type(note), 'type unknow?')
                return note+current_note, (note+current_note)*octave

    def offsets_to_notes(self, note_offsets, tempo, sustain = 0 , octave = 0, chord = None, offset=[0],is_output_note_beat_obj = False):
        print('hit offset_to_notes!!!')
        type_in = 'offsets_to_notes'
        note_output = []
        if not tempo: 
            tempo = self.header['tempo']
        if not offset:
            offset = [0]
        len_offset = len(offset)
            
        if chord and type(chord) == type(4):
            chord = [chord] # if number, make array with that number
        i = 0
        current_note = -1*octave # this is so I can get it from note_beat
        
        for note_offset in note_offsets:
            
            offset_calc = self.calculate_offsets_note(note_offset, current_note, octave)
            
            if not offset_calc:
                continue
            [note_beat, current] = offset_calc
            current_note = current
            #print(current_note, 'current with octave')
            #print(current_note, 'curnote')
            if type(note_beat) == type([]):
                pass
                #note_output += self.handle_chord(note_beat,tempo,octave, offset[i%len_offset],False, type_in)
            elif type(note_beat) == type("string"):
                note_output += self.handle_note_string(note_beat,tempo,octave,offset[i%len_offset],False, type_in)
            elif type(note_beat) == type(0.0) or type(note_beat) == type(0):
                note_output += self.handle_note_string(str(note_beat),tempo,octave,offset[i%len_offset],False, type_in)
                #print('currentss', current_note)
            i+=1
            #print('out')
        return note_output

    def notes_to_notes(self, note_beats, tempo, sustain = 0 , octave = 0, chord = None, offset=[0],is_output_note_beat_obj = False):
        note_output = []
        type_in = "note_to_notes"
        if not tempo: 
            tempo = self.header['tempo']
        if not offset:
            offset = [0]
        len_offset = len(offset)
            
        if chord and type(chord) == type(4):
            chord = [chord] # if number, make array with that number
        i = 0 
        note_beat_obj = {'notes': [], 'beats': []}
        for note_beat in note_beats:
            if is_output_note_beat_obj:
                
                if type(note_beat) == type([]):
                    note_beat_obj_in = self.handle_chord(note_beat,tempo,octave, offset[i%len_offset],is_output_note_beat_obj, type_in)
                    note_beat_obj['beats'] += note_beat_obj_in['beats']
                    note_beat_obj['notes'] += note_beat_obj_in['notes']
                elif type(note_beat) == type("string"):
                    note_beat_obj_in = self.handle_note_string(note_beat,tempo,octave,offset[i%len_offset],is_output_note_beat_obj, type_in)
                    note_beat_obj['beats'] += note_beat_obj_in['beats']
                    note_beat_obj['notes'] += note_beat_obj_in['notes']
                elif type(note_beat) == type(0.0) or type(note_beat) == type(0):
                    note_beat_obj_in = self.handle_note_string(str(note_beat),tempo,octave,offset[i%len_offset],is_output_note_beat_obj,type_in)
                    note_beat_obj['beats'] += note_beat_obj_in['beats']
                    note_beat_obj['notes'] += note_beat_obj_in['notes']
            else:
                if type(note_beat) == type([]):
                    note_output += self.handle_chord(note_beat,tempo,octave, offset[i%len_offset],False, type_in)
                    
                elif type(note_beat) == type("string"):
                    note_output += self.handle_note_string(note_beat,tempo,octave,offset[i%len_offset],False, type_in)
                elif type(note_beat) == type(0.0) or type(note_beat) == type(0):
                    note_output += self.handle_note_string(str(note_beat),tempo,octave,offset[i%len_offset],False, type_in)
            i +=1 
        
  
        if is_output_note_beat_obj:
            return note_beat_obj
     
                # this only works with note_beat obj
        return note_output


    def process_notes(self, note_object_array, tempo, sustain = 0 , octave = 0, chord = None, offset=[0]):
        note_output = []
    
        if not tempo: 
            tempo = self.header['tempo']
        if not offset:
            offset = [0]
        len_offset = len(offset)
            
        if chord and type(chord) == type(4):
            chord = [chord] # if number, make array with that number
        i = 0 
        for note_obj in note_object_array:
            note = note_obj.get('note')
            note_obj['type'] = 'process_note'
            note_obj['note'] = note +octave*7 + offset[i %len_offset]   
            note_output.append(note_obj)   
            i +=1
        return note_output

    def accurate_notes(self, note_object_array, tempo, sustain = 0 , octave = 0, chord = None, offset=[0]):
        note_output = []
    
        if not tempo: 
            tempo = self.header['tempo']
        if not offset:
            offset = [0]
        len_offset = len(offset)
            
        if chord and type(chord) == type(4):
            chord = [chord] # if number, make array with that number
        i = 0 
        for note_obj in note_object_array:
            note = note_obj.get('note')
            note_obj['type'] = 'accurate'
            note_obj['note'] = note +octave*7 + offset[i %len_offset]   
            note_output.append(note_obj)   
            i +=1
        return note_output

    def named_beats_to_notes(self, named_notes, beats, tempo, sustain = 0 , octave = None, chord = None):
        note_output = []
        #convert = ConvertNote()
        if not tempo: 
            tempo = self.header['tempo']
        if chord and type(chord) == type(4):
            chord = [chord]
        #"chord": chord[i%len(chord)] 
        i = 0 
    
        
        for note in named_notes:
            print('named,notes',  self.convert.midi_note[note])
            if octave: 
                if len(note) == 2:
                     note = note[0] + str(int(note[1])+octave)
                elif len(note) == 3:
                    note = note[0] + str(int(note[1])+octave) + note[2]
            if chord:
                  note_output.append({
            "type":'named_beats_to_notes',
            "midi_note" : self.convert.midi_note[note],
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            "chord": chord[i%len(chord)] ,
            "sustain": sustain }
            )
            else:
                note_output.append( {
            "type":'named_beats_to_notes',
            "midi_note" : self.convert.midi_note[note],
            "sustain": sustain,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            
            }
            )
            i +=1 
       
        
        return note_output
    # def note_to_chord_notes(self, note):
    #     chord_group_name = str(uuid.uuid4())
    #     for i in chord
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
                chord_group_name = str(uuid.uuid4())
                for cnote in note:
                    hold = 1
                    if j == len(note)-1:
                        hold = 0
                    note_output.append( {
                    "type": "notes_beats_to_notes",
                    "note" : float(cnote),
                    "sustain": sustain,
                    "hold":hold,
                    "chord_group": chord_group_name,
                     **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo)
                     })
                    j +=1
                i +=1
                continue
            if octave:
                note += 7*octave
           
            if chord:
                  note_output.append({
            "type": "notes_beats_to_notes",
            "note" : float(note),
            "sustain": sustain,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            "chord": chord[i%len(chord)]  }
            )
            else:
                note_output.append( {
            "type": "notes_beats_to_notes",
            "note" : float(note),
            "sustain": sustain,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            
            }
            )
            i +=1 
      
        
        return note_output

    def argsToDict(self):
        flags = {"input": False, 'driver': False, 'midi': False}
        results = {}
        #print(sys.argv)
        for arg in sys.argv:
            if flags['input']:
                flags['input'] = False
                results['input'] = arg
                continue
            if flags['midi']:
                flags['midi'] = False
                results['midi'] = arg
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
                #mido.set_backend('mido.backends.rtmidi')
                print( mido.get_output_names())
                exit()
            if arg=='--output':
                flags['midi'] = True
                continue
                
        ##print(results)
        return results


if __name__ == '__main__':
    maml = MamlReader()
    maml.main()  