# courses.py - EE5 (Electronic Systems) courses from the IITB Course Bulletin 2026-27
# and the skills (names from skills.py) each one likely teaches.
#
# NOTE: the bulletin gives only course names, not syllabi. The skill lists below are
# guesses from the names. Fix them when you see a real syllabus or talk to seniors.
# Format: "CODE": ("Name", "Group in bulletin", [skills])

COURSES = {
    # ----- Semester 1 core (any 3) -----
    "EE603": ("Digital Signal Processing & Applications", "Sem 1 core", ["DSP", "MATLAB"]),
    "EE616": ("Electronic System Design", "Sem 1 core",
              ["Schematic design", "PCB design", "Signal integrity", "EMI / EMC", "Lab equipment"]),
    "EE617": ("Sensors in Instrumentation", "Sem 1 core", ["Analog circuits", "Lab equipment"]),
    "EE671": ("VLSI Design", "Sem 1 core", ["RTL design", "STA (timing)", "Circuit simulation"]),
    "EE721": ("Hardware Description Language", "Sem 1 core",
              ["Verilog", "VHDL", "SystemVerilog", "RTL design", "Testbench", "Synthesis"]),
    "EE750": ("DSP System Design and Implementation", "Sem 1 core",
              ["DSP", "FPGA", "RTL design", "Verilog", "MATLAB"]),

    # ----- Semester 2 core (any 3) -----
    "EE705": ("VLSI Design Lab", "Sem 2 core",
              ["Verilog", "RTL design", "Synthesis", "STA (timing)", "Testbench", "FPGA"]),
    "EE709": ("Testing and Verification", "Sem 2 core",
              ["Formal verification", "Scan / ATPG", "DFT (general)"]),
    "EE712": ("Embedded Systems Design", "Sem 2 core",
              ["Embedded C", "Microcontrollers", "RTOS", "Serial protocols", "Embedded Linux / drivers"]),
    "EE769": ("Introduction to Machine Learning", "Sem 2 core", ["Python", "ML / AI accelerators"]),
    "EE779": ("Advanced Topics in Signal Processing", "Sem 2 core", ["DSP", "MATLAB"]),
    "EE6104": ("Internet of Things", "Sem 2 core",
               ["Microcontrollers", "Serial protocols", "Embedded C", "Python"]),

    # ----- Electives I & III (hardware-related ones; others teach none of our skills) -----
    "EE618": ("CMOS Analog VLSI Design", "Elective I/III", ["Analog IC design", "Analog circuits", "Circuit simulation"]),
    "EE675": ("Microprocessor Applications in Power Electronics", "Elective I/III",
              ["Power electronics", "Microcontrollers", "Embedded C"]),
    "EE699": ("Delta Sigma Data Converters", "Elective I/III", ["Analog IC design", "Analog circuits", "Circuit simulation"]),
    "EE739": ("Processor Design", "Elective I/III",
              ["Computer architecture", "RTL design", "Verilog", "Testbench"]),
    "EE746": ("Neuromorphic Engineering", "Elective I/III", ["ML / AI accelerators", "Analog circuits"]),
    "EE748": ("Advanced Topics in Computer Architecture", "Elective I/III",
              ["Computer architecture", "ML / AI accelerators"]),
    "EE781": ("IC Design for Sensor Systems", "Elective I/III", ["Analog IC design", "Analog circuits", "Circuit simulation"]),
    "EE789": ("Algorithmic Design of Digital Systems", "Elective I/III",
              ["RTL design", "VHDL", "Synthesis", "Testbench"]),
    "EE800": ("High Speed Interconnects: Signaling and Synchronization", "Elective I/III",
              ["High-speed interfaces", "Signal integrity"]),
    "EE610": ("Image Processing", "Elective I/III", ["DSP", "Python", "MATLAB"]),
    "EE702": ("Computer Vision", "Elective I/III", ["Python"]),
}

# Courses already done (autumn 2026) - the recommender skips these
TAKEN = ["EE618", "EE709", "EE671"]

# Max courses per semester; the rest are shown as "additional learning"
MAX_PER_SEM = 3
