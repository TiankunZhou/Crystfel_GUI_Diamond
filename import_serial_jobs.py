from __future__ import absolute_import, division, print_function
from textwrap import dedent
from crystfel_util import *
import os
import subprocess
from pathlib import Path
import glob
from crystfel_util import colors


"""
generate and submit import_serial jobs from ccp4, to create merging statistice and 
mtz files from partialator output hkl
"""
#command example
#import_serial --hklin boggle.hkl --half-dataset boggle.hkl1 boggle.hkl2 -w 0.619913126711106 --cellfile ../../unitcell/ctxm15.cell --spacegroup P212121 --nbins 20 --dmin 1.6 --project ctxm_boggle > boggle_1.6A.log

class Create_and_submit_import_serial:
    def __init__(self, **kwargs):
        self.output_dir = os.path.abspath(kwargs["processing_dir"])
        self.hkl_folder = kwargs["hkl_folder"]
        self.spacegroup = kwargs["spacegroup"]
        self.unitcell_type = kwargs["unitcell_type"]
        self.unitcell_param = kwargs["unitcell_parameter"]
        self.unitcell_file = os.path.abspath(kwargs["unitcell_file"])
        self.wave_length = kwargs["wave_length"]
        self.extra_option = kwargs["extra_options"]
    
    #generate a dict for the hkl files for each hkl folder, with the structure:
    #hkl_files = {file_name_1: [abs_path_hkl_1, abs_path_hkl1_1, abs_path_hkl2_1], file_name_2:...}
    def generate_hkl_dict(self, hkl_path:str):
        hkl_file_dict = {}
        hkl_files = glob.glob(f"{hkl_path}/*.hkl")
        if len(hkl_files) != 0:
            for hkl_file in hkl_files:
                hkl_name = Path(hkl_file).stem
                hkl1_file = f"{hkl_path}/{hkl_name}.hkl1"
                hkl2_file = f"{hkl_path}/{hkl_name}.hkl2"
                if os.path.isfile(hkl1_file) and os.path.isfile(hkl2_file):
                    if hkl_name not in hkl_file_dict:
                        hkl_file_dict[hkl_name] = [hkl_file, hkl1_file, hkl2_file]
                    elif hkl_name in hkl_file_dict:
                        print(f"hkl file {colors.BOLD}{colors.BLUE}{hkl_name}{colors.ENDC} is already in the dict, please check")
                elif not os.path.isfile(hkl1_file):
                    print(f"hkl1 file  does not exist: {colors.BOLD}{colors.RED}{hkl1_file}{colors.ENDC}, please check")
                elif not os.path.isfile(hkl1_file):
                    print(f"hkl2 file  does not exist: {colors.BOLD}{colors.RED}{hkl2_file}{colors.ENDC}, please check")
                else:
                    print(f"Something else happened when adding {hkl_name} to the dictionary, please check")
        elif len(hkl_files) == 0:
                print(f"{colors.BOLD}{colors.RED}No hkl file exists in folder: {hkl_path}, please check{colors.ENDC}")

        return hkl_file_dict

    #generate the submission command file and submit the job to the cluster
    def generate_jobs(self, hkl_dict:dict):
        #Get the information from the dict
        for hkl_name in hkl_dict:
            hkl_files_list = hkl_dict[hkl_name] #[hkl, hkl1, hkl2]
            hkl_file = hkl_files_list[0]
            hkl1_file = hkl_files_list[1]
            hkl2_file = hkl_files_list[2]
            processing_folder = f"{self.output_dir}/import_serial/{hkl_name}"

            #check whether output folder exists
            if os.path.isdir(processing_folder) and os.listdir(processing_folder):
                print(f"{colors.BLUE}{colors.BOLD}import_serial job is running or has been done for:{colors.ENDC} {processing_folder}, please remove it if ou want to redo the job")
            elif self.output_dir == "Please select output folder":
                print(colors.BLUE + colors.BOLD + "Please specify a processing folder" + colors.ENDC)
            else:
                #Create processing folder if it is not exist
                if not os.path.isdir(processing_folder):
                    os.makedirs(processing_folder)
                #Check what type of unitcell information has been proveided
                if self.unitcell_type == "manual input":
                    unitcell_info = f"--spacegroup {self.spacegroup} --cell {self.unitcell_param}"
                elif self.unitcell_type == "unitcell file":
                    unitcell_info = f"--spacegroup {self.spacegroup} --cellfile {self.unitcell_file}"
                elif self.unitcell_type == "stream file":
                    unitcell_info = f"--streamfile {self.unitcell_file}"
                elif self.unitcell_type == "reference file":
                    unitcell_info = f"--reference {self.unitcell_file}"

                #prepare commands
                import_serial_command = f"import_serial --hklin {hkl_file} --half-dataset {hkl1_file} {hkl2_file} -w {self.wave_length} "\
                                        f"{unitcell_info} --project {hkl_name} {self.extra_option}"
                print(f"{colors.BOLD}Running import_serial jobs for {hkl_name}:{colors.ENDC} {import_serial_command}")
                subprocess.call(import_serial_command, cwd=processing_folder, shell=True)
                print(f"{colors.BOLD}{colors.GREEN}import_serial job finished for {hkl_name}, output at:{colors.ENDC} {processing_folder}")
        
    def run_import_serial(self):
        #check the hkl folder
        for line in self.hkl_folder:
            if glob.glob(line):
                for path in glob.glob(line):
                    abs_path = os.path.abspath(path)
                    hkl_dict = self.generate_hkl_dict(abs_path)
                    self.generate_jobs(hkl_dict)
            elif line == "":
                pass
            else:
                print(f"Some patialator folder not exist in: {line}, please check")
                        

