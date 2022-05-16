# python -m unittest TestMajor
import unittest

import sys
import mido
sys.path.append('../src')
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
                     "commands": [{ "dur": 250, "note": 0, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                    "note": 1, "ch": 0, "hold": 0, "vol": 44},
                                 { "dur": 250, 
                                   "midi_note":0, "note": 2, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 3, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 4, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 5, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 6, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 7, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 8, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 9, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 10, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": 11, "ch": 0, "hold": 0, "vol": 44},
                                   ]}

                                   
        #convert = ConvertNote()
        show = ShowTime()
        result=show.thread_on(port, note_data)
        self.assertEqual(result, True)
class TestNegatives (unittest.TestCase):
    def test_major_negatives(self):
        note_data = {"header": {"tempo": 120, "signature": [4, 4],
                                "name": "test_obviously", "key": ["c4$", "major"]},
                     "commands": [
                       
                                    { "dur": 250, "note": 0, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                    "note": -1, "ch": 0, "hold": 0, "vol": 44},
                                 { "dur": 250, 
                                   "midi_note":0, "note": -2, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -3, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -4, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -5, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -6, "ch": 0, "hold": 0, "vol": 44},
                                   { "dur": 250, 
                                   "midi_note":0, "note": -7, "ch": 0, "hold": 0, "vol": 44}
                                   ]}

                                   
        #convert = ConvertNote()
        show = ShowTime()
        
        result=show.thread_on(port, note_data)
        self.assertEqual(result, True)
    def test_isupper(self):
        self.assertTrue('FOO'.isupper())
        self.assertFalse('Foo'.isupper())

    def test_split(self):
        s = 'hello world'
        self.assertEqual(s.split(), ['hello', 'world'])
        # check that s.split fails when the separator is not a string
        with self.assertRaises(TypeError):
            s.split(2)


if __name__ == '__main__':
    unittest.main()
