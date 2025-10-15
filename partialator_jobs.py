from __future__ import absolute_import, division, print_function
from textwrap import dedent
from crystfel_util import *
import os
import subprocess
import sys
from pathlib import Path
import glob
from crystfel_util import colors

"""
create and submit partialator jobs to merge the crysfel data(s)
"""

class Creatre_and_submit_partialator():
    def __init__(self, **kwargs):
        self.processing_dir = kwargs["processing_dir"]
        self.stream_dir = kwargs["stream_dir"]
        self.cryst_path = kwargs["crst_path"]
        self.sample_tag = kwargs["sample_tag"]
        self.cluster_option = kwargs["cluster_option"]
        #self.stream_file = kwargs["stream_file"]
        self.merge_streams = kwargs["merge_streams"]
        self.extra_option = kwargs["extra_options"]
        self.resolution = kwargs["resolution"]
        self.symmetry = kwargs["symmetry"]
        self.merging_model = kwargs["merging_model"]
        self.iterations = kwargs["iterations"]
        self.odd_even = kwargs["odd_even"]
        self.cpu_partialator = kwargs["cpu_partialator"]
        
    def gen_and_sub_partialator(self, stream_file:str, process_name:str, odd_even_file = None):
        processing_folder = self.processing_dir + "/partialator_jobs/" + process_name 
        submit_script = processing_folder + "/" + str("run_partialator_" + process_name + ".sh")
        condor_script = processing_folder + "/" + str("condor_partialator_" + process_name + ".sh") #this is only for condor at PAL-XFEL, not used yet
        phil_condor = processing_folder + "/" + "${1}" #only for condor jobs; currently not working
        output_prefix = processing_folder + "/" + process_name
        output_hkl = output_prefix + ".hkl"

        #stdout_dir = processing_folder + "/stdout" #Not needed for crystfel
        print(colors.GREEN + colors.BOLD + "Submit partialator jobs for: " + process_name + colors.ENDC)
        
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
            #remove the old hkl file in the folder
            if os.path.exists(output_hkl):
                os.remove(output_hkl)
            #prepare partialator processing commands
            if odd_even_file == None:
                partialator_command = f"partialator -i {stream_file} -o {output_hkl} -y {self.symmetry} "\
                                    f"--model={self.merging_model} --iterations={self.iterations} "\
                                    f"-j {self.cpu_partialator} {self.extra_option}"
                
                # export_stats_command = f"compare_hkl {output_hkl}[12] -p {self.unit_cell_partialator} --highres=${self.resolution_stat} -y {self.symmetry} --fom=Rsplit --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}_rsplit.dat \n"\
                #                     f"check_hkl -i {output_hkl} -p {self.unit_cell_partialator} --highres=${self.resolution_stat} -y {self.symmetry} --nshells=20 --lowres={self.resolution_stat} --shell-file={output_prefix}_multi.dat \n"\
                #                     f"compare_hkl {output_hkl}[12] -p {self.unit_cell_partialator} --highres=${self.resolution_stat} -y {self.symmetry} --fom=cc --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}_cc.dat \n"
               
                # export_mtz  = f"get_hkl -i {output_prefix}.hkl -o {output_prefix}.mtz -p {self.unit_cell_partialator} --output-format=mtz"
            else:
                partialator_command = f"partialator -i {stream_file} -o {output_hkl} --custom-split={odd_even_file} -y {self.symmetry} "\
                                    f"--model={self.merging_model} --iterations={self.iterations} "\
                                    f"-j {self.cpu_partialator} {self.extra_option}"
                
                # export_stats_command = f"compare_hkl {output_hkl}[12] -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --fom=Rsplit --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}_rsplit.dat \n"\
                #                     f"check_hkl -i {output_hkl} -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --nshells=20 --lowres={self.resolution_stat} --shell-file={output_prefix}_multi.dat \n"\
                #                     f"compare_hkl {output_hkl}[12] -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --fom=cc --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}_cc.dat \n\n"\
                #                     f"compare_hkl {output_prefix}-odd.hkl -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --fom=Rsplit --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}-odd_rsplit.dat \n"\
                #                     f"check_hkl -i {output_prefix}-odd.hkl -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --nshells=20 --lowres={self.resolution_stat} --shell-file={output_prefix}-odd_multi.dat \n"\
                #                     f"compare_hkl {output_prefix}-odd.hkl[12] -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --fom=cc --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}-odd_cc.dat \n\n"\
                #                     f"compare_hkl {output_prefix}-even.hkl[12] -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --fom=Rsplit --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}-even_rsplit.dat \n"\
                #                     f"check_hkl -i {output_prefix}-even.hkl -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --nshells=20 --lowres={self.resolution_stat} --shell-file={output_prefix}-even_multi.dat \n"\
                #                     f"compare_hkl {output_prefix}-even.hkl[12] -p {self.unit_cell_partialator} --highres={self.resolution_stat} -y {self.symmetry} --fom=cc --lowres={self.resolution_stat} --nshells=20 --shell-file={output_prefix}-even_cc.dat \n"                
                
                # export_mtz = f"get_hkl -i {output_prefix}.hkl -o {output_prefix}.mtz -p {self.unit_cell_partialator} --output-format=mtz \n"\
                #                     f"get_hkl -i {output_prefix}-odd.hkl -o {output_prefix}.mtz -p {self.unit_cell_partialator} --output-format=mtz \n"\
                #                     f"get_hkl -i {output_prefix}-even.hkl -o {output_prefix}.mtz -p {self.unit_cell_partialator} --output-format=mtz \n"
            #self.partialartor_option example: partialator -i /dls/i24/data/2025/mx39247-15/processing/Tiankun/crystfel/combine_stream/tdo_abcdefghi/tdo_abcdefghi.stream \
            # -o /dls/i24/data/2025/mx39247-15/processing/Tiankun/crystfel/merging/tdo\
            # _abcdefghi/tdo_abcdefghi.hkl -y mmm --model=xsphere --iterations=2 -j 20
            #Prepare submission file
            if self.cluster_option == "slurm Diamond":
                with open(submit_script, "a") as f:
                    #write cluster settings
                    f.write(dedent("""\
                                    #!/bin/bash
                                    #SBATCH --nodes=1
                                    #SBATCH --time=60:00:00                                    
                                    #SBATCH --partition=cs04r  \n"""))
                    f.write("#SBATCH --cpus-per-task=" + self.cpu_partialator + "\n")
                    f.write("#SBATCH --chdir " + processing_folder + "\n")
                    f.write("#SBATCH --job-name " + "par_" + process_name + "\n" + "\n" + "\n")
                    f.write(self.cryst_path + "\n")
                    f.write(partialator_command + "\n")

                print(f"submit partialator jobs for: {process_name}")

                command = "sbatch " + submit_script
                print("Running: ", command)
                #shall=True can be dangerous, make sure no bad command in it. "module" can not be called with out shell=True
                subprocess.call(command, cwd=processing_folder, shell=True)
            
            #currently not workig for other facilities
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
                #     f.write("#SBATCH --cpus-per-task=" + self.cpu_partialator + "\n")
                #     f.write("#SBATCH --chdir " + processing_folder + "\n")
                #     f.write("#SBATCH --job-name " + process_name + "\n" + "\n" + "\n")                                                                 
                #     f.write("source /usr/share/Modules/init/bash \n")
                #     f.write(self.cryst_path + "\n")
                #     f.write(partialator_command + "\n")
                # print(f"submit jobs for: {process_name}")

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
                #     f.write(self.cryst_path + "\n")
                #     f.write(partialator_command + "\n")
                # print(f"submit jobs for: {process_name}")

                # command = "sbatch " + submit_script
                # print("Running: ", command)
                #shall=True can be dangerous, make sure no bad command in it. "module" can not be called with out shell=True
                #subprocess.call(command, cwd=processing_folder, shell=True)

            #currently not workig for other facilities
            elif self.cluster_option == "condor":
                raise NotImplementedError
                # with open(submit_script, "a") as f1:
                #     f1.write("#!/bin/bash" + "\n")
                #     f1.write(self.cryst_path + "\n")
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
                # print(f"submit jobs for: {process_name}")
                #create processing folder and generate the required files for the job submission
                #subprocess.call(command, cwd=processing_folder, shell=True)

    #generate a stream file list with ABS path of stream files
    def generate_stream_list(self):
        stream_file_list = []
        for line in self.stream_dir:
            if glob.glob(line):
                for path in glob.glob(line):
                    abs_path = os.path.abspath(path)
                    if os.path.isdir(abs_path):
                        stream_file = glob.glob(f"{abs_path}/*.stream")
                        if len(stream_file) == 1:
                            stream_file_list.append(stream_file[0])
                        elif len(stream_file) == 0:
                            print(f"No stream file in path: {abs_path}, please check")
                        else:
                            print(f"There are more than one stream files in the folder: {abs_path}, adding all of them to the list")
                            for i in stream_file:
                                stream_file_list.append(i)
                    elif os.path.isfile(abs_path):
                        if Path(abs_path).suffix == ".stream":
                            stream_file_list.append(abs_path)
                        else:
                            print(f"Input file: {abs_path} is not a stream file, please check")
            elif line == "":
                pass
            else:
                print(f"Some stream folder/file does not exist in: {line} please check")

        return stream_file_list

    def run_partialator(self):
        stream_files = self.generate_stream_list()
        #print(stream_files)
        #if we need to merge several stream files
        if self.merge_streams == "yes":
            merged_file_dir = f"{self.processing_dir}/merged_stream/{self.sample_tag}"
            merged_file_path = f"{merged_file_dir}/{self.sample_tag}.stream"
            #create the merged file and get the abs path
            if not os.path.isdir(merged_file_dir):
                os.makedirs(merged_file_dir)
            abs_path_merged_file = merge_files(stream_files, merged_file_path)
            #check odd and even
            if self.odd_even == "yes":
                split_file_path = create_split(abs_path_merged_file)
                process_name = f"{self.sample_tag}_odd_even"
                self.gen_and_sub_partialator(abs_path_merged_file, process_name, odd_even_file=split_file_path)
            elif self.odd_even == "no":
                self.gen_and_sub_partialator(abs_path_merged_file, self.sample_tag)

       #if we do not need to merge the file
        elif self.merge_streams == "no":
            for stream_file in stream_files:
                #whether stream file exists should be checked in the generate_stream_list
                if os.path.isfile(stream_file):
                    file_name = Path(stream_file).stem
                    if self.odd_even == "yes":
                        process_name = f"{file_name}_odd_even"
                        split_file_path = create_split(stream_file)
                        self.gen_and_sub_partialator(stream_file, process_name, odd_even_file=split_file_path)
                    elif self.odd_even == "no":
                        self.gen_and_sub_partialator(stream_file, file_name)

                else:
                    print(f"stream file: {stream_file} does not exist, please check")







