import tkinter as tk
from tkinter import ttk
from textwrap import dedent
import crystfel_util as C_util
from processing_crystfel import Crystfel_processing as C_processing
from partialator_jobs import Creatre_and_submit_partialator as P_jobs
from geo_refine_crsyfel import Geo_refine_crystfel as Geo_refine
from import_serial_jobs import Create_and_submit_import_serial as Is_jobs
from tkinter import filedialog #for folder selection
import os
from crystfel_util import colors
import subprocess

"""
This is a gui for submit Crystfel jobs at DLS and/or other slurm systems
may need python 3.8 or later
recommend to use dials.python to start the gui
Or you can also try to use your own python environment
"""

#Functions for select folder
#Selecet dir and put the absolute path to the entry
def select_folder(entry:str):
  folder_path = filedialog.askdirectory()
  if folder_path:
    entry.delete(0, tk.END)  # Clear the Entry
    entry.insert(0, folder_path)
  else:
    print("No folder selected")

#Select/show contented folder in the selected folder
def folder_content_folder(listbox:str):
  folder_path = filedialog.askdirectory()  # Open a folder selection dialog
  if folder_path:
    listbox.delete(1.0, tk.END)  # Clear the Listbox
    for item in os.listdir(folder_path):
      full_path = os.path.join(folder_path, item)
      if os.path.isdir(full_path):
        folders = f"{full_path}\n"
        listbox.insert(tk.END, folders)  # Insert folder contents (folder) into Listbox
  else:
    print("No folder selected")

#add single folder in text box
def add_folder_textbox(listbox:str):
  folder_path = filedialog.askdirectory()
  if folder_path:
    #listbox.delete(1, tk.END)  # Clear the Entry
    listbox.insert(tk.END, f"{folder_path}\n")
  else:
    print("No folder selected")

#Select/show contented file in the selected folder in text box:
def folder_content_file(listbox:str):
  folder_path = filedialog.askdirectory()  # Open a folder selection dialog
  if folder_path:
    listbox.delete(1.0, tk.END)  # Clear the Listbox
    for item in os.listdir(folder_path):
      full_path = os.path.join(folder_path, item)
      if os.path.isfile(full_path):
        files = f"{full_path}\n"
        listbox.insert(tk.END, files)  # Insert folder contents (files) into Listbox
  else:
    print("No folder selected")

#Select/show contented file in the selected folder as drop down menu:
def folder_content_file_drop():
  listfile = []
  folder_path = filedialog.askdirectory()  # Open a folder selection dialog
  if folder_path:
    listbox.delete(1.0, tk.END)  # Clear the Listbox
    for item in os.listdir(folder_path):
      full_path = os.path.join(folder_path, item)
      if os.path.isfile(full_path):
        files = f"{full_path}\n"
        return listfile # return the file list for drop down menu
  else:
    print("No folder selected")

#Select one file:
def select_file(entry:str):
  file_path = filedialog.askopenfilename()
  if file_path:
    entry.delete(0, tk.END)  # Clear the Entry
    entry.insert(0, file_path)
  else:
    print("No files selected.")


#set up the gui
class MainGUI(tk.Tk):
    def __init__(self):
        tk.Tk.__init__(self) #this is important, call super class ' __init__'
        self.frame = None
        Tabs(self).pack(fill='both', expand=True) #pack tabs from class tab, with fill='both', expand=True, it will allow changing of the widget
        self.title("CrystFEL job submission and monitor GUI")
        self.resizable(True, True)
        #default size if the gui, can be changed if it is too small
        self.geometry("1800x900")

#set up tabs
class Tabs(tk.Frame):
  def __init__(self, master):
    tk.Frame.__init__(self, master)
    self.notebook = ttk.Notebook(self)

    #set up tabs using classes below; orders is very important, or it will not work
    self.Config = Config(self.notebook)
    self.Crstfel_process = Crstfel_process(self.notebook, self.Config.cluster_option, self.Config.file_format_option, self.Config.crystfel_path, \
                                         self.Config.output_dir, self.Config.cpu_crystfel_processing)
    self.Plot_crystfel = Plot_crystfel(self.notebook)
    self.Geo = Geo(self.notebook, self.Config.output_dir)
    self.Ambigator = Ambigator(self.notebook, self.Config.output_dir)
    self.Partialator = Partialator(self.notebook, self.Config.cluster_option, self.Config.crystfel_path, self.Config.output_dir, self.Config.cpu_crystfel_partialator)
    self.Import_serial= Import_serial(self.notebook, self.Config.output_dir)
    #self.plot_partialator = plot_partialator(self.notebook)

    #add tabs to the gui
    self.notebook.add(self.Config, text="Settings") 
    self.notebook.add(self.Crstfel_process, text="Crystfel_process")
    self.notebook.add(self.Plot_crystfel, text="Plot_crystfel")
    self.notebook.add(self.Geo, text="Geometry refinement")
    self.notebook.add(self.Ambigator, text="Ambigator")
    self.notebook.add(self.Partialator, text="Partialator")
    self.notebook.add(self.Import_serial, text="Import_serial jobs")
    #self.notebook.add(self.plot_merging, text="Merging statistics")

    self.notebook.pack(fill='both', expand=True) #pack tabs, with fill='both', expand=True, it will allow changing of the widget


