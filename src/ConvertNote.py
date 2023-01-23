import math


class ConvertNote():
    def __init__(self):
        self.midi_note = {
            "c0": 0,
            "c1": 12,
            "c2": 24,
            "c3": 36,
            "c4": 48,
            "c5": 60,
            "c6": 72,
            "c7": 84,
            "c8": 96,
            "c9": 108,
            "c10": 120,

            "c0#": 1,
            "c1#": 13,
            "c2#": 25,
            "c3#": 37,
            "c4#": 49,
            "c5#": 61,
            "c6#": 73,
            "c7#": 85,
            "c8#": 97,
            "c9#": 109,
            "c10#": 121,

            "d0@": 1,
            "d1@": 13,
            "d2@": 25,
            "d3@": 37,
            "d4@": 49,
            "d5@": 61,
            "d6@": 73,
            "d7@": 85,
            "d8@": 97,
            "d9@": 109,
            "d10@": 121,

            "d0": 2,
            "d1": 14,
            "d2": 26,
            "d3": 38,
            "d4": 50,
            "d5": 62,
            "d6": 74,
            "d7": 86,
            "d8": 98,
            "d9": 110,
            "d10": 122,

            "d0#": 3,
            "d1#": 15,
            "d2#": 27,
            "d3#": 39,
            "d4#": 51,
            "d5#": 63,
            "d6#": 75,
            "d7#": 87,
            "d8#": 99,
            "d9#": 111,
            "d10#": 123,

            "e0@": 3,
            "e1@": 15,
            "e2@": 27,
            "e3@": 39,
            "e4@": 51,
            "e5@": 63,
            "e6@": 75,
            "e7@": 87,
            "e8@": 99,
            "e9@": 111,
            "e10@": 123,

            "e0": 4,
            "e1": 16,
            "e2": 28,
            "e3": 40,
            "e4": 52,
            "e5": 64,
            "e6": 76,
            "e7": 88,
            "e8": 100,
            "e9": 112,
            "e10": 124,

            "f0": 5,
            "f1": 17,
            "f2": 29,
            "f3": 41,
            "f4": 53,
            "f5": 65,
            "f6": 77,
            "f7": 89,
            "f8": 101,
            "f9": 113,
            "f10": 125,

            "f0#": 6,
            "f1#": 18,
            "f2#": 30,
            "f3#": 42,
            "f4#": 54,
            "f5#": 66,
            "f6#": 78,
            "f7#": 90,
            "f8#": 102,
            "f9#": 114,
            "f10#": 126,

            "g0@": 6,
            "g1@": 18,
            "g2@": 30,
            "g3@": 42,
            "g4@": 54,
            "g5@": 66,
            "g6@": 78,
            "g7@": 90,
            "g8@": 102,
            "g9@": 114,
            "g10@": 126,

            "g0": 7,
            "g1": 19,
            "g2": 31,
            "g3": 43,
            "g4": 55,
            "g5": 67,
            "g6": 79,
            "g7": 91,
            "g8": 103,
            "g9": 115,
            "g10": 127,

            "g0#": 8,
            "g1#": 20,
            "g2#": 32,
            "g3#": 44,
            "g4#": 56,
            "g5#": 68,
            "g6#": 80,
            "g7#": 92,
            "g8#": 104,
            "g9#": 116,

            "a0@": 8,
            "a1@": 20,
            "a2@": 32,
            "a3@": 44,
            "a4@": 56,
            "a5@": 68,
            "a6@": 80,
            "a7@": 92,
            "a8@": 104,
            "a9@": 116,

            "a0": 9,
            "a1": 21,
            "a2": 33,
            "a3": 45,
            "a4": 57,
            "a5": 69,
            "a6": 81,
            "a7": 93,
            "a8": 105,
            "a9": 117,

            "a0#": 10,
            "a1#": 22,
            "a2#": 34,
            "a3#": 46,
            "a4#": 58,
            "a5#": 70,
            "a6#": 82,
            "a7#": 94,
            "a8#": 106,
            "a9#": 118,

            "b0@": 10,
            "b1@": 22,
            "b2@": 34,
            "b3@": 46,
            "b4@": 58,
            "b5@": 70,
            "b6@": 82,
            "b7@": 94,
            "b8@": 106,
            "b9@": 118,

            "b0": 11,
            "b1": 23,
            "b2": 35,
            "b3": 47,
            "b4": 59,
            "b5": 71,
            "b6": 83,
            "b7": 95,
            "b8": 107,
            "b9": 119
        }
        self.midi_to_letter = {
            0: "c0",
            12: "c1",
            24: "c2",
            36: "c3",
            48: "c4",
            60: "c5",
            72: "c6",
            84: "c7",
            96: "c8",
            108: "c9",
            120: "c10",

            1: "c0#",
            13: "c1#",
            25: "c2#",
            37: "c3#",
            49: "c4#",
            61: "c5#",
            73: "c6#",
            85: "c7#",
            97: "c8#",
            109: "c9#",
            121: "c10#",

            1: "d0@",
            13: "d1@",
            25: "d2@",
            37: "d3@",
            49: "d4@",
            61: "d5@",
            73: "d6@",
            85: "d7@",
            97: "d8@",
            109: "d9@",
            121: "d10@",

            2: "d0",
            14: "d1",
            26: "d2",
            38: "d3",
            50: "d4",
            62: "d5",
            74: "d6",
            86: "d7",
            98: "d8",
            110: "d9",
            122: "d10",

            3: "d0#",
            15: "d1#",
            27: "d2#",
            39: "d3#",
            51: "d4#",
            63: "d5#",
            75: "d6#",
            87: "d7#",
            99: "d8#",
            111: "d9#",
            123: "d10#",

            3: "e0@",
            15: "e1@",
            27: "e2@",
            39: "e3@",
            51: "e4@",
            63: "e5@",
            75: "e6@",
            87: "e7@",
            99: "e8@",
            111: "e9@",
            123: "e10@",

            4: "e0",
            16: "e1",
            28: "e2",
            40: "e3",
            52: "e4",
            64: "e5",
            76: "e6",
            88: "e7",
            100: "e8",
            112: "e9",
            124: "e10",

            5: "f0",
            17: "f1",
            29: "f2",
            41: "f3",
            53: "f4",
            65: "f5",
            77: "f6",
            89: "f7",
            101: "f8",
            113: "f9",
            125: "f10",

            6: "f0#",
            18: "f1#",
            30: "f2#",
            42: "f3#",
            54: "f4#",
            66: "f5#",
            78: "f6#",
            90: "f7#",
            102: "f8#",
            114: "f9#",
            126: "f10#",

            6: "g0@",
            18: "g1@",
            30: "g2@",
            42: "g3@",
            54: "g4@",
            66: "g5@",
            78: "g6@",
            90: "g7@",
            102: "g8@",
            114: "g9@",
            126: "g10@",

            7: "g0",
            19: "g1",
            31: "g2",
            43: "g3",
            55: "g4",
            67: "g5",
            79: "g6",
            91: "g7",
            103: "g8",
            115: "g9",
            127: "g10",

            8: "g0#",
            20: "g1#",
            32: "g2#",
            44: "g3#",
            56: "g4#",
            68: "g5#",
            80: "g6#",
            92: "g7#",
            104: "g8#",
            116: "g9#",

            8: "a0@",
            20: "a1@",
            32: "a2@",
            44: "a3@",
            56: "a4@",
            68: "a5@",
            80: "a6@",
            92: "a7@",
            104: "a8@",
            116: "a9@",

            9: "a0",
            21: "a1",
            33: "a2",
            45: "a3",
            57: "a4",
            69: "a5",
            81: "a6",
            93: "a7",
            105: "a8",
            117: "a9",

            10: "a0#",
            22: "a1#",
            34: "a2#",
            46: "a3#",
            58: "a4#",
            70: "a5#",
            82: "a6#",
            94: "a7#",
            106: "a8#",
            118: "a9#",

            10: "b0@",
            22: "b1@",
            34: "b2@",
            46: "b3@",
            58: "b4@",
            70: "b5@",
            82: "b6@",
            94: "b7@",
            106: "b8@",
            118: "b9@",

            11: "b0",
            23: "b1",
            35: "b2",
            47: "b3",
            59: "b4",
            71: "b5",
            83: "b6",
            95: "b7",
            107: "b8",
            119: "b9"
        }
        self.types = {
            #  Major
            #  R W W H W W W H
            #  0 1 2 3 4 5 6
            "major": {
                0: 0,
                1: 2,
                2: 2*2,
                3: 2*2+1,
                4: 2*3+1,
                5: 2*4+1,
                6: 2*5+1,
                7: 2*5+1*2

            },
            "major_penta": {
                0: 0,
                1: 2,
                2: 2*2,
                3: 0,
                4: 2*3+1,
                5: 2*4+1,
                6: 0,
                7: 2*5+1*2

            },
            # natural minor
            # R W H W W H W W
            # 0 1 2 3 4 5 6
            "natural_minor": {
                0: 0,
                1: 2,
                2: 2+1,
                3: 2*2+1,
                4: 2*3+1,
                5: 2*3+1*2,
                6: 2*4+1*2
            },

            # harmonic minor
            # R W H W W H W+H H
            # 0 1 2 3 4 5 6
            "harmonic_minor": {
                0: 0,
                1: 2,
                2: 2+1,
                3: 2*2+1,
                4: 2*3+1,
                5: 2*3+1*2,
                6: 2*4+1*3
            },
            "harmonic_minor_penta": {
                0: 0,
                1: 2,
                2: 2+1,
                3: 0,
                4: 2*3+1,
                5: 2*3+1*2,
                6: 0
            },
            # melodic ascending
            # R W H W W W W H
            # 0 1 2 3 4 5 6
            "melodic_minor_ascending": {
                0: 0,
                1: 2,
                2: 2+1,
                3: 2*2+1,
                4: 2*3+1,
                5: 2*4+1,
                6: 2*5+1
            },
            # melodic descending -may have this reversed
            # R W W H W W H W
            # 0 1 2 3 4 5 6
            "melodic_minor_descending": {
                0: 0,
                1: 2,
                2: 2*2,
                3: 2*2+1,
                4: 2*3+1,
                5: 2*4+1,
                6: 2*4+1*2
            }

        }
    
        self.start_note = self.midi_note["c4"]  # HARDCODED
        self.key_type = self.types["natural_minor"]

    # starts at 1 , ends at 4 
    def chord_format(self, root_note, chord_index):
        chord_format = {
           1: [root_note , root_note+ 2 , root_note+ 4 ],
           2: [root_note, root_note+ 3, root_note+5 ],
           3: [root_note -1 , root_note+1 , root_note+4 ]
        }
        return chord_format[chord_index]
    def set_start_note(self, note):
        self.start_note = self.midi_note[note]
    def set_key_type (self, type_in):
        # TODO: come up with things here
        self.key_type = self.types[type_in]  

    def calculateOffset(self, my_note):
        minus = 1
        if(my_note == ''):
            return [0, 0, 0]
        if(int(my_note) < 0):
            minus = -1
           
        note = int(my_note) % 7
        #print('note!', note)
        offset = 0
        # offset = math.floor((my_note - note) / 7) * 12
        #print(my_note ,'note', note, 'note', math.floor((my_note - note) / 7) * 12)
        if minus == 1:
            offset = int(abs(my_note - note) / 7) * 12
        else:
            offset = int((abs( my_note - note)) / 7) * 12
        
        #print('offset', offset)
          
        
        return [offset, note, minus]

    def handle_key_type(self, note=None, sharp_flat = 0):
        [offset, note, minus] = self.calculateOffset(note)
        #print('sharpflat', sharp_flat)
        added_offsets = self.start_note + sharp_flat + offset*minus
        #print('added_offsets', added_offsets)
        base_note = self.key_type.get(note, None)
        if(base_note is None):
            return None
        return base_note + added_offsets

    def named_note_offset(self, note, offset=0, keep_accidentals = True):
        name = None
        octave = 3
        accidental = None
        
        if len(note)==3:
            [name, octave, accidental]= list(note)
            if accidental != "@" and accidental !="#":
                octave = str(octave)+ str(accidental)
                accidental = None
        if len(note) == 2:
            [name,octave] = list(note)
        if len(note) == 4:
            name = note[0]
            octave = str(note[1])+str(note[2])
            accidental = note[3]
        start = self.midi_to_letter[self.start_note]
        print(start, 'start', note, 'note', name, 'name',list(note), 'listnote',octave, 'octave')
        resulting_accidental = 0 
        if accidental and keep_accidentals:
            if accidental == '#':
                resulting_accidental = .6 # sharp
            if accidental == '@':
                resulting_accidental = .4 # flat - todo change this.
       
        octave_out =( int(octave) - int(start[1]))*7       
        if int(octave) >= int(start[1]):
            print( 'search positive')
            number = ord(name) - ord(start[0])
            if ord(name) < ord(start[0]):
                print('name, less than')
                number = (ord(name) - ord(start[0])) +7

            print('total:',number + octave_out + offset +resulting_accidental, number , octave_out , offset ,resulting_accidental)
            return  number + octave_out +offset +resulting_accidental
        else:
            print( 'search negative.')
            number = abs(ord(start[0])- ord(name))  # offset of -1
            if ord(name) < ord(start[0]):
                number = (ord(name) - ord(start[0])) +7
            
            #number = ord(name) - ord(start[0]) 
           
            print('total:',number + octave_out + offset +resulting_accidental , number , octave_out , offset ,resulting_accidental)
            return number + octave_out + offset +resulting_accidental 
    
