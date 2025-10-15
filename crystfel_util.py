from textwrap import dedent
import os
import subprocess
import sys
from pathlib import Path
#import numpy as np 
import glob


#colors setting
class colors():
    BOLD = '\033[1m'
    GREEN = '\033[32m'
    BLUE = '\033[34m'
    RED = '\033[31m'
    ENDC = '\033[m'


#print gui settings in the terminal:
def read_option(description:str, option:str):
    print(f"{description}: {option}")

#create the target file and write the content (str) into it (such as .geom, .cell, .txt...)
def write_to_file(file_name:str, content:str):
    with open (file_name, "a") as p:
        p.write(content)

#merge different files (data_list, stream and more)
def merge_files(file_list:list, merged_file:str):
    if Path(merged_file).suffix == ".stream":
        abs_merged_file = os.path.abspath(merged_file)
    else:
        print(f"Oupt file suffix is not .stream, please check")
    if os.path.isfile(abs_merged_file):
        print(f"{colors.BOLD}{colors.BLUE}Merged stream file exists: {abs_merged_file}, please check{colors.ENDC}")
    else:
        with open(abs_merged_file, "a") as merged_output:
            for single_file in file_list:
                with open (single_file, "r") as f:
                    for line in f:
                        merged_output.write(line)

    return abs_merged_file

#get the processing stat from .out file from slurm cluster
def get_crstfel_stat():
    raise NotimplementedError

#get partialator statistics
def get_partialator_stat():
    raise NotimplementedError

#split the stream file as odd and even
def create_split(stream_file:str):
    if os.path.isfile(stream_file): #check whether input file exist
        event_list = []
        stream_in = os.path.abspath(stream_file)
        print(f"preparing split file for input: {stream_in}")
        #print(f"{stream_in}")
        #setup saving default
        input_dir = os.path.dirname(stream_in)
        output_dir= os.path.abspath(input_dir)
        print(f"Out put dir is same as input dir: {output_dir}")

        with open(stream_in, "r") as file:
            file_name = []
            previous_line = []
            for line in file:
                if "Image filename" in previous_line:
                    file_name = previous_line.split(" ")[2].split("\n")[0]
                    event = line.split(" ")[1]
                    if ((np.int64(event.split(" ")[0].split("//")[1].split("\n")[0])) % 2) == 0: 
                        event_list.append("{} {} even \n".format(file_name, event.split("\n")[0]))
                    else:
                        event_list.append("{} {} odd \n".format(file_name, event.split("\n")[0]))
                previous_line = line

        input_file_name = str(stream_in.split("/")[-1])
        split_file = "{}.split".format(input_file_name.split(".stream")[0])
        split_out = f"{output_dir}/{split_file}"

        if os.path.isfile(split_out):
            print(f"{colors.BOLD}{colors.BLUE}split file exists: {split_out}, please check{colors.ENDC}")
            return split_out
        else:
            print(f"Preparing split file: {split_out}")
            with open(split_out, "a") as f:
                for element in event_list:
                    f.write(element)
            print(f"split file ready: {split_out}")
            return split_out
                
    else:
        print(f"input file not exist: {stream_file}, please check")