#config/setting page
class Config(tk.Frame):
  def __init__(self, master):
    tk.Frame.__init__(self, master)

    #General gui settings
    tk.Label(self, text="General GUI settings", font=("Arial", 18)).grid(row=0, column=1, padx=(50, 0), pady=(0, 20), sticky="EW")
    
    #file format
    tk.Label(self, text="File format", font=("Arial", 15)).grid(row=1, column=1, sticky="EW")
    file_format_list = ["cbf", "h5 master", "h5 pal", "diamond h5", "diamond nxs"]
    file_format = tk.StringVar(self)
    file_format.set("Select file format")
    file_format_choice = tk.OptionMenu(self, file_format, *file_format_list, command = lambda selected: C_util.read_option("Data format selected", file_format.get())).grid(row=2, column=1, pady=(0, 10))

    #cluster option
    tk.Label(self, text="Cluster option", font=("Arial", 15)).grid(row=3, column=1, sticky="EW")
    cluster_option_list = ["slurm Diamond", "slurm EuXFEL", "slurm SwissFEL", "condor"]
    cluster_option = tk.StringVar(self)
    cluster_option.set("slurm Diamond")
    cluster_choice = tk.OptionMenu(self, cluster_option, *cluster_option_list, command = lambda selected: C_util.read_option("Cluster settings", cluster_option.get())).grid(row=4, column=1, pady=(0, 10))

    #dials source file location
    tk.Label(self, text="CrystFEL path", font=("Arial", 15)).grid(row=5, column=1, sticky="EW")
    crystfel_source_path = tk.Entry(self, width=60, font=("Aria", 15), justify="center")
    crystfel_source_path.insert(0, "module load crystfel")
    crystfel_source_path.grid(row=6, column=1, pady=(0, 10), sticky="EW")

    #select number of cpus required for Diamond slurm - processing
    tk.Label(self, text="Number of cpu per crystfel processing task, max is 32 for DLS", font=("Arial", 15)).grid(row=7, column=1, sticky="EW")
    cpu_crystfel_processing = tk.Entry(self, width=30, font=("Aria", 15), justify="center")
    cpu_crystfel_processing.insert(0, "32")
    cpu_crystfel_processing.grid(row=8, column=1, pady=(0, 10), sticky="EW")

    #select number of cpus required for Diamond slurm - scaling and merging
    tk.Label(self, text="Number of cpu per partialator task, max is 32 for DLS", font=("Arial", 15)).grid(row=9, column=1, sticky="EW")
    cpu_crystfel_partialator = tk.Entry(self, width=30, font=("Aria", 15), justify="center")
    cpu_crystfel_partialator.insert(0, "20")
    cpu_crystfel_partialator.grid(row=10, column=1, pady=(0, 10), sticky="EW")

    #Overall data processing and scaling/merging settings
    tk.Label(self, text="Output settings", font=("Arial", 18)).grid(row=0, column=2, padx=(75, 0), pady=(0, 20), sticky="EW")
    
    #out put directory
    tk.Label(self, text="Output directory", font=("Arial", 15)).grid(row=1, column=2, padx=(75, 0), sticky="EW")
    output_dir = tk.Entry(self, width=60, font=("Aria", 15), justify="center")
    output_dir.insert(0, "Please select output folder")
    output_dir.grid(row=2, column=2, padx=(75, 0), pady=(0, 10), sticky="EW")
    
    # add button for selectiong folder and display it in the Entry
    tk.Button(self, text="select folder", width =12, height=1,font=("Arial", 12), command = lambda:select_folder(output_dir)).grid(row=2, column=3, padx=(10, 0), pady=(0, 10), sticky="W")

    #give weight to extra columns, to make the widgets at the center
    self.grid_columnconfigure([0, 4], weight=1)
    self.grid_columnconfigure([1, 2, 3], weight=4)
 
    #make the options available to other classes
    self.cluster_option = cluster_option
    self.file_format_option = file_format
    self.crystfel_path = crystfel_source_path
    self.cpu_crystfel_processing = cpu_crystfel_processing
    self.cpu_crystfel_partialator = cpu_crystfel_partialator
    self.output_dir = output_dir


