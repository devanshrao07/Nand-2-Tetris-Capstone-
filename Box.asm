
(LOOP)
@KBD
D=M
@BLACK
D;JNE

@WHITE
0;JMP

(BLACK)
@COLOR
M=-1
@DRAW
0;JMP

(WHITE)
@COLOR
M=0

(DRAW)
// Starting row 6: SCREEN + (32 * 6) = 16576
@16576
D=A
@PTR
M=D

// 20 rows
@20
D=A
@ROWS
M=D

(ROW)
// 3 words = 48 pixels
@3
D=A
@COLS
M=D

(COL)
@COLOR
D=M
@PTR
A=M
M=D

@PTR
M=M+1

@COLS
MD=M-1
@COL
D;JGT

// Move to the next row (32 - 3 = 29)
@29
D=A
@PTR
M=D+M

// Decrease row count
@ROWS
MD=M-1
@ROW
D;JGT

@LOOP
0;JMP
