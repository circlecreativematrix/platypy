import mido 
import signal
import sys
import json
import yaml
import time
from ConvertNote import ConvertNote
class Recorder: 
    def __init__(self):
        self.data= []
        self.path = "./recorded.json"
        signal.signal(signal.SIGINT, self.handler)
    def handler(self,one,two ):
        print('hit handler', self.path, 'path')
        self.write_file(self.path, json.dumps({'rec':self.data}))
        return
    def write_file(self,path, data):
        f = open(path, "w+")
        f.write(data)
        f.close()

    def main(self, name='IAC_DRIVER b1'):
        #print('hit_main')
        start_time = time.time()
        notes_in_play = []
        note_times = {}
        chord_mode = False
        with mido.open_input(name) as inport:
            for msg in inport:
                print(msg)
                end_time = time.time()
                try:
                    
                    if(hasattr(msg, 'note')):
                        if msg.velocity == 0:
                           
                            if len(notes_in_play) >= 2: 
                                chord_mode = True
                            else:
                                chord_mode = False

                            if chord_mode: 
                                print('chord_mode')
                                chord_out = []
                                for note in notes_in_play:
                                    item = note_times[note]
                                    item['ts'] = end_time - start_time
                                    item['dur'] = item['ts'] - item['msec']
                                    item['is_chord'] = 1
                                    chord_out.append( item )
                                self.data.append(chord_out)
                            else:
                                item = note_times[msg.note]
                                item['ts'] = end_time - start_time
                                item['dur'] = (item['ts'] - item['msec'])
                                
                                item['is_chord'] = 0
                                self.data.append( item)
                            notes_in_play.remove(msg.note)
                            print(notes_in_play)
                        else:
                            notes_in_play.append(msg.note)
                            print(notes_in_play)
                            note_times[msg.note] = {'note':msg.note, 'msec': end_time -start_time , 'ch':msg.channel, 'vol': msg.velocity}
                            if len(notes_in_play) >= 2: 
                                 chord_mode = True 
                            else:
                                chord_mode = False
                            
                       
                    print('hi')
                except KeyboardInterrupt:
                    print('keyboard interrupt')
                

class RecordHandler:
    def __init__(self):
        self.input_path = "./recorded.json" 
        self.output_path= "./out.yaml"
        self.header =   {'start_key': "c6",
            'key_type': "major",
            'halfstep_offset': 5,
            'tempo': 120}
        self.convert = ConvertNote()
        self.convert.set_start_note(self.header['start_key'])
        self.convert.set_key_type(self.header['key_type'])

    def get_halfstep(self, in_letter):
        halfstep = 0
        if len(in_letter) == 3:
            if in_letter[2] == '#':
                halfstep = 1
            else: 
                halfstep = -1
        return halfstep

    ''' this converts midi_notes to numbers on a scale'''
    def find_note(self, midi_note, force_key= True):
        # convert midi_note to letter
        in_letter = self.convert.midi_to_letter[midi_note]
        start_letter = self.header['start_key']
        # get octave d5 
        in_octave = int(in_letter[1])
        start_octave = int(start_letter[1])
        
        diff_octave = in_octave-start_octave 

        in_halfstep = self.get_halfstep(in_letter)
        start_halfstep = self.get_halfstep(start_letter)
        
        # this can be sped up by calculating octaves, then only checking that side of the octave. 
        # also can be sped up by calculating the diff between ascii letters and then using that as the
        # start point
        found = None
        for i in range(0,8):
                # check + i 
              
                check = self.convert.midi_to_letter[self.convert.handle_key_type(i , 0 )]
               
                if check[0] == in_letter[0]:
                    found = i
                    if not force_key and len(in_letter) == 3:
                        if len(check) == 3:
                            if check[2] == in_letter[2]:
                                found = i 
                            if check[2] == '#' and in_letter[2] == '@':
                                found = i + (self.header['halfstep_offset'] - 2)*.1 # put halfstep_offset in tenths place
                            if check[2] == '@' and in_letter[2] == '#':
                                found = i + (self.header['halfstep_offset'] + 2)*.1 # put halfstep_offset in tenths place
                        if len(check) == 2:
                                if in_letter[2] == '@':
                                    found = i + (self.header['halfstep_offset'] -1)*.10
                                if in_letter[2] == '#':
                                    found = i + (self.header['halfstep_offset'] + 1)*.10
                    if not force_key and len(in_letter) == 2:
                         if len(check) == 2:
                            pass
                         if len(check) ==3 :
                            if check[2] == '@':
                                found = i + (self.header['halfstep_offset'] +1)*.10
                            if check[2] == '#':
                                found = i + (self.header['halfstep_offset'] -1)*.10
                    
                    #print(found, check, in_letter, 'compare')
                    break
                # check -i 
        # if not found:
        #         for i in range(-1, -8):
        #             # check + i 
        #             check = self.convert.midi_to_letter[self.convert.handle_key_type(i , 0 )]
        #             if check[0] == in_letter[0]:
        #                 found = i
        #                 break
        if not found:
            print('not found', in_letter )
        found = round(found +diff_octave * 7, 4)
        print(found, 'found!')
        #print(found , start_letter, in_letter)
        return found 
            # check -i 
   

    def handle_recording(self, path):
       
       f = open(path , "r")
       data = json.loads(f.read())
       f.close()
       note_output = []
       notes_start_end = {}
       for item in data['rec']:
         if type(item) == type([]):
            for chord_item in item:
                found = self.find_note(chord_item['note'])
                duration =  chord_item['dur']
                note_output.append({'hold': 1, 'note': found or 0, 'dur': duration*1000, 'ts': chord_item['ts']*1000, 'ch': chord_item['ch'], 'vol':chord_item['vol']})
         else:
                found = self.find_note(item['note'])
                duration =  item['dur']
                note_output.append({'note': found or 0, 'dur': duration*1000, 'ts': item['ts']*1000, 'ch': item['ch'], 'vol':item['vol']})
       melody = {}
       melody['name'] = "rec"
       melody['type'] = "default"
       melody['notes'] = note_output
       output = {}
       output['header'] = self.header
       output['melody']= [ melody]
       output['songs'] = [ {'channel': 1, 'song': ['rec', 'rec'] }]
       #print(yaml.dump(output))
       recorder = Recorder()
       recorder.write_file( self.output_path, yaml.dump(output))
       print("saved to", self.output_path)
if __name__ == '__main__':
    print(sys.argv)
    if len(sys.argv) == 2:
        if sys.argv[1] == "-r":
            record = Recorder()
            record.main('Portable Grand')  
        if sys.argv[1] == "-p":
            handler = RecordHandler()
            handler.handle_recording(handler.input_path) 
    else:
        handler = RecordHandler()
        handler.handle_recording(handler.input_path)