#CrystFEL processing tab
class Crstfel_process(tk.Frame):
  def __init__(self, master, cluster_option, file_format, crystfel_path, output_dir, cpu_processing):
    tk.Frame.__init__(self, master)
    #Processing settings
    tk.Label(self, text="CrystFEL Processing Settings", font=("Arial", 18)).grid(row=0, column=1, pady=(0, 15), sticky="EW")
    
    #reference geometry:
    tk.Label(self, text="Geometry file path", font=("Arial", 15)).grid(row=1, column=1, sticky="EW")
    geom_file = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    geom_file.grid(row=2, column=1, pady=(0, 10), sticky="ew")
    tk.Button(self, text="select geometry", width =12, height=1,font=("Arial", 12), command = lambda:select_file(geom_file)).grid(row=2, column=2, padx=(5, 0), pady=(0, 10), sticky="W")
    
    #Unit cell file path
    tk.Label(self, text="Unit cell file path", font=("Arial", 15)).grid(row=3, column=1, sticky="ew")
    unit_cell_file = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    unit_cell_file.grid(row=4, column=1, pady=(0, 10), sticky="ew")
    tk.Button(self, text="select unit cell file", width =12, height=1,font=("Arial", 12), command = lambda:select_file(unit_cell_file)).grid(row=4, column=2, padx=(5, 0), pady=(0, 10), sticky="W")
   
    #max resolution
    tk.Label(self, text="Max resolution", font=("Arial", 15)).grid(row=5, column=1, sticky="ew")
    max_res= tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    max_res.insert(0, "1200")
    max_res.grid(row=6, column=1, pady=(0, 10), sticky="ew")
    
    #peak searching algorithm
    tk.Label(self, text="Peak algorithms", font=("Arial", 15)).grid(row=7, column=1, sticky="ew")
    peak_algo_list = ["peakfinder8", "peakfinder9"]
    peak_algo = tk.StringVar(self)
    peak_algo.set("peakfinder8")
    peak_algo_choice = tk.OptionMenu(self, peak_algo, *peak_algo_list, command = lambda selected: C_util.read_option("Peak finder option", peak_algo.get())).grid(row=8, column=1, pady=(0, 10))
    
    #peak threshold
    tk.Label(self, text="Peak threshold", font=("Arial", 15)).grid(row=9, column=1, sticky="ew")
    threshold = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    threshold.insert(0, "3")
    threshold.grid(row=10, column=1, pady=(0, 10), sticky="ew")
   
    #min pixels per peak
    tk.Label(self, text="Min pixels per peak", font=("Arial", 15)).grid(row=11, column=1, sticky="ew")
    min_peaks = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    min_peaks.insert(0, "2")
    min_peaks.grid(row=12, column=1, pady=(0, 10), sticky="ew")
    
    #min snr
    tk.Label(self, text="Min snr", font=("Arial", 15)).grid(row=13, column=1, sticky="ew")
    min_snr = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    min_snr.insert(0, "5")
    min_snr.grid(row=14, column=1, pady=(0, 10), sticky="ew")
    
    #indexing methods
    tk.Label(self, text="Indexing method", font=("Arial", 15)).grid(row=15, column=1, sticky="ew")
    indexing_method_list = ["xgandalf", "dirax", "mosflm", "asdf", "felix", "xds", "taketwo", "pinkIndexer"]
    indexing_method = tk.StringVar(self)
    indexing_method.set("xgandalf")
    #the "selected" is mandatory or it will give error
    indexing_method_choice = tk.OptionMenu(self, indexing_method, *indexing_method_list, command = lambda selected: C_util.read_option("indexer option", indexing_method.get())).grid(row=16, column=1, pady=(0, 10))

    #indexing radius
    tk.Label(self, text="Indexing radius", font=("Arial", 17)).grid(row=17, column=1, sticky="ew")
    int_radius = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    int_radius.insert(0, "2,3,4")
    int_radius.grid(row=18, column=1, pady=(0, 10), sticky="ew")
   
    # Extra phil file settings
    tk.Label(self, text="Extra phil file settings", font=("Arial", 15)).grid(row=19, column=1, sticky="ew")
    extra_option = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    extra_option.insert(0, "--xgandalf-fast-execution --multi --mille")
    extra_option.grid(row=20, column=1, sticky="ew")

    #data dir and sample tag
    tk.Label(self, text="Select data dir and sample tag", font=("Arial", 18)).grid(row=0, column=3, columnspan=2, padx=(5, 0), pady=(0, 15), sticky="ew")
    
    #data dir
    tk.Label(self, text="Data dir stills", font=("Arial", 15)).grid(row=1, column=3, columnspan=2, padx=(5, 0), sticky="ew")
    data_folder_stills = tk.Text(self, width=60, height=25, font=("Aria", 15))
    data_folder_stills.grid(row=3, column=3, rowspan=16, columnspan=2, padx=(5, 0), pady=(0, 10), sticky="ew")
    
    #select data dir
    tk.Button(self, text="Select all sub-folder(s)", width =16, height=1,font=("Arial", 12), command = lambda:folder_content_folder(data_folder_stills)).grid(row=2, column=3, padx=(5, 0), pady=(0, 5))
    tk.Button(self, text="Add a single folder", width =16, height=1,font=("Arial", 12), command = lambda: add_folder_textbox(data_folder_stills)).grid(row=2, column=4, padx=(5, 0), pady=(0, 5))
    
    #scroll bar data dir
    scroll= tk.Scrollbar(self, orient="vertical", width=20, elementborderwidth=3, command=data_folder_stills.yview)
    scroll.grid(row=3, column=5, rowspan=16, padx=(0, 20), pady=(0, 10), sticky="wns")
    data_folder_stills['yscrollcommand'] = scroll.set
    
    #Sample tags
    tk.Label(self, text="Sample tag", font=("Arial", 15)).grid(row=20, column=3, columnspan=2, padx=(5, 0), sticky="ew")
    sample_tag = tk.Entry(self, width=60, font=("Aria", 15), justify="center")
    sample_tag.grid(row=21, column=3, padx=(5, 0), pady=(0, 10), columnspan=2, sticky="ew")
    
    #give weight to extra columns, to make the widgets at the center
    self.grid_columnconfigure([0, 2, 4, 5, 6], weight=1)
    self.grid_columnconfigure([1, 3], weight=4)
    
    #buttons for job submission
    tk.Button(self, text="Submit job", width =12, height=3,font=("Arial", 12), command = lambda: C_processing(file_format=file_format.get(), \
    data_dir=data_folder_stills.get("1.0","end").splitlines(), processing_dir=output_dir.get(), sample_tag=sample_tag.get(), cluster_option=cluster_option.get(), \
    geom=geom_file.get(), max_res=max_res.get(), threshold=threshold.get(), int_radius=int_radius.get(), peak_algo=peak_algo.get(), \
    min_peaks=min_peaks.get(), unit_cell=unit_cell_file.get(), min_snr=min_snr.get(), cpu_crystfel_processing=cpu_processing.get(), \
    extra_option=extra_option.get(), indexing_method=indexing_method.get(), crst_path=crystfel_path.get()).run_crystfel_job()).grid(row=22, column=1, columnspan=1, pady=20)


