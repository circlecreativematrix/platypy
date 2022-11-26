import json
import bpy
import math
import random
offset = { "time": 1, "note": 50, "vol":1}
default = {"vol": 64}
header = { "tempo": 120, "name": "experiments", "start_key": "e3@", "key_type": "harmonic_minor"} 
def Describe():
    def grab_location(self):
     
        return_items = {"commands":[], "header": header}
        items = [ob for ob in bpy.context.selected_objects if ob.visible_get()]
        if len(items) == 0:
            items = [ob for ob in bpy.context.view_layer.objects if ob.visible_get()]
        for item in items:
            return_data = {}
            return_data["sustain"] = 0
            hold = 0
            if item.type != 'MESH':
                continue
            if item.vertex_groups.find("HOLD") != -1:
                hold = 1
            
            if item.vertex_groups.find("SUSTAIN_CLEAR") != -1:
                 return_data["sustain"] = 2
            if item.vertex_groups.find("SUSTAIN_ON") != -1:
                 return_data["sustain"] = 1 
            return_data["vol"] = min(max(item.rotation_quaternion.x,0),127)
            if return_data["vol"] <= 1  : 
                return_data["vol"] = 64 + random.randint(1,20)
            return_data["ts"] = item.location.x *offset["time"]
            return_data["note"] = min( math.floor(item.location.y), 127)
            #return_data["midi_note"] = min(abs(math.floor(item.location.y)), 127)
            return_data["ch"] = abs(math.floor(item.location.z))
            return_data["dur"] = item.dimensions.y * 100
            return_data["hold"] = hold
            return_items["commands"].append(return_data)
        return return_items

    def save_json(self,data):
        with open("C:\\projects\py\\platypy\\dat.json", "w") as stream:
            print(json.dumps(data))
            stream.write(json.dumps(data))
    def load_json(self,):
        with open("C:\\projects\py\\platypy\\dat.json", "r") as stream:
            return json.loads(stream.read())
          

    def load_from_file(self):
        index = 0
        
        json_data = load_json()
        for command in json_data['commands']:
            rot_w = max(command["vol"] / offset["vol"],0)
            location = (command["ts"]/offset["time"], command["midi_note"] -offset["note"], command["ch"])
            create_obj(str(index)+"foo", location, command["dur"]/100, command["hold"], rot_w)
            index+=1

class Draw():
    def create_txt(self,name, location, scale = (1,1,1)):
        #foo = bpy.ops.mesh.primitive_cube_add(location=location)
        #cube = bpy.context.selected_objects[0]
        #cube.name = name

        font_curve = bpy.data.curves.new(type="FONT", name=str(name))
        font_curve.body = str(name)
        
        font_obj = bpy.data.objects.new(name=str(name), object_data=font_curve)
        
        font_obj.scale =scale
        font_obj.data.align_x = 'CENTER'
        font_obj.data.align_y = 'TOP'
        font_obj.location = location
        bpy.context.scene.collection.objects.link(font_obj)
        


    def create_line(self, name,line_pos, location, scale):
        curve = bpy.data.curves.new(name='curve_data',type='CURVE')
        polyline = curve.splines.new('POLY')
        polyline.points.add(1) 
        polyline.points[0].co = line_pos[0]
        polyline.points[1].co = line_pos[1]
        curveObj = theObj = bpy.data.objects.new(str(name), curve)
        curveObj.scale = scale
        bpy.context.collection.objects.link(curveObj)
        curveObj.location = location   



    def create_obj_import(self, name, location, dim_y, hold= 0, rot_x = 64):
        foo = bpy.ops.mesh.primitive_cube_add(location=location)
        cube = bpy.context.selected_objects[0]
        cube.name = str(name)
        cube.rotation_quaternion.x = rot_x
        cube.dimensions.y = dim_y
        if hold: 
            cube.vertex_groups.new(name="HOLD")
            
    def create_obj(self,name, location,scale = (1,1,1)):
        foo = bpy.ops.mesh.primitive_cube_add(location=location)
        cube = bpy.context.selected_objects[0]
        cube.name = str(name)
        cube.scale = scale

    def place_beat(self,name, location,scale):
        self.create_txt(name, location, scale)
        
    def place_curve(self,name, start, end,scale):
        self.create_line(name, start,end, scale)
    
    def place_obj(self,name, location,scale):
        self.create_obj(name, location, scale)

    def beat_to_sec(self,beat, bpm):
        bps = 60.0 / bpm;
        beat_entry = beat / 4.0;
        return (1.0 / beat_entry) * bps;

    def draw_metronome_beats(self, font_scale= 3.5, start=(0,-1,0) ,count= 20,  tempo =120, fraction = 4):
        beat = self.beat_to_sec(fraction, tempo)
        print(beat)
        line_scale = 2
        scale = (1/font_scale,1/font_scale,1/font_scale)
        
        for i in range(1, count):
            start_line = (start[0],start[1]+line_scale,0,0)
            end_line =(start[0],start[1]-line_scale,0,0)
            location = (start[0]+ i*beat, start[1], start[2])
            self.place_beat(i, location,scale)
            self.place_curve(i,[start_line,end_line],location,scale)
            self.place_obj(i,location,scale)
        
    def draw_note_grid_when_perfect():
        pass   



#load_from_file()
#save_json(grab_location())
draw =Draw()
describe = Describe() 
draw.draw_metronome_beats()