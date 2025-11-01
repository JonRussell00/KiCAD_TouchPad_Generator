# KiCAD TouchPad Generator
A Python script that generates a KiCAD PCB file containing a pattern of electrodes in rows and columns that form a touchpad.

# Instructions

1. Create your project in KiCAD.
2. Copy this python script into the project folder.
3. In a KiCAD Shell run the KiCAD_TouchPad_Generator.py script.
```
Usage: python KiCAD_TouchPad_Generator.py <nx> <ny> <x_mm> <y_mm> <gap_mm>
  nx = number of columns in touch pad grid
  ny = number of rows in touch pad grid
  x_mm = x dimension in mm
  y_mm = y dimension in mm
  gap_mm = the gap betwean electrodes in mm
e.g:
  python KiCAD_TouchPad_Generator.py 8 6 64 48 0.5
Output file: diamond_pattern.kicad_pcb
```
4. The script generates a KiCAD PCB file called diamond_pattern.kicad_pcb.
5. Open the project in KiCAD and open the diamond_pattern.kicad_pcb file.
6. Copy the touchpad layout to the clipboard (CTRL-A | CTRL-C). 
7. Close the diamond_pattern.kicad_pcb file.
8. Open your project PCB file with the rest of your components.
9. Paste the touchpad layout in to your project PCB.
10. If you name your Row and Column nets in your schematic ROW1, ROW2, COL1, COL2, etc then the touchpad layout should have air wires to your touchpad controller.

## Script generates diamond_pattern.kicad_pcb PCB file
Command line dimension
![alt text](images/Dimensions.png)

Copy and paste this in to your project PCBs
![alt text](images/diamond_pattern.kicad_pcb.png)

## An example of your project PCB with your touchpad controller IC
Row nets labelled ROW1, ROW2, etc. Columns labelled COL1, COL2, etc.
![alt text](images/Example_Schematic.png)
![alt text](images/Example_Project_PCB.png)
![alt text](images/KiCAD.png)

## An example project PCB with the touchpad layout pasted in to the PCB file.
![alt text](images/Project_PCB_with_TouchPad.png)