#CrystFEL processing result plotting tab
class Plot_crystfel(tk.Frame):
  def __init__(self, master):
    tk.Frame.__init__(self, master)
    tk.Label(self, text="Not working Yet \n(UC only works when processing finished)\nChoose the folder that contains \"debug\" folder", \
             font=("Arial", 18)).grid(row=0, column=2, pady=(0, 15))
    
    #select/show the processing folder
    check_dir = tk.Text(self, width=90, height=25, font=("Aria", 15))
    check_dir.grid(row=2, column=1, columnspan=3, pady=(0, 10), sticky="ew")
    
    #select button
    tk.Button(self, text="Select all data \nprocessing sub-folder(s)", width =18, height=2,font=("Arial", 12), \
              command = lambda:folder_content_folder(check_dir)).grid(row=1, column=1, padx=(5, 0), pady=(0, 5), sticky="e")
    tk.Button(self, text="Add a data \nprocessing folder", width =18, height=2,font=("Arial", 12), \
              command = lambda: add_folder_textbox(check_dir)).grid(row=1, column=2, padx=(5, 0), pady=(0, 5), sticky="e")
    
    #scroll bar 
    scroll= tk.Scrollbar(self, orient="vertical",  width=20, elementborderwidth=3, command=check_dir.yview)
    scroll.grid(row=2, column=4, padx=(0, 20), pady=(0, 10), sticky="wns")
    check_dir['yscrollcommand'] = scroll.set
  
    #Choose plot data one-by-one or stack
    tk.Label(self, text="Plot option, recommend stack", font=("Arial", 15)).grid(row=3, column=1)
    option_list = ["single", "stack"]
    plot_name = tk.StringVar(self)
    plot_name.set("stack")
    plot_option = tk.OptionMenu(self, plot_name, *option_list, command = lambda selected: plot.read_option(plot_name.get()))
    plot_option.grid(row=4, column=1, pady=(0, 25))

    #whether real-time plot
    tk.Label(self, text="Real-time plot, ONLY for BAR, ONE JOB per GUI, recommend for small dataset", font=("Arial", 12)).grid(row=3, column=3)
    realtime_plot_option_list = ["yes", "no"]
    realtime_plot = tk.StringVar(self)
    realtime_plot.set("no")
    realtime_plot_option = tk.OptionMenu(self, realtime_plot, *realtime_plot_option_list, command = lambda selected: plot.read_realtime(realtime_plot.get()))
    realtime_plot_option.grid(row=4, column=3, pady=(0, 25))

    #give weight to extra columns, to make the widgets at the center
    self.grid_columnconfigure([0, 4], weight=1)
    self.grid_columnconfigure([1, 2, 3], weight=4)

    #plot options and buttons
    tk.Button(self, text="Plot dot", width =16, height=2,font=("Arial", 12), \
              command = lambda: plot.dot(plot_name.get(), check_dir.get("1.0","end").splitlines(), realtime_plot.get())).grid(row=5, column=1, pady=(0, 5)) #convert text to a list
    tk.Button(self, text="Plot bar", width =16, height=2,font=("Arial", 12), \
              command = lambda: plot.bar(plot_name.get(), check_dir.get("1.0","end").splitlines(), realtime_plot.get())).grid(row=5, column=2, pady=(0, 5))
    tk.Button(self, text="uc plot", width =16, height =2,font=("Arial", 12), \
              command = lambda: uc_plot(check_dir.get("1.0","end").splitlines(), plot_name.get()).plot_uc()).grid(row=5, column=3, pady=(0, 5))


