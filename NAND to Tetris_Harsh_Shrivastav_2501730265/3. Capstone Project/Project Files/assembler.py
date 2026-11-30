"""Hack assembler: turns Prog.asm into Prog.hack.

Usage: python assembler.py Prog.asm
Extra feature (K = 65, 65 mod 3 = 2): warns if a label is written twice.
"""
import sys

COMP = {
    "0": "0101010",   "1": "0111111",   "-1": "0111010",
    "D": "0001100",   "A": "0110000",   "M": "1110000",
    "!D": "0001101",  "!A": "0110001",  "!M": "1110001",
    "-D": "0001111",  "-A": "0110011",  "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101",
}

JUMP = {
    "": "000",    "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}


def predefined_symbols():
    symbols = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
               "SCREEN": 16384, "KBD": 24576}
    for i in range(16):
        symbols["R" + str(i)] = i
    return symbols


def clean(source):
    """Remove comments and spaces. Returns (line_number, text) pairs."""
    lines = []
    for number, line in enumerate(source.splitlines(), start=1):
        text = "".join(line.split("//")[0].split())
        if text:
            lines.append((number, text))
    return lines


def first_pass(lines, symbols):
    """Record each label's ROM address. Returns the real instructions."""
    instructions = []
    label_lines = {}  
    for number, text in lines:
        if text.startswith("(") and text.endswith(")"):
            label = text[1:-1]
            if label in label_lines:
                print(f"Warning: line {number}: label ({label}) already "
                      f"defined on line {label_lines[label]}")
            else:
                label_lines[label] = number
                symbols[label] = len(instructions)
        else:
            instructions.append(text)
    return instructions


def dest_bits(dest):
    return "".join("1" if register in dest else "0" for register in "ADM")


def second_pass(instructions, symbols):
    """Turn every instruction into a 16-bit string."""
    output = []
    next_variable = 16
    for text in instructions:
        if text.startswith("@"):  
            value = text[1:]
            if value.isdigit():
                address = int(value)
            else:
                if value not in symbols:  
                    symbols[value] = next_variable
                    next_variable += 1
                address = symbols[value]
            output.append(format(address, "016b"))
        else:  
            dest, comp, jump = "", text, ""
            if "=" in comp:
                dest, comp = comp.split("=")
            if ";" in comp:
                comp, jump = comp.split(";")
            output.append("111" + COMP[comp] + dest_bits(dest) + JUMP[jump])
    return output


def assemble(source):
    symbols = predefined_symbols()
    instructions = first_pass(clean(source), symbols)
    return second_pass(instructions, symbols)


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".asm"):
        sys.exit("Usage: python assembler.py Prog.asm")
    asm_path = sys.argv[1]
    hack_path = asm_path[:-4] + ".hack"
    with open(asm_path) as f:
        code = assemble(f.read())
    with open(hack_path, "w") as f:
        f.write("\n".join(code) + "\n")
    print(f"Wrote {hack_path} ({len(code)} instructions)")


if __name__ == "__main__":
    main()
