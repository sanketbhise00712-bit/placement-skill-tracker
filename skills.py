# skills.py - the fixed skill list for Step 3
# Format:  "Skill name": ("Area", [words that mean this skill in a job post])
# All words are lowercase. A word only counts if it is not glued to other letters,
# so "sta" will not match inside "staff".

SKILLS = {
    # --- Digital / RTL design ---
    "Verilog":            ("Digital design", ["verilog"]),
    "SystemVerilog":      ("Digital design", ["systemverilog", "system verilog"]),
    "VHDL":               ("Digital design", ["vhdl"]),
    "RTL design":         ("Digital design", ["rtl", "micro-architecture", "microarchitecture"]),
    "Synthesis":          ("Digital design", ["synthesis", "design compiler"]),
    "STA (timing)":       ("Digital design", ["sta", "static timing", "timing closure"]),
    "Lint / CDC":         ("Digital design", ["lint", "cdc", "clock domain crossing"]),
    "Low power (UPF)":    ("Digital design", ["upf", "low power design", "power gating"]),
    "AMBA / AXI":         ("Digital design", ["amba", "axi", "ahb", "apb"]),
    "FPGA":               ("Digital design", ["fpga", "vivado", "quartus"]),

    # --- Verification ---
    "UVM":                ("Verification", ["uvm"]),
    "Formal verification":("Verification", ["formal verification", "jaspergold", "sva", "assertions"]),
    "Coverage":           ("Verification", ["functional coverage", "code coverage", "coverage closure"]),
    "Testbench":          ("Verification", ["testbench", "test bench"]),
    "Emulation":          ("Verification", ["emulation", "palladium", "zebu"]),
    "Post-silicon validation": ("Verification", ["post-silicon", "post silicon", "silicon bring-up", "bring-up", "bringup"]),

    # --- DFT ---
    "Scan / ATPG":        ("DFT", ["atpg", "scan insertion", "scan chain"]),
    "MBIST":              ("DFT", ["mbist", "bist"]),
    "JTAG":               ("DFT", ["jtag"]),
    "DFT (general)":      ("DFT", ["dft", "design for test"]),

    # --- Board-level / analog hardware ---
    "Schematic design":   ("Board hardware", ["schematic", "schematics"]),
    "PCB design":         ("Board hardware", ["pcb", "layout review", "altium", "orcad", "allegro"]),
    "Signal integrity":   ("Board hardware", ["signal integrity", "power integrity", "si/pi"]),
    "High-speed interfaces": ("Board hardware", ["pcie", "ddr", "lpddr", "serdes", "ethernet", "usb", "mipi"]),
    "Analog circuits":    ("Board hardware", ["analog circuit", "analog design", "op-amp", "opamp", "adc", "dac"]),
    "Power electronics":  ("Board hardware", ["power electronics", "smps", "dc-dc", "power supply", "bms", "motor control"]),
    "EMI / EMC":          ("Board hardware", ["emi", "emc"]),
    "Circuit simulation": ("Board hardware", ["spice", "ltspice", "pspice", "cadence virtuoso"]),
    "Lab equipment":      ("Board hardware", ["oscilloscope", "logic analyzer", "spectrum analyzer"]),

    # --- Embedded ---
    "Embedded C":         ("Embedded", ["embedded c", "c programming", "c/c++", "c and c++", "c, c++"]),
    "Microcontrollers":   ("Embedded", ["microcontroller", "microcontrollers", "mcu", "arm cortex", "stm32"]),
    "RTOS":               ("Embedded", ["rtos", "freertos", "zephyr"]),
    "Embedded Linux / drivers": ("Embedded", ["device driver", "device drivers", "linux kernel", "embedded linux", "bsp"]),
    "Serial protocols":   ("Embedded", ["i2c", "spi", "uart"]),
    "Automotive (CAN / AUTOSAR)": ("Embedded", ["can bus", "can protocol", "can fd", "autosar", "iso 26262", "functional safety"]),

    # --- Programming and scripting ---
    "C++":                ("Programming", ["c++"]),
    "Python":             ("Programming", ["python"]),
    "TCL":                ("Programming", ["tcl"]),
    "Perl":               ("Programming", ["perl"]),
    "Shell scripting":    ("Programming", ["shell scripting", "bash"]),
    "MATLAB":             ("Programming", ["matlab", "simulink"]),

    # --- Analog IC and signal processing ---
    "Analog IC design":   ("Analog IC", ["analog ic", "mixed-signal", "mixed signal", "ams", "pll", "ldo",
                                          "bandgap", "cmos analog", "transistor-level", "data converter"]),
    "DSP":                ("Signal processing", ["dsp", "digital signal processing", "signal processing",
                                                  "filter design"]),

    # --- Hardware for ML ---
    "ML / AI accelerators": ("ML hardware", ["machine learning", "deep learning", "neural network", "ai accelerator", "npu"]),
    "Computer architecture": ("ML hardware", ["computer architecture", "cpu", "gpu", "risc-v", "instruction set"]),
}


# ---------- Extra words for course syllabi (used only by ee_courses.py) ----------
# Course pages use textbook words, not job-post words, so we add these for courses.
COURSE_WORDS = {
    "RTL design":            ["datapath", "finite state machine", "finite state machines", "fsm",
                              "digital system design", "hardware description"],
    "Synthesis":             ["logic synthesis", "high level synthesis", "high-level synthesis"],
    "STA (timing)":          ["critical path", "timing analysis", "timing simulation", "retiming"],
    "Lint / CDC":            ["multiple clock domains", "meta-stability", "metastability"],
    "FPGA":                  ["fpgas", "zynq"],
    "Scan / ATPG":           ["boundary scan", "border scan", "test generation", "fault simulation"],
    "MBIST":                 ["built in self test", "built-in self test"],
    "DFT (general)":         ["design for testability", "testability"],
    "Computer architecture": ["processor design", "computer organization", "superscalar", "pipelined",
                              "cache", "multicore", "risc", "cisc", "instruction level parallelism"],
    "Microcontrollers":      ["micro controllers", "microprocessor", "microprocessors", "tiva", "8051", "8085a"],
    "High-speed interfaces": ["serial links", "serializers", "deserializers", "clock and data recovery",
                              "eye diagrams", "jitter"],
    "Signal integrity":      ["transmission line", "transmission lines", "cross talk", "crosstalk",
                              "ground bounce", "s-parameters", "power supply decoupling"],
    "Analog circuits":       ["op-amps", "opamps", "amplifiers", "analog filters", "signal conditioning",
                              "data converters", "a/d", "d/a"],
    "Analog IC design":      ["ota", "cmrr", "switched-capacitor", "switched capacitor", "chopper",
                              "phase-locked loops", "delta sigma", "sub-threshold circuits"],
    "Circuit simulation":    ["circuit simulation"],
    "Power electronics":     ["power converters", "power electronic converters", "inverters", "electric drives"],
    "ML / AI accelerators":  ["neural networks", "neuromorphic"],
    "DSP":                   ["digital signal processors", "adaptive filtering", "fft", "wavelets"],
}

# Job-post words that mean something else in a syllabus, so skip them for courses:
# "dft" = discrete Fourier transform, "synthesis" = antenna/speech/material synthesis
COURSE_IGNORE_WORDS = ["dft", "synthesis"]