#Geo refinement for crysfel
class Geo(tk.Frame):
  def __init__(self, master, output_dir):
    tk.Frame.__init__(self, master)
    
    #set title
    tk.Label(self, text="Geometry refinementm run at login node\nDo not touch the GUI when job is running", font=("Arial", 18)).grid(row=0, column=1, pady=(0, 15))

    #select processing folder
    tk.Label(self, text="Select old geometry file", font=("Arial", 15)).grid(row=1, column=1, pady=(0, 10))
    old_geom_file = tk.Entry(self, width=90, font=("Aria", 15), justify="center")
    old_geom_file.grid(row=2, column=1, pady=(0, 25), sticky=("we"))
    #Select file button for old geom
    tk.Button(self, text="Select old geom file", width =18, height=1,font=("Arial", 15), \
              command = lambda: select_file(old_geom_file)).grid(row=2, column=2, padx=(5, 0), pady=(0, 25), sticky="w")

    #path to mille files
    tk.Label(self, text="Mille file folder, make sure you have processed the data with --mille option", font=("Arial", 15)).grid(row=3, column=1, pady=(0, 10))
    mille_file_folder = tk.Entry(self, width=90, font=("Aria", 15), justify="center")
    mille_file_folder.grid(row=4, column=1, pady=(0, 25), sticky=("we"))
    #Select One folder od mille files
    tk.Button(self, text="Select mille file folder", width=18, height=1, font=("Arial", 15),\
              command = lambda: select_folder(mille_file_folder)).grid(row=4, column=2, padx=(5, 0), pady=(0, 25), sticky="w")
  
    #tag
    tk.Label(self, text="Process tag for geometry refinement", font=("Arial", 15)).grid(row=7, column=1)
    tag_geo = tk.Entry(self, width=30, font=("Aria", 15), justify="center")
    tag_geo.grid(row=8, column=1, pady=(0, 25), sticky="we")

    #extra arguments
    tk.Label(self, text="Extra arguments for geometry refinement", font=("Arial", 15)).grid(row=9, column=1)
    extra_args = tk.Entry(self, width=30, font=("Aria", 15), justify="center")
    extra_args.insert(0, "--camera-length")
    extra_args.grid(row=10, column=1, pady=(0, 25), sticky="we")
    
    #give weight to extra columns, to make the widgets at the center
    self.grid_columnconfigure([0, 3], weight=1)
    self.grid_columnconfigure([1], weight=4)
    self.grid_columnconfigure([2], weight=2)
   
    #buttons for submitting job
    tk.Button(self, text="Submit georefine job", width =16, height=2,font=("Arial", 12), command = lambda: Geo_refine(old_geom=old_geom_file.get(), output_dir=output_dir.get(), \
              tag_geo=tag_geo.get(), mille_path=mille_file_folder.get(), extra_options=extra_args.get()).geo_refine()).grid(row=11, column=1, sticky="w")

