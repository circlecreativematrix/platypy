# python -m unittest TestMajor
import unittest
import sys
sys.path.append('../src')
from MamlReader import MamlReader

import mido
from ConvertNote import ConvertNote

from ShowTime import ShowTime
from ConvertNote import ConvertNote
output_port = mido.get_output_names()[1]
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
            self.port = port
            self.maml = MamlReader()
            self.convert = ConvertNote()
            self.maml.header =  {"tempo": 120,  "halfstep_offset": 5,
                                "name": "test_obviously", "start_key": "c4", "key_type": "major"}
    
    def test_scale(self):
        notes = [ "0:1.4 1 2 3 4 5 6 7"]
        answers = ['c4', 'd4','e4','f4','g4','a4','b4','c5']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        show = ShowTime()
        result=show.thread_on(port, note_data, broadcast)
        
        j= 0
        for i in range(0, len(result), 2):
            if(result[i].velocity > 0 ):
                #print(self.convert.midi_to_letter[result[i].note], answers[j])
                self.assertEqual(self.convert.midi_to_letter[result[i].note], answers[j])
                j +=1

    def test_negative_scale(self):
        notes = [ "0:1.4 -1 -2 -3 -4 -5 -6 -7"]
        answers = ['c4', 'b3', 'a3', 'g3', 'f3', 'e3', 'd3', 'c3']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        show = ShowTime()
        result=show.thread_on(port, note_data, broadcast)
        j= 0
        for i in range(0, len(result), 2):
            if(result[i].velocity > 0 ):
                self.assertEqual(self.convert.midi_to_letter[result[i].note], answers[j])
                j +=1
    
    def test_negative_sharp_scale(self):
        notes = ['-1.5 -1.6']#[ "0:1.4  -1   -1.5  -2    -3    -4    -5    -6    -7"]
        answers = ['b3', 'c4']#['c4', 'b3', 'b3','a3', 'g3', 'f3', 'e3', 'd3', 'c3']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        show = ShowTime()
        result=show.thread_on(port, note_data, broadcast)
        j= 0
        for i in range(0, len(result), 2):
            if(result[i].velocity > 0 ):
                #print(self.convert.midi_to_letter[result[i].note], answers[j])
                self.assertEqual(self.convert.midi_to_letter[result[i].note], answers[j])
                j +=1
     
    def test_negative_flat_scale(self):
        notes = [ "0:1.4  -1   -1.4   -2    -3    -4    -5    -6    -7"]
        answers = ['c4', 'b3', 'b3@','a3', 'g3', 'f3', 'e3', 'd3', 'c3']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        show = ShowTime()
        result=show.thread_on(port, note_data, broadcast)
        j= 0
        res = []
        for i in range(0, len(result), 2):
            if(result[i].velocity > 0 ):
                res.append(self.convert.midi_to_letter[result[i].note])
                self.assertEqual(self.convert.midi_to_letter[result[i].note], answers[j])
                j +=1
        print(res)
    def test_positive_sharp_scale(self): # not working
        notes =  ["1.5    1.6    1.4"]#[ "0.6:1.4   1   1.6   2.6   3.6    4.6    5.6    6.6   7.6"]
        answers = ["d4", "e4@", "d4@"]#[  'c4',  'd4', 'e4@', 'f4', 'g4@', 'a4@', 'b4@', 'c5', 'd5@']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        show = ShowTime()
        result=show.thread_on(port, note_data, broadcast)
        j= 0
        results= []
        for i in range(0, len(result), 2):
            if(result[i].velocity > 0 ):
                results.append(self.convert.midi_to_letter[result[i].note])
                self.assertEqual(self.convert.midi_to_letter[result[i].note], answers[j])
                j +=1
        print(results)
    def test_handle_decimal_sharp(self):
        show = ShowTime()
        note_in = 1.6
        halfsteps = show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, 1)
    
    def test_handle_decimal_flat(self):
        show = ShowTime()
        note_in = 1.4
        halfsteps = show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, -1)

    def test_handle_decimal_sharp_negative(self):
        show = ShowTime()
        note_in = -1.6
        halfsteps = show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, 1)
    
    def test_handle_decimal_flat_negative(self):
        show = ShowTime()
        note_in = -1.4
        halfsteps = show.handle_decimal(note_in, halfstep_offset = 5)
        self.assertEqual(halfsteps, -1)

    def test_positive_flat_scale(self): # not working
        notes =   [ "0   0.4:1.4     1   1.4     2.4   3.4    4.4    5.4    6.4   7.4"]
        answers = ['c4', 'b3',    'd4', 'd4@', 'e4@', 'e4', 'g4@', 'a4@', 'b4@', 'b4']
        melody_out = self.maml.notes_to_notes(notes, 120,0,0, None, [0])
        note_data = {'header': self.maml.header, 'commands': melody_out}
        broadcast = False
        show = ShowTime()
        result=show.thread_on(port, note_data, broadcast)
        j= 0
        results= []
        for i in range(0, len(result), 2):
            if(result[i].velocity > 0 ):
                results.append(self.convert.midi_to_letter[result[i].note])
                self.assertEqual(self.convert.midi_to_letter[result[i].note], answers[j])
                j +=1
        print(results)

class TestNegatives (unittest.TestCase):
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
        show = ShowTime()
        
        result=show.thread_on(port, note_data)
        self.assertEqual(len(result) > 0,True )
 


if __name__ == '__main__':
    unittest.main()
