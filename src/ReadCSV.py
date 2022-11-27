import json
import logging
from unittest import result 
import mido
import threading
from ShowTime import ShowTime
from time import sleep
hold_index = 1
def open_csv(path):
    result_string = None
    with open(path, 'r') as read:
        result_string = read.read()
    return result_string

def read_to_list(result_string):
    lines = result_string.split("\n")
    first = True
    headers = {}
    return_obj = []
    for line in lines:
        rows = line.split(',')
        if first:
            first = False
            j = 0 
            for row in rows:
                headers[j] = row
                j +=1
            continue
        i = 0  
        inner_obj = {}
        for row in rows:
            inner_obj[headers[i]] = row
            i +=1 
        return_obj.append(inner_obj)
    return return_obj
# todo test 

if __name__ == "__main__":
    tempo = 60
    show = ShowTime()
    result = open_csv("C:\\Users\\rob\\Downloads\\Notes - Sheet1.csv")
    list_data = read_to_list(result)
    print(list_data)
    show.convert_list_beats_to_durs(list_data, tempo)
    list_data = show.add_read_chords(list_data)  
    note_data = show.convert_to_proper_list(list_data, tempo) 
    print(note_data)
    format = "%(asctime)s: %(message)s"
    logging.basicConfig(format=format, level=logging.INFO,
                        datefmt="%H:%M:%S")
    logging.info("Main    : before creating thread")
    output_port = mido.get_output_names()[1]
    port = mido.open_output(output_port)
    print(output_port)
    x = threading.Thread(target=show.thread_on, args=(port, note_data,))

    logging.info("Main    : before running thread")
    x.start()

    logging.info("Main    : wait for the thread to finish")
    # x.join()
    logging.info("Main    : all done")
    print("length",len(note_data["commands"]))
    sleep(10)