#Ambigator jobs
class Ambigator(tk.Frame):
  def __init__(self, master, output_dir):
    tk.Frame.__init__(self, master)
    tk.Label(self, text="Ambigator settings - under construction", font=("Arial", 18)).grid(row=0, column=1, pady=(0, 15), sticky="EW")

#Partialator jobs
class Partialator(tk.Frame):
  def __init__(self, master, cluster_option, crystfel_path, output_dir, cpu_partialator):
    tk.Frame.__init__(self, master)
    tk.Label(self, text="Partialator settings", font=("Arial", 18)).grid(row=0, column=1, pady=(0, 15), sticky="EW")

    #Choose whether to merge mtz files
    tk.Label(self, text="Merge mulltiple stream file in one folder", font=("Arial", 15)).grid(row=1, column=1, sticky="EW")
    merge_stream_list = ["yes", "no"]
    merge_stream = tk.StringVar(self)
    merge_stream.set("no")
    #the "selected" is mandatory or it will give error
    merge_stream_choice = tk.OptionMenu(self, merge_stream, *merge_stream_list, command = lambda selected: C_util.read_option("merge stream files", merge_stream.get())).grid(row=2, column=1, pady=(0, 10))
    
    #Choose wheter to split data based on odd and even
    tk.Label(self, text="Odd and Even", font=("Arial", 15)).grid(row=3, column=1, sticky="ew")
    odd_and_even_list = ["yes", "no"]
    odd_and_even = tk.StringVar(self)
    odd_and_even.set("no")
    #the "selected" is mandatory or it will give error
    odd_and_even_choice = tk.OptionMenu(self, odd_and_even, *odd_and_even_list, command = lambda selected: C_util.read_option("split stream with odd and even number", odd_and_even.get())).grid(row=4, column=1, pady=(0, 10))
    
    #Partialator resolution
    tk.Label(self, text="Resolution", font=("Arial", 15)).grid(row=5, column=1, sticky="ew")
    max_res= tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    max_res.insert(0, "1.2")
    max_res.grid(row=6, column=1, pady=(0, 10), sticky="ew")
    
    #Merging method
    tk.Label(self, text="Peak algorithms", font=("Arial", 15)).grid(row=7, column=1, sticky="ew")
    merging_method_list = ["xsphere", "unity", "offset", "ggpm"]
    merging_method = tk.StringVar(self)
    merging_method.set("unity")
    merging_method_choice = tk.OptionMenu(self, merging_method, *merging_method_list, command = lambda selected: C_util.read_option("Merging method", merging_method.get())).grid(row=8, column=1, pady=(0, 10))
    
    #iterations
    tk.Label(self, text="Iterations", font=("Arial", 15)).grid(row=9, column=1, sticky="ew")
    iterations = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    iterations.insert(0, "2")
    iterations.grid(row=10, column=1, pady=(0, 10), sticky="ew")

    #Symmetry
    tk.Label(self, text="Symmetry", font=("Arial", 15)).grid(row=11, column=1, sticky="ew")
    symmetry = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    symmetry.insert(0, "mmm")
    symmetry.grid(row=12, column=1, pady=(0, 10), sticky="ew")
    
    # Extra phil file settings
    tk.Label(self, text="Extra partialator settings", font=("Arial", 15)).grid(row=13, column=1, sticky="ew")
    extra_option = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    extra_option.insert(0, "")
    extra_option.grid(row=14, column=1, sticky="ew")
 
    #data dir and sample tag
    tk.Label(self, text="Select data dir and sample tag", font=("Arial", 18)).grid(row=0, column=3, columnspan=2, padx=(5, 0), pady=(0, 15), sticky="ew")
    
    #data dir
    tk.Label(self, text="Stream file dir or abs path to stream file (makse sure you have one stream file per dir)", font=("Arial", 12)).grid(row=1, column=3, columnspan=2, padx=(5, 0), sticky="ew")
    data_folder_stream = tk.Text(self, width=60, height=25, font=("Aria", 15))
    data_folder_stream.grid(row=3, column=3, rowspan=10, columnspan=2, padx=(5, 0), pady=(0, 10), sticky="ew")
    
    #select data dirs
    tk.Button(self, text="Select all sub-folder(s)", width =16, height=1,font=("Arial", 12), command = lambda: folder_content_folder(data_folder_stream)).grid(row=2, column=3, padx=(5, 0), pady=(0, 5))
    tk.Button(self, text="Add a single folder", width =16, height=1,font=("Arial", 12), command = lambda: add_folder_textbox(data_folder_stream)).grid(row=2, column=4, padx=(5, 0), pady=(0, 5))
    
    #scroll bar data dir
    scroll= tk.Scrollbar(self, orient="vertical", width=20, elementborderwidth=3, command=data_folder_stream.yview)
    scroll.grid(row=3, column=5, rowspan=10, padx=(0, 20), pady=(0, 10), sticky="wns")
    data_folder_stream['yscrollcommand'] = scroll.set
    
    #Sample tags
    tk.Label(self, text="Sample tag (Only if you need to merge multiple steam files)", font=("Arial", 12)).grid(row=13, column=3, columnspan=2, padx=(5, 0), sticky="ew")
    sample_tag_partialator = tk.Entry(self, width=60, font=("Aria", 15), justify="center")
    sample_tag_partialator.grid(row=14, column=3, padx=(5, 0), pady=(0, 10), columnspan=2, sticky="ew")
    
    #give weight to extra columns, to make the widgets at the center
    self.grid_columnconfigure([0, 2, 4, 5, 6], weight=1)
    self.grid_columnconfigure([1, 3], weight=4)
    
    #buttons for job submission
    tk.Button(self, text="Submit job", width =12, height=3,font=("Arial", 12), command = lambda: P_jobs(stream_dir=data_folder_stream.get("1.0","end").splitlines(), \
    processing_dir=output_dir.get(), sample_tag=sample_tag_partialator.get(), cluster_option=cluster_option.get(), \
    merge_streams=merge_stream.get(), extra_options=extra_option.get(), resolution=max_res.get(), symmetry=symmetry.get(), \
    merging_model=merging_method.get(), iterations=iterations.get(), odd_even=odd_and_even.get(), \
    cpu_partialator=cpu_partialator.get(), crst_path=crystfel_path.get()).run_partialator()).grid(row=15, column=1, columnspan=1, pady=20)

