// Box.asm  (K = 65)
// While any key is pressed: black box. When released: box disappears.
// Rows 65 to 84 (20 rows), 32 pixels wide (2 words) from the left edge.
// First word of row 65 = SCREEN + 32*65 = SCREEN + 2080

(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE           // a key is pressed

    @color          // no key: white
    M=0
    @DRAW
    0;JMP

(BLACK)
    @color          // key pressed: black (all 16 bits are 1)
    M=-1

(DRAW)
    @SCREEN
    D=A
    @2080           // 32 * 65
    D=D+A
    @addr           // first word of the current row
    M=D
    @20             // height of the box
    D=A
    @rows
    M=D

(ROW)
    @color          // first word of the row
    D=M
    @addr
    A=M
    M=D

    @color          // second word of the row
    D=M
    @addr
    A=M+1
    M=D

    @32             // move down one row
    D=A
    @addr
    M=D+M

    @rows
    MD=M-1
    @ROW
    D;JGT

    @LOOP
    0;JMP
