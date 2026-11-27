
import sys
import re

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

for i in range(16):
    PREDEFINED["R" + str(i)] = i

comp = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101"
}

dest = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111"
}

jump = {
    "": "000", "JGT": "001", "JEQ": "010",
    "JGE": "011", "JLT": "100", "JNE": "101",
    "JLE": "110", "JMP": "111"
}

def valid_symbol(name):
    return re.fullmatch(r"[A-Za-z_.$:][A-Za-z0-9_.$:]*", name) is not None


def assemble(filename):

    symbols = PREDEFINED.copy()

    # Read and clean the file
    cleaned = []

    with open(filename, "r") as f:
        for line_number, line in enumerate(f, 1):
            line = line.split("//")[0].strip()

            if line:
                cleaned.append((line, line_number))

    # First pass: find labels
    rom = 0

    for line, line_number in cleaned:

        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]

            if not valid_symbol(label):
                raise ValueError(
                    f"Line {line_number}: Invalid label"
                )

            if label in symbols:
                raise ValueError(
                    f"Line {line_number}: Duplicate label or predefined symbol"
                )

            symbols[label] = rom

        else:
            if "(" in line or ")" in line:
                raise ValueError(
                    f"Line {line_number}: Invalid label syntax"
                )

            rom += 1

    # Second pass: generate machine code
    result = []
    next_ram = 16

    for line, line_number in cleaned:

        if line.startswith("("):
            continue

        line = line.replace(" ", "")

        # A-instruction
        if line.startswith("@"):

            value = line[1:]

            if value.isdigit():
                address = int(value)

                if address < 0 or address > 32767:
                    raise ValueError(
                        f"Line {line_number}: Address out of range"
                    )

            else:
                if not valid_symbol(value):
                    raise ValueError(
                        f"Line {line_number}: Invalid symbol"
                    )

                if value not in symbols:
                    symbols[value] = next_ram
                    next_ram += 1

                address = symbols[value]

            result.append(format(address, "016b"))

        # C-instruction
        else:

            if line.count("=") > 1 or line.count(";") > 1:
                raise ValueError(
                    f"Line {line_number}: Invalid C-instruction"
                )

            d = ""
            j = ""

            if "=" in line:
                d, line = line.split("=", 1)

            if ";" in line:
                line, j = line.split(";", 1)

            if line not in comp or d not in dest or j not in jump:
                raise ValueError(
                    f"Line {line_number}: Invalid instruction"
                )

            result.append(
                "111" + comp[line] + dest[d] + jump[j]
            )

    # Create .hack file
    output_file = filename.rsplit(".", 1)[0] + ".hack"

    with open(output_file, "w") as f:
        f.write("\n".join(result) + "\n")

    # Create symbols.txt
    with open("symbols.txt", "w") as f:

        for name, address in sorted(symbols.items()):

            if name not in PREDEFINED:
                f.write(name + " = " + str(address) + "\n")

    print("Assembly completed successfully!")
    print("Machine code saved in:", output_file)
    print("Symbol table saved in: symbols.txt")


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python assembler.py filename.asm")
        sys.exit(1)

    try:
        assemble(sys.argv[1])

    except (ValueError, FileNotFoundError) as error:
        print("Assembly Error:", error)
        sys.exit(1)