#import serial tabs to generate merging stats and mtz (use ccp4)
class Import_serial(tk.Frame):
  def __init__(self, master, output_dir):
    tk.Frame.__init__(self, master)
    #Processing settings
    tk.Label(self, text="Import_serial processing settings - Under construction", font=("Arial", 18)).grid(row=0, column=1, pady=(0, 15), sticky="EW")

    #Choose whether to merge mtz files
    tk.Label(self, text="Please select unitcell information type and give the related information below", font=("Arial", 15)).grid(row=1, column=1, sticky="EW")
    unit_cell_type_list = ["manual input", "unitcell file", "reference file", "stream file"]
    unit_cell_type = tk.StringVar(self)
    unit_cell_type.set("manual input")
    #the "selected" is mandatory or it will give error
    unitcell_type_choice = tk.OptionMenu(self, unit_cell_type, *unit_cell_type_list, command = lambda selected: C_util.read_option("Input unitcell information type: ", unit_cell_type.get())).grid(row=2, column=1, pady=(0, 10))
    
    #Unitcell parameters
    tk.Label(self, text="Unitcell parameters", font=("Arial", 15)).grid(row=3, column=1, sticky="ew")
    unit_cell_param= tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    unit_cell_param.insert(0, "78,78,39,90,90,90")
    unit_cell_param.grid(row=4, column=1, pady=(0, 10), sticky="ew")
    
    #Unitcell files
    tk.Label(self, text="Unitcell/stream/reference file", font=("Arial", 15)).grid(row=5, column=1, sticky="ew")
    unit_cell_file = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    unit_cell_file.insert(0, "")
    unit_cell_file.grid(row=6, column=1, pady=(0, 10), sticky="ew")

    #space group
    tk.Label(self, text="Spacegroup", font=("Arial", 15)).grid(row=7, column=1, sticky="ew")
    spacegroup = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    spacegroup .insert(0, "P212121")
    spacegroup .grid(row=8, column=1, pady=(0, 10), sticky="ew")

    #wavelength
    tk.Label(self, text="Wavelength", font=("Arial", 15)).grid(row=9, column=1, sticky="ew")
    wavelength = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    wavelength .insert(0, "0.619913126711106")
    wavelength .grid(row=10, column=1, pady=(0, 10), sticky="ew")
    
    # Extra arguments
    tk.Label(self, text="Extra import serial arguments, such as d_min and d_max", font=("Arial", 15)).grid(row=11, column=1, sticky="ew")
    extra_option = tk.Entry(self, width=60,font=("Aria", 15), justify="center")
    extra_option.insert(0, "--dmin=1.5 --nbins=20")
    extra_option.grid(row=12, column=1, sticky="ew")
 
    #data dir and sample tag
    tk.Label(self, text="Select hkl folder(s)", font=("Arial", 18)).grid(row=0, column=3, columnspan=2, padx=(5, 0), pady=(0, 15), sticky="ew")
    
    #hkl folder
    tk.Label(self, text="Hkl folder, you can  use wildcard", font=("Arial", 12)).grid(row=1, column=3, columnspan=2, padx=(5, 0), sticky="ew")
    hkl_file_folder = tk.Text(self, width=60, height=25, font=("Aria", 15))
    hkl_file_folder.grid(row=3, column=3, rowspan=9, columnspan=2, padx=(5, 0), pady=(0, 10), sticky="ew")
    
    #select data dirs
    tk.Button(self, text="Select all sub-folder(s)", width =16, height=1,font=("Arial", 12), command = lambda: folder_content_folder(hkl_file_folder)).grid(row=2, column=3, padx=(5, 0), pady=(0, 5))
    tk.Button(self, text="Add a single folder", width =16, height=1,font=("Arial", 12), command = lambda: add_folder_textbox(hkl_file_folder)).grid(row=2, column=4, padx=(5, 0), pady=(0, 5))
    
    #scroll bar data dir
    scroll= tk.Scrollbar(self, orient="vertical", width=20, elementborderwidth=3, command=hkl_file_folder.yview)
    scroll.grid(row=3, column=5, rowspan=9, padx=(0, 20), pady=(0, 10), sticky="wns")
    hkl_file_folder['yscrollcommand'] = scroll.set
    
    #give weight to extra columns, to make the widgets at the center
    self.grid_columnconfigure([0, 2, 4, 5, 6], weight=1)
    self.grid_columnconfigure([1, 3], weight=4)
    
    #buttons for job submission
    tk.Button(self, text="Submit job", width =12, height=3,font=("Arial", 12), command = lambda: Is_jobs(hkl_folder=hkl_file_folder.get("1.0","end").splitlines(), \
    processing_dir=output_dir.get(), spacegroup=spacegroup.get(), unitcell_type=unit_cell_type.get(), unitcell_parameter=unit_cell_param.get(), unitcell_file=unit_cell_file.get(), \
    wave_length=wavelength.get(), extra_options=extra_option.get()).run_import_serial()).grid(row=15, column=1, columnspan=1, pady=20)


