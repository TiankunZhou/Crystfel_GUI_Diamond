from __future__ import absolute_import, division, print_function
from textwrap import dedent
import os
import subprocess
import numpy as np 
import glob
from crystfel_util import *

"""
create and submit the crystfel jobs
"""

#generate fie list, submission files and submit jobs
class Crystfel_processing:
    def __init__(self, **kwargs):
        self.file_format = kwargs["file_format"]
        self.data_dir = kwargs["data_dir"]
        self.processing_dir = kwargs["processing_dir"]
        self.sample_tag = kwargs["sample_tag"]
        self.cluster_option = kwargs["cluster_option"]
        self.cpu_number = kwargs["cpu_crystfel_processing"]
        self.geom = kwargs["geom"]
        self.unit_cell = kwargs["unit_cell"]
        self.extra_option = kwargs["extra_option"]
        self.cryst_path = kwargs["crst_path"]
        self.indexing_method = kwargs["indexing_method"]
        self.max_res = kwargs["max_res"]
        self.peak_algo = kwargs["peak_algo"]
        self.threshold = kwargs["threshold"]
        self.min_peaks = kwargs["min_peaks"]
        self.min_snr = kwargs["min_snr"]
        self.int_radius = kwargs["int_radius"]
    
    #generate the file list based on the files passed (e.g. *.format), return a list of file as str
    def generate_file_list(self, data_files:str):
        data_list = []

        if glob.glob(data_files):
            for i in glob.glob(data_files):
                data_list.append(i)
        else:
            print(f"data files: {data_files} do not exist, please check")
        
        #sort the list and convert it to a string with each file per line
        data_list.sort()
        data_string = "\n".join(data_list)
        return data_list, data_string
    
    #generate submission files and submit the job  
    def gen_and_sub_crystfel(self, crystfel_data:str, process_name:str):
        processing_folder = self.processing_dir + "/crystfel_processing/" + self.sample_tag + "/" + process_name
        submit_script = processing_folder + "/" + str("run_crystfrl_" + process_name + ".sh")
        condor_script = processing_folder + "/" + str("condor_crtstfel_" + process_name + ".sh") #this is only for condor at PAL-XFEL, not used yet
        phil_condor = processing_folder + "/" + "${1}" #only for condor jobs; currently not working
        data_list, data_string = self.generate_file_list(crystfel_data)
        data_list_file = processing_folder + "/" + str(process_name + "_data.lst")
        output_stream = processing_folder + "/" + str(process_name + ".stream")

        #stdout_dir = processing_folder + "/stdout" #Not needed for crystfel
        #print out job names
        print(colors.GREEN + colors.BOLD + "Submit CrystFEL jobs for: " + process_name + colors.ENDC)
        
        #check whether the data has been processed/ is processing
        if os.path.isdir(processing_folder) and os.path.isfile(submit_script):
            print(colors.BLUE + colors.BOLD + "dataset " + process_name 
                + " is processing or has been processed, please check the folder: " 
                + processing_folder + colors.ENDC)
        elif self.processing_dir == "Please select output folder":
            print(colors.BLUE + colors.BOLD + "Please specify a processing folder" + colors.ENDC)
        else:
            #create phil file based on gui settings:
            if not os.path.isdir(processing_folder):
                os.makedirs(processing_folder)
            #remove the old data list file in the folder
            if os.path.exists(data_list_file):
                os.remove(data_list_file)
            #generate data file
            write_to_file(data_list_file, data_string)
            #prepare crystfel processing commands
            crystfel_command = f"indexamajig -i {data_list_file} -o {output_stream} -g {self.geom} "\
                            f"-p {self.unit_cell} --peaks={self.peak_algo} --threshold={self.threshold} --min-peaks={self.min_peaks} "\
                            f"--min-snr={self.min_snr} --int-radius={self.int_radius} "\
                            f"--indexing={self.indexing_method} --max-res={self.max_res} "\
                            f"-j {self.cpu_number} {self.extra_option}"
            #self.processing_option example: --xgandalf-fast-execution --multi --mille 
            #Prepare submission file
            if self.cluster_option == "slurm Diamond":
                with open(submit_script, "a") as f:
                    f.write(dedent("""\
                                    #!/bin/bash
                                    #SBATCH --nodes=1
                                    #SBATCH --time=60:00:00                                    
                                    #SBATCH --partition=cs04r  \n"""))
                    f.write("#SBATCH --cpus-per-task=" + self.cpu_number + "\n")
                    f.write("#SBATCH --chdir " + processing_folder + "\n")
                    f.write("#SBATCH --job-name " + process_name + "\n" + "\n" + "\n")
                    f.write("module load crystfel" + "\n")
                    f.write(crystfel_command + "\n")
                print(f"submit jobs for: {data_list_file}")

                command = "sbatch " + submit_script
                print("Running: ", command)
                #shall=True can be dangerous, make sure no bad command in it. "module" can not be called with out shell=True
                subprocess.call(command, shell=True)
            
            #curre  ()tly not workig for other facilities
            elif self.cluster_option == "slurm EuXFEL":
                raise NotImplementedError
                # with open(submit_script, "a") as f:
                #     f.write(dedent("""\
                #                     #!/bin/bash
                #                     #SBATCH --partition=upex
                #                     #SBATCH --time=60:00:00                           # Maximum time requested
                #                     #SBATCH --nodes=1                               # Number of nodes
                #                     #SBATCH --output    dsp-%N-%j.out            # File to which STDOUT will be written
                #                     #SBATCH --error     dsp-%N-%j.err            # File to which STDERR will be written \n"""))
                #     f.write("#SBATCH --chdir " + processing_folder + "\n")
                #     f.write("#SBATCH --job-name " + process_name + "\n" + "\n" + "\n")                                                                 
                #     f.write("source /usr/share/Modules/init/bash \n")
                #     f.write("source " + self.dials_path + "\n")
                #     f.write(crystfel_command + "\n")
                # print(f"submit jobs for: {data_list_file}")

                # command = "sbatch " + submit_script
                # print("Running: ", command)
                #shall=True can be dangerous, make sure no bad command in it. "module" can not be called with out shell=True
                #subprocess.call(command, cwd=processing_folder, shell=True)
            
            #currently not workig for other facilities
            elif self.cluster_option == "slurm SwissFEL":
                raise NotImplementedError
                # with open(submit_script, "a") as f:
                #     f.write(dedent("""\
                #                     #!/bin/bash
                #                     #SBATCH --ntasks=1
                #                     #SBATCH --cpus-per-task=32                          
                #                     #SBATCH -p day \n"""))
                #     f.write("#SBATCH --chdir " + processing_folder + "\n")
                #     f.write("#SBATCH --job-name " + process_name + "\n" + "\n" + "\n")  
                #     f.write("source " + self.dials_path + "\n")
                #     f.write(crystfel_command + "\n")
                # print(f"submit jobs for: {data_list_file}")

                # command = "sbatch " + submit_script
                # print("Running: ", command)
                #shall=True can be dangerous, make sure no bad command in it. "module" can not be called with out shell=True
                #subprocess.call(command, cwd=processing_folder, shell=True)

            #currently not workig for other facilities
            elif self.cluster_option == "condor":
                raise NotImplementedError
                # with open(submit_script, "a") as f1:
                #     f1.write("#!/bin/bash" + "\n")
                #     f1.write("source " + self.dials_path + "\n")
                #     f1.write("dials.stills_process " + data_files + " " + phil_condor + " mp.nproc=20 " + "\n")
                # with open(condor_script, "a") as f2:
                #     f2.write("request_cpus = 20 " + "\n")
                #     f2.write("request_memory = 20000M " + "\n")
                #     f2.write("executable = " + submit_script + "\n")
                #     f2.write("arguments = input.phil" + "\n")
                #     f2.write("Requirements = (Machine != \"pal-wn1004.sdfarm.kr\") " + "\n")
                #     f2.write("log = " + process_name + ".log" + "\n")
                #     f2.write("error = " + process_name + ".err" + "\n")
                #     f2.write("output = " + process_name + ".out" + "\n")
                #     f2.write("queue" + "\n")
                
                # command = "condor_submit " + "-batch-name " + process_name + " " + condor_script
                # print(f"submit jobs for: {data_list_file}")
                #create processing folder and generate the required files for the job submission
                #subprocess.call(command, cwd=processing_folder, shell=True)

    def run_crystfel_job(self):
        for line in self.data_dir:
            if glob.glob(line):
                for path in glob.glob(line):
                    data_name = path.strip("\n").split("/")
                    if os.path.isdir(path):
                        if not data_name[-1]:
                            print('make sure there is no "/" at the end of the file path')
                            break
                        else:
                            if self.file_format == "cbf":
                                data_files = f"{path}/*.cbf"
                            elif self.file_format == "h5 master":
                                data_files = f"{path}/master.h5"
                            elif self.file_format == "h5 pal":
                                data_files = f"{path}/*.h5"
                            elif self.file_format == "diamond h5":
                                data_files = f"{path}/*_0*.h5"
                            elif self.file_format == "diamond nxs":
                                data_files = f"{path}/*.nxs"
                            else:
                                print("Unknown format, please check")
                                break
                            data_tag = data_name[-1]
                            self.gen_and_sub_crystfel(data_files, data_tag)
                    else:
                        print(f"data path: {path} is not a folder")
            elif line == "":
                pass
            else:
                print(f"Some data folder not exist in: {line}, please check")





