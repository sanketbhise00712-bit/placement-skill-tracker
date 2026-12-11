# my_skills.py - Step 5: your own level in each skill from skills.py
# 0 = never used   1 = know the basics / did it in a course
# 2 = used it in real work or a big project   3 = strong, could lead it
# (Half steps like 2.5 are fine.)  Skills not listed here count as 0.
# Checked with Sanket on 2026-12-11, except the 3 marked "not checked".

MY_SKILLS = {
    # Board-level hardware (SEDEMAC, 2.5 years)
    "Schematic design": 3,
    "Analog circuits": 3,
    "Circuit simulation": 3,       # LTspice at work, Cadence in EE618
    "Lab equipment": 3,
    "PCB design": 2,               # reviewed layouts, layout done by others
    "Power electronics": 2,
    "EMI / EMC": 2,
    "Signal integrity": 2,
    "High-speed interfaces": 2,

    # Embedded (hardware side, little coding)
    "Microcontrollers": 2,
    "Serial protocols": 2,
    "Automotive (CAN / AUTOSAR)": 2,
    "Embedded C": 1,               # can read code, little writing

    # Analog IC and DSP
    "Analog IC design": 1,         # EE618 (TIA in 65 nm) - please re-rate
    # DSP: 0 (no DSP course yet)

    # Digital design
    "STA (timing)": 3,
    "Verilog": 1,
    "RTL design": 1,
    # SystemVerilog: 0, FPGA: 0 (FPGA comes in upcoming courses)

    # Verification and testing (EE709)
    "Formal verification": 2.5,    # can do BDD/SAT by hand, little code written
    "Testbench": 1,
    "Scan / ATPG": 1,
    "DFT (general)": 1,
    "Post-silicon validation": 1,  # not checked
    "JTAG": 1,                     # not checked

    # Programming
    "MATLAB": 3,
    "Python": 1,
    "C++": 1,

    # Others
    "Computer architecture": 1,    # not checked
}
