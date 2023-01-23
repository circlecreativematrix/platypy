# python -m unittest TestMajor
import unittest
import sys
sys.path.append('../src')
from MamlReader import MamlReader

import mido
from ConvertNote import ConvertNote
from MidiHolder import MidiHolder
from ShowTime import ShowTime
from ConvertNote import ConvertNote
output_port = "IAC_DRIVER b1" or mido.get_output_names()[1]
port = mido.open_output(output_port)
class TestMajor(unittest.TestCase):
    def setUp(self):
            self.port = port

    def test_major(self):
        note_data = {"header": {"tempo": 120, "signature": [4, 4],
                                "name": "test_obviously", "key": ["c4$", "major"]},
                     "commands": [{ "dur": 250, "note": 0, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                    "note": 1, "ch": 1 , "hold": 0, "vol": 44},
                                 { "dur": 250, 
                                   "midi_note":0, "note": 2, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 3, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 4, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 5, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 6, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 7, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 8, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 9, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 10, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 11, "ch": 1 , "hold": 0, "vol": 44},
                                   ]}

class TestMechanics(unittest.TestCase):
    def setUp(self):
            self.port = None #port
            self.maml = MamlReader()
            self.convert = ConvertNote()
            self.show = ShowTime(self.convert)
            self.maml.header =  {"tempo": 120,  "halfstep_offset": 5,
                                "name": "test_obviously", "start_key": "c4", "key_type": "major"}
            self.show.midi = MidiHolder(1, self.maml.header['tempo'] )
          
            self.track = 0


    def test_scale(self):
        notes = [ "0:1.4 1 2 3 4 5 6 7"]
        answers = ['c4', 'd4','e4','f4','g4','a4','b4','c5']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        track = 0 
     
        result=self.show.thread_on(self.port, note_data, track, broadcast)
        
        j= 0
        for i in range(0, len(result), 1):
            print(len(result), 'result@')
            result_in = result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity > 0 ):
                #print(self.convert.midi_to_letter[result_msg.note], answers[j])
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1

    def test_negative_scale(self):
        notes = [ "0:1.4 -1 -2 -3 -4 -5 -6 -7"]
        answers = ['c4', 'b3', 'a3', 'g3', 'f3', 'e3', 'd3', 'c3']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
       
        result=self.show.thread_on(self.port, note_data, self.track, broadcast)
         
        j= 0
        for i in range(0, len(result), 1):
            result_in =result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity > 0 ):
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1
    
    def test_negative_sharp_scale(self):
        notes = ['-1.5 -1.6']#[ "0:1.4  -1   -1.5  -2    -3    -4    -5    -6    -7"]
        answers = ['b3', 'c4']#['c4', 'b3', 'b3','a3', 'g3', 'f3', 'e3', 'd3', 'c3']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        
        result=self.show.thread_on(self.port, note_data, self.track, broadcast)
        j= 0
        for i in range(0, len(result), 2):
            result_in =result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity  > 0 ):
                #print(self.convert.midi_to_letter[result_msg.note], answers[j])
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1
     
    def test_negative_flat_scale(self):
        notes = [ "0:1.4  -1   -1.4   -2    -3    -4    -5    -6    -7"]
        answers = ['c4', 'b3', 'b3@','a3', 'g3', 'f3', 'e3', 'd3', 'c3']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        print('melody_out', melody_out)
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
       
        #thread_on(self, port, note_data, track_midi = None, is_broadcast=True,)
        result=self.show.thread_on(self.port, note_data,self.track, broadcast)
        j= 0
        res = []
        for i in range(0, len(result), 1):
            print(result[i], "result i ")
            result_in =result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity  > 0 ):
                res.append(self.convert.midi_to_letter[result_msg.note])
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1
        print(res)


    def test_chords(self):
        notes = [ "0:1.4:chord=1"]
        answers = ['c4', 'e4', 'g4']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        print('melody_out1', melody_out)
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        
        #thread_on(self, port, note_data, track_midi = None, is_broadcast=True,)
        result=self.show.thread_on(self.port, note_data,self.track, broadcast)
        j= 0
        res = []
        for i in range(0, len(result), 1):
            print(result[i], "result i ")
            result_in =result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity  > 0 ):
                res.append(self.convert.midi_to_letter[result_msg.note])
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1
        print(res)

    def test_positive_sharp_scale(self): # not working
        notes =  ["1.5    1.6    1.4"]#[ "0.6:1.4   1   1.6   2.6   3.6    4.6    5.6    6.6   7.6"]
        answers = ["d4", "e4@", "d4@"]#[  'c4',  'd4', 'e4@', 'f4', 'g4@', 'a4@', 'b4@', 'c5', 'd5@']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
     
        result=self.show.thread_on(self.port, note_data, self.track, broadcast)
        j= 0
        results= []
        for i in range(0, len(result), 1):
            result_in =result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity > 0 ):
                results.append(self.convert.midi_to_letter[result_msg.note])
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1
        print(results)


    def test_handle_decimal_sharp(self):
        
        note_in = 1.6
        halfsteps = self.show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, 1)
    

    def test_handle_decimal_flat(self):
       
        note_in = 1.4
        halfsteps = self.show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, -1)


    def test_handle_decimal_sharp_negative(self):
        note_in = -1.6
        halfsteps = self.show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, 1)
    

    def test_handle_decimal_flat_negative(self):
       
        note_in = -1.4
        halfsteps = self.show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, -1)

    def test_positive_flat_scale(self): # not working
        notes =   [ "0   0.4:1.4     1   1.4     2.4   3.4    4.4    5.4    6.4   7.4"]
        answers = ['c4', 'b3',    'd4', 'd4@', 'e4@', 'e4', 'g4@', 'a4@', 'b4@', 'b4']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        result=self.show.thread_on(self.port, note_data,self.track, broadcast)
        j= 0
        results= []
        for i in range(0, len(result), 1):
            result_in =result[i]
            result_msg = result_in['msg']
            if(result_msg.velocity > 0 ):
                results.append(self.convert.midi_to_letter[result_msg.note])
                self.assertEqual(self.convert.midi_to_letter[result_msg.note], answers[j])
                j +=1
        print(results)


