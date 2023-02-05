# python -m unittest TestMajor
import unittest
import sys
sys.path.append('../src')
from MamlReader import MamlReader
import fractions
import mido
from ConvertNote import ConvertNote

from ShowTime import ShowTime
from ConvertNote import ConvertNote
output_port = mido.get_output_names()[1]
port = mido.open_output(output_port)

   
class TestInternals(unittest.TestCase):
    def setUp(self):
            self.port = port
            self.maml = MamlReader()
            self.convert = ConvertNote()
            self.maml.header =  {"tempo": 120,  "halfstep_offset": 5,
                                "name": "test_obviously", "start_key": "c4", "key_type": "major"}
    
    def test_named_note_offset_zero(self):
        self.convert.set_start_note("c4") 
        self.key_type = self.convert.set_key_type("major")
        self.assertEqual(self.convert.named_note_offset("c4"), 0)
        self.assertEqual(self.convert.named_note_offset("d4"), 1)
        self.assertEqual(self.convert.named_note_offset("e4"), 2)
        self.assertEqual(self.convert.named_note_offset("f4"), 3)
        self.assertEqual(self.convert.named_note_offset("g4"), 4)
        self.assertEqual(self.convert.named_note_offset("a4"), 5)
        self.assertEqual(self.convert.named_note_offset("b4"), 6)
        self.assertEqual(self.convert.named_note_offset("c5"), 7)

    def test_named_note_offset_negative(self):
        self.convert.set_start_note("c6") 
        self.key_type = self.convert.set_key_type("major")
        self.assertEqual(self.convert.named_note_offset("c5"), -7)
        self.assertEqual(self.convert.named_note_offset("d5"), -6)
        self.assertEqual(self.convert.named_note_offset("e5"), -5)
        self.assertEqual(self.convert.named_note_offset("f5"), -4)
        self.assertEqual(self.convert.named_note_offset("g5"), -3)
        self.assertEqual(self.convert.named_note_offset("a5"), -2)
        self.assertEqual(self.convert.named_note_offset("b5"), -1)
        self.assertEqual(self.convert.named_note_offset("c6"), 0)


    def test_named_note_offset_accidentals(self):
        self.convert.set_start_note("c4") 
        self.key_type = self.convert.set_key_type("major")
        self.assertEqual(self.convert.named_note_offset("c4#"), 0.6)
        self.assertEqual(self.convert.named_note_offset("d4#"), 1.6)
        self.assertEqual(self.convert.named_note_offset("e4"), 2)
        self.assertEqual(self.convert.named_note_offset("f4#"), 3.6)
        self.assertEqual(self.convert.named_note_offset("g4#"), 4.6)
        self.assertEqual(self.convert.named_note_offset("a4#"), 5.6)
        self.assertEqual(self.convert.named_note_offset("b4"), 6)
        self.assertEqual(self.convert.named_note_offset("c5#"), 7.6)

    def test_named_note_offset_two(self):
        self.convert.set_start_note("c4") 
        self.key_type = self.convert.set_key_type("major")
        self.assertEqual(self.convert.named_note_offset("e4", 0), 2)

    def test_named_note_offset_with_accidental_true(self):
        self.convert.set_start_note("c4")
        self.key_type = self.convert.set_key_type("major")
        self.assertEqual(self.convert.named_note_offset("e4#", 0 ,True ), 2.6) # todo ,
        # move sharps and flats definition to convertnote, handle in header, like other set keys

    def test_quantization_for_duration(self):

        self.assertEqual(self.maml.show.convert_duration_to_beat(1750, 60), '7.4')   
        self.assertEqual(self.maml.show.convert_duration_to_beat(1000, 60), '1.1')   
        
        self.assertEqual(self.maml.show.convert_duration_to_beat(500, 60), '1.2')
        self.assertEqual(self.maml.show.convert_duration_to_beat(250, 60), '1.4') 
    #   def convert_beat_to_dur_single(self, beat, bpm):
    #         bps = bpm / 60.0
    #         spb = 1/ bps # seconds per beat
    #         mspb = 1000 * spb # ms per beat
    #         # get first 
    #         # get second
    #         str_beat = str(beat).split(".")
    #         # assuming no non-decimal numbers
    #         # assuming last is not zero
    #         ##print(str_beat, 'beat')
    #         fraction = int(str_beat[0])/float(str_beat[1]) 
    #         if fraction < 0 : 
    #             # its a rest if its negative! 
    #             ##print('added_midi_note -1 ')
    #             #"dur": fraction * mspb *4*-1,
    #             return {"dur": fraction * mspb *4*-1, "midi_note": -1}
    #         else:
    #             return {"dur": fraction * mspb*4 }
       

if __name__ == '__main__':
    unittest.main()
