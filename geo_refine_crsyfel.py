from __future__ import absolute_import, division, print_function
from textwrap import dedent
from crystfel_util import *
import os
import subprocess
import sys
from pathlib import Path
import numpy as np 
import glob
from crystfel_util import colors

"""
Need to module load crystfel to enable align_detector

"""


class Geo_refine_crystfel:
    def __init__(self, **kwargs):
        self.old_geom = kwargs["old_geom"]
        self.mille_path = kwargs["mille_path"]
        self.output_dir = kwargs["output_dir"]
        self.extra_options = kwargs["extra_options"]
        self.tag_geo = kwargs["tag_geo"]

    def geo_refine(self):
        #command is align_detector -g OLD_GEOM -o NEW_GEOM mille_data* --camera-length
        abs_old_geom = os.path.abspath(self.old_geom)
        output_dir = f"{self.output_dir}/geo_refinement/{self.tag_geo}"
        abs_output_dir = os.path.abspath(output_dir)
        new_geom = f"{abs_output_dir}/refined_geo_{self.tag_geo}.geom"
        abs_mille_path = os.path.abspath(self.mille_path)
        mille_files = f"{abs_mille_path}/mille-data*"

        #check whether new geo file exists
        if os.path.isfile(new_geom):
            print(colors.BLUE + colors.BOLD + "Refined Geometry file: " + new_geom 
                + " has been created, please check" + colors.ENDC)
        elif self.output_dir == "Please select output folder":
            print(colors.BLUE + colors.BOLD + "Please specify a processing folder" + colors.ENDC)
        else:
            #check the output folder
            if not os.path.isdir(abs_output_dir):
                os.makedirs(abs_output_dir)            
            #check input files
            mille_file_list = glob.glob(mille_files)
            if os.path.isfile(abs_old_geom) and Path(abs_old_geom).suffix == ".geom" and len(mille_file_list) != 0:
                geo_refine_command = f"align_detector -g {abs_old_geom} -o {new_geom} {mille_files} {self.extra_options}"
                print(f"Geometry refinement with command: {geo_refine_command}")
                #run the command
                subprocess.call(geo_refine_command, cwd=abs_output_dir, shell=True)
            elif not os.path.isfile(abs_old_geom) or Path(abs_old_geom).suffix != ".geom":
                print(colors.RED + colors.BOLD + "Old geometry file : " + abs_old_geom 
                + " does not exist or it is in wrong format: " + Path(abs_old_geom).suffix + ", please check" + colors.ENDC)
            elif len(mille_file_list) == 0:
                print(colors.RED + colors.BOLD + "No mille file in : " + abs_mille_path
                + " please check" + colors.ENDC)
















