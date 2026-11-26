
import sys

symbols = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

for i in range(16):
    symbols["R" + str(i)] = i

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

def assemble(filename):
    with open(filename) as f:
        lines = [line.split("//")[0].strip()
                 for line in f if line.split("//")[0].strip()]

    cleaned = []
    for line in lines:
        cleaned.append(line)

    rom = 0

    # First pass: labels
    for line in cleaned:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            symbols[label] = rom
        else:
            rom += 1

    # Second pass: machine code
    result = []
    next_ram = 16

    for line in cleaned:
        if line.startswith("("):
            continue

        if line.startswith("@"):
            value = line[1:]

            if value.isdigit():
                address = int(value)
            else:
                if value not in symbols:
                    symbols[value] = next_ram
                    next_ram += 1

                address = symbols[value]

            result.append(format(address, "016b"))

        else:
            d = ""
            j = ""

            if "=" in line:
                d, line = line.split("=")

            if ";" in line:
                line, j = line.split(";")

            if line not in comp or d not in dest or j not in jump:
                raise ValueError("Invalid instruction: " + line)

            result.append("111" + comp[line] + dest[d] + jump[j])

    with open(filename.replace(".asm", ".hack"), "w") as f:
        f.write("\n".join(result))

    with open("symbols.txt", "w") as f:
        for name, address in sorted(symbols.items()):
            if name not in ["SP", "LCL", "ARG", "THIS", "THAT",
                "SCREEN", "KBD"] and name not in ["R" + str(i) for i in range(16)]:
                f.write(name + " = " + str(address) + "\n")

    print("Assembly completed successfully!")

if __name__ == "__main__":
    assemble(sys.argv[1])
