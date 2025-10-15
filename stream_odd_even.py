#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import numpy as np
import os
import argparse
import glob

# =============================================================================
# Import data
# =============================================================================
"""
How to use: stream_odd_even.py -i ./*/*.stream
it will create the split file (odd and even) in the input file folder

"""
print('Loading & parsing data...')

# input file path and parameters
def process_args():
    input_args = argparse.ArgumentParser()

    #input folder(s) as list
    input_args.add_argument("-i","--input_file",
        nargs="+",
        help="give the input stream file"
        )

    args = input_args.parse_args()

    #save args
    return args

def create_split(args):
    stream_list = args.input_file

    for data_path in stream_list:
        if glob.glob(data_path): #check whether input folder exist
            for data_dir in glob.glob(data_path):
                event_list = []
                print(f"preparing split file for input: {data_path}")
                stream_in = os.path.abspath(data_dir)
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
                file.close()
                input_file_name = str(stream_in.split("/")[-1])
                split_file = "{}.split".format(input_file_name.split(".stream")[0])
                split_out = f"{output_dir}/{split_file}"

                if os.path.isfile(split_out):
                    print(f"split file exists: {split_out}, please check")
                else:
                    print(f"Preparing split file: {split_out}")
                    MyFile = open(split_out, 'w')
                    for element in event_list:
                        MyFile.write(element)
                    MyFile.close()

                    print("Done.")
        
        else:
            print(f"input file not exist: {data_path}, please check")

#run the script
def main():
    args = process_args()
    create_split(args)

if __name__ ==  "__main__" :
    main()