#run the gui
if __name__ == "__main__":
  app = MainGUI()

  #get the information of whether crystfel and ccp4 exist
  check_crystfel, message_crystfel = subprocess.getstatusoutput("indexamajig -h")
  check_ccp4, message_ccp4 = subprocess.getstatusoutput("ccp4i -h")
  check_import_serial, message_import_serial = subprocess.getstatusoutput("import_serial -h")

  #print(f"{check_crystfel}: {message_crystfel} and {check_ccp4}: {message_ccp4}")
  #Run the GUI if both ccp4 and crystfel exists
  if check_ccp4 == 0 and check_crystfel == 0 and check_import_serial == 0:
    app.mainloop()
  elif check_crystfel != 0:
    print(f"Cannot find crystfel(indexamajig) with the error : {colors.BOLD}{colors.RED}{message_crystfel}{colors.ENDC}, please check")
    print(f"Make sure you have crystfel loaded: {colors.BOLD}{colors.RED}e.g.\"module load crystfel\"{colors.ENDC} at Diamond")
  elif check_ccp4 != 0:
    print(f"Cannot find ccp4 with the error : {colors.BOLD}{colors.RED}{message_ccp4}{colors.ENDC}, please check")
    print(f"Make sure you have crystfel loaded: {colors.BOLD}{colors.RED}e.g.\"module load crystfel\" or \"module load ccp4\"{colors.ENDC} at Diamond")
  elif check_import_serial != 0:
    print(f"Cannot find import_serial with the error : {colors.BOLD}{colors.RED}{message_import_serial}{colors.ENDC}, please check")
    print(f"Possibly due to wrong version of ccp4 has been sourced")
  else:
    print(f"Something else happened when trying to find crystfel and ccp4, with the error code of {colors.BOLD}{colors.RED}{check_crystfel}{colors.ENDC} and {colors.BOLD}{colors.RED}{check_ccp4}{colors.ENDC}")
    print(f"and the error message of {colors.BOLD}{colors.RED}{message_crystfel}{colors.ENDC} and {colors.BOLD}{colors.RED}{message_ccp4}{colors.ENDC}")



