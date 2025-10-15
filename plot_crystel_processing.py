import re
import threading
import subprocess
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import os

"""Script to do real-time plot for CrystFEL data processing, using either slurm output of stream file
only works in a Linux environment

"""

class plot_crystfel_stat:
    def __init__(self, **kwargs):
        self.processing_dir = os.path.abspath(kwargs["processing_folder"])

    #get the value from either slurm or stream files
    #seems using tail in Linux will be much faster to get the last line...
    #will return a list with ["total image number", "hits number", "indexable number", "crystals number"]
    def get_value_slurm(slurmfiles:list):
        #searching format for re; search pattern[0] is entire text,
        #[1] is the total image number processed, [2] is number of hits, [3] is indexable, [4] is the number of crystals
        #or you can use match.groups()
        total_stat = [0, 0, 0, 0]
        search_pattern = re.compile(f"(\d+) images processed, (\d+) hits.*?(\d+) indexable.*?(\d+) crystals")
        for slurm_file in slurmfiles:
            line_num = 1
            last_lines = subprocess.check_output([f"tail", f"-n {str(line_num)}", f"{slurm_file}"], encoding="UTF-8").strip()
            match = search_pattern.search(last_lines[int(f"-{line_number}")])
            if match == None:
                line_num += 1
                last_lines = subprocess.check_output([f"tail", f"-n {str(line_num)}", f"{slurm_file}"], encoding="UTF-8").strip()
                match = search_pattern.search(last_lines[int(f"-{line_number}")])
            else:
                for i in enumerate(match.groups()):
                    total_stat[i[0]] = total_stat[i[0]] + i[1]

        return total_stat

    def get_value_stream(streamfiles:list):
        raise NotImplementedError
    
    def real_time_plot(self):
        raise NotImplementedError

    def non_realtime_plot(self):
        raise NotImplementedError

    def plot_stats(self):
        raise NotImplementedError

    