class TestUnits(unittest.TestCase):
    def setUp(self):
            self.port = None # port
            self.maml = MamlReader()
            self.convert = ConvertNote()
            self.maml.header =  {"tempo": 120,  "halfstep_offset": 5,
                                "name": "test_obviously", "start_key": "c4", "key_type": "major"}
    
    # def test_handle_songs(self): # not working
    #     maml = MamlReader()
    #     notes =   [ "0:1.4 1 2 3 4 5 6 7 8 9 10"]
    #     melody_out = maml.notes_to_notes(notes, 120,0,0, None, [0])
        
    #     melody_out = self.maml.notes_to_notes(["0:1.16 1 2 3 4 5 6 7"], 120 ,0,0, [0], None, False)
    #     self.maml.melody_names['replace_in']= melody_out
    #     self.maml.melody_original['replace_in'] = {'notes': ["0:1.16 1:1.15 2:1.14 3:1.13 4:1.12 5:1.11 6:1.10 7:1.9"],'type':'note_beats', 'name': 'replace_in'}
        
    #     melody_out = self.maml.notes_to_notes(["0:1.2 0 0 0 0 0 0 0 0"], 120 ,0,0, [0], None, False)
    #     self.maml.melody_names['base']= melody_out
    #     self.maml.melody_original['base'] = {'notes': ["0:1.2 0 0 0 0 0 0 0 0"],'type':'note_beats', 'name': 'base'}
    #     #note_beats, tempo, sustain = 0 , octave = 0, chord = None, offset=[],is_output_note_beat_obj = False
    #     melody_out = self.maml.notes_to_notes(["2:1.2 2 2 2 2 2 2 2 2"], 120 ,0,0, [0], None, False)
    #     self.maml.melody_names['base2']= melody_out
    #     self.maml.melody_original['base2'] = {'notes': ["2:1.2 2 2 2 2 2 2 2 2"],'type':'note_beats', 'name': 'base2'}
    #     self.maml.songs = [{'song': []}] 

    def test_replace_notes(self):
        offset = []
        melody_out = self.maml.notes_to_notes(["0:1.16 1 2 3 4 5 6 7"], 120 ,0,0, [0], None, False)
        self.maml.melody_names['replace_in']= melody_out
        self.maml.melody_original['replace_in'] = {'notes': ["0:1.16 1:1.15 2:1.14 3:1.13 4:1.12 5:1.11 6:1.10 7:1.9"],'type':'note_beats', 'name': 'replace_in'}
        
        melody_out = self.maml.notes_to_notes(["0:1.2 0 0 0 0 0 0 0 0"], 120 ,0,0, [0], None, False)
        self.maml.melody_names['base']= melody_out
        self.maml.melody_original['base'] = {'notes': ["0:1.2 0 0 0 0 0 0 0 0"],'type':'note_beats', 'name': 'base'}
        #note_beats, tempo, sustain = 0 , octave = 0, chord = None, offset=[],is_output_note_beat_obj = False
        melody_out = self.maml.notes_to_notes(["2:1.2 2 2 2 2 2 2 2 2"], 120 ,0,0, [0], None, False)
        self.maml.melody_names['base2']= melody_out
        self.maml.melody_original['base2'] = {'notes': ["2:1.2 2 2 2 2 2 2 2 2"],'type':'note_beats', 'name': 'base2'}
        note_beats = self.maml.replace_notes_beats("replace_in", ["base", "base2"],{'notes'})
    
        self.assertEqual(note_beats['notes'], [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 0.0, 1.0])
        self.assertEqual(note_beats['beats'], ['1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2', '1.2'])
class TestNegatives (unittest.TestCase):
    def setUp(self):
        self.convert = ConvertNote()
        self.port = None
        self.track = 0
    def test_major_negatives(self):
        note_data = {"header": {"tempo": 120, "signature": [4, 4],
                                "name": "test_obviously", "key": ["c4$", "major"]},
                     "commands": [
                       
                                    { "dur": 250, "note": 0, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                    "note": -1, "ch": 1 , "hold": 0, "vol": 44},
                                 { "dur": 250, 
                                   "midi_note":0, "note": -2, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -3, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -4, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -5, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -6, "ch": 1 , "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -7, "ch": 1 , "hold": 0, "vol": 44}
                                   ]}

                                   
        #convert = ConvertNote()
        show = ShowTime(self.convert)
        track_count = 1
        tempo = 120
        show.midi = MidiHolder(track_count, tempo )
        result=show.thread_on(self.port, note_data,self.track, True)
        self.assertEqual(len(result) > 0,True )
 


if __name__ == '__main__':
    unittest.main()
