# courses.py - EE5 (Electronic Systems) courses from the IITB Course Bulletin 2026-27
# and the skills (names from skills.py) each one teaches.
#
# Where the skills come from (see the comment on each course):
#   "review YEAR" = IITB EE students' course review at https://ee-damp.github.io (Elective Reviews)
#   "guess"       = no public content found, guessed from the course name
# Profs update content in lecture 1-2, so fix these from your own notes when you can.
# Format: "CODE": ("Name", "Group in bulletin", [skills])

COURSES = {
    # ----- Semester 1 core (any 3) -----
    "EE603": ("Digital Signal Processing & Applications", "Sem 1 core",
              ["DSP", "MATLAB"]),                                            # guess
    "EE616": ("Electronic System Design", "Sem 1 core",
              ["Schematic design", "PCB design", "Signal integrity", "EMI / EMC",
               "Lab equipment"]),                                             # guess
    "EE617": ("Sensors in Instrumentation", "Sem 1 core",
              ["Analog circuits", "Lab equipment"]),                         # review 2023: sensors, datasheets
    "EE671": ("VLSI Design", "Sem 1 core",
              ["RTL design", "STA (timing)", "Circuit simulation"]),         # taken
    "EE721": ("Hardware Description Language", "Sem 1 core",
              ["Verilog", "VHDL", "SystemVerilog", "RTL design", "Testbench",
               "Synthesis"]),                                                 # guess
    "EE750": ("DSP System Design and Implementation", "Sem 1 core",
              ["DSP", "FPGA", "RTL design", "Verilog", "MATLAB"]),           # guess

    # ----- Semester 2 core (any 3) -----
    "EE705": ("VLSI Design Lab", "Sem 2 core",
              ["Verilog", "VHDL", "RTL design", "Testbench", "Synthesis", "STA (timing)",
               "FPGA", "Computer architecture", "Serial protocols"]),        # review 2023: HDL, OpenLANE ASIC flow, FPGA, NIOS-II SoC, MIPS, STA
    "EE709": ("Testing and Verification", "Sem 2 core",
              ["Formal verification", "Scan / ATPG", "DFT (general)"]),      # taken
    "EE712": ("Embedded Systems Design", "Sem 2 core",
              ["Embedded C", "Microcontrollers", "RTOS", "Serial protocols",
               "Embedded Linux / drivers", "FPGA", "AMBA / AXI"]),           # review 2023: ARM, OS/scheduling, TIVA-C labs, Zynq FPGA, SoC interconnect
    "EE769": ("Introduction to Machine Learning", "Sem 2 core",
              ["Python", "ML / AI accelerators"]),                           # review 2023: regression, SVM, CNN, transformers
    "EE779": ("Advanced Topics in Signal Processing", "Sem 2 core",
              ["DSP", "MATLAB"]),                                            # review 2023: spectral estimation, adaptive filters
    "EE6104": ("Internet of Things", "Sem 2 core",
               ["Microcontrollers", "Serial protocols", "Embedded C", "Python"]),  # guess

    # ----- Electives I & III (hardware-related ones; others teach none of our skills) -----
    "EE618": ("CMOS Analog VLSI Design", "Elective I/III",
              ["Analog IC design", "Analog circuits", "Circuit simulation"]),  # taken
    "EE675": ("Microprocessor Applications in Power Electronics", "Elective I/III",
              ["Power electronics", "Microcontrollers", "Embedded C"]),      # guess
    "EE699": ("Delta Sigma Data Converters", "Elective I/III",
              ["Analog IC design", "Analog circuits", "Circuit simulation"]),  # guess
    "EE739": ("Processor Design", "Elective I/III",
              ["Computer architecture", "RTL design", "Verilog", "Testbench"]),  # review 2023: superscalar, VLIW, multicore, GPU; processor project
    "EE746": ("Neuromorphic Engineering", "Elective I/III",
              ["ML / AI accelerators"]),                                     # review 2023: neuron models, mostly math/theory
    "EE748": ("Advanced Topics in Computer Architecture", "Elective I/III",
              ["Computer architecture", "C++"]),                             # review 2023: research papers, gem5 simulator project
    "EE781": ("IC Design for Sensor Systems", "Elective I/III",
              ["Analog IC design", "Analog circuits", "Circuit simulation"]),  # review 2022: chopper / auto-zero amplifiers
    "EE789": ("Algorithmic Design of Digital Systems", "Elective I/III",
              ["RTL design", "VHDL", "Synthesis"]),                          # review 2022: datapath/control, AHIR (algorithm to hardware)
    "EE800": ("High Speed Interconnects: Signaling and Synchronization", "Elective I/III",
              ["High-speed interfaces", "Signal integrity", "Analog IC design"]),  # review 2021: SerDes, PLL/CDR, T-lines, jitter
    "EE610": ("Image Processing", "Elective I/III",
              ["DSP", "Python", "MATLAB"]),                                  # guess
    "EE702": ("Computer Vision", "Elective I/III",
              ["Python"]),                                                   # guess
}

# Courses already done (autumn 2026) - the recommender skips these
TAKEN = ["EE618", "EE709", "EE671"]

# Max courses per semester; the rest are shown as "additional learning"
MAX_PER_SEM = 3
