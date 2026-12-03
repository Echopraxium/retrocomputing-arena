; =====================================================================
;  max7219_panel.asm -- Test of the MAX7219 panel (4 address digits +
;  2 data digits), transposed mode (common-anode displays).
;
;  Hardware: chain  D0 -> 595 SER -> QH' (595 pin 9) -> MAX7219 DIN
;            MAX7219 CLK  = same signal as the 595 SRCLK (port 00h)
;            MAX7219 LOAD = same signal as the 595 RCLK  (port 01h)
;  One write = 24 bits: 16 MAX7219 bits (MSB first), then 8 595 bits.
;  Clock: replace the 10 uF 555 capacitor with 100 nF (~0.7-15 kHz).
;
;  No RAM: no CALL/PUSH. Tricks:
;   - "call" with  LD IY,return / JP SEND  ... SEND ends with JP (IY)
;   - SP is a free 16-bit address counter (read with LD HL,0 / ADD HL,SP)
;   - alternate register set (EXX): B'=bit counter, C'=MAX register,
;     D'=595 byte, E'=temporary, H'=pattern table page
;
;  Sequence: 1) display test (all segments on) ~2 s
;            2) MAX7219 init
;            3) memory viewer: "AAAA DD" for 0000h, 0001h, ...
; =====================================================================

        org 0000h

start:  ld sp,0000h          ; SP = current address to display
        exx
        ld d,0FFh            ; 595: display off (common anode)
        ld h,01h             ; H' = pattern table page (0100h)
        exx

; --- 1) Display test: all segments on ---------------------------------
        exx
        ld c,0Fh             ; Display Test register
        exx
        ld a,01h
        ld iy,r_test
        jp send
r_test: ld bc,1200           ; ~31,000 cycles (~2 s at 15 kHz)
dly1:   dec bc
        ld a,b
        or c
        jr nz,dly1

; --- 2) Initialisation ------------------------------------------------
        ld hl,inittab
        ld b,5
init:   ld a,(hl)
        exx
        ld c,a               ; C' = register number
        exx
        inc hl
        ld a,(hl)            ; A = value
        inc hl
        ld iy,r_init
        jp send
r_init: djnz init

; --- 3) Memory viewer ------------------------------------------------
next:   ld hl,0
        add hl,sp            ; HL = current address
        ld a,h               ; digit 1: A15..A12
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        exx
        ld l,a
        ld a,(hl)            ; pattern (active high)
        exx
        ld b,a
        ld a,h               ; digit 2: A11..A8
        and 0Fh
        exx
        ld l,a
        ld a,(hl)
        exx
        ld c,a
        ld a,l               ; digit 3: A7..A4
        rrca
        rrca
        rrca
        rrca
        and 0Fh
        exx
        ld l,a
        ld a,(hl)
        exx
        ld d,a
        ld a,l               ; digit 4: A3..A0
        and 0Fh
        exx
        ld l,a
        ld a,(hl)
        exx
        ld e,a
        ld a,(hl)            ; byte read at this address
        ld l,a               ; (kept in L)
        rrca                 ; digit 5: data high nibble
        rrca
        rrca
        rrca
        and 0Fh
        exx
        ld l,a
        ld a,(hl)
        exx
        ld h,a
        ld a,l               ; digit 6: data low nibble
        and 0Fh
        exx
        ld l,a
        ld a,(hl)
        exx
        ld l,a

; Transposition: register k (1..8) = segment k-1 (A,B,...,G,DP)
; bit6 = display 1 ... bit1 = display 6
        exx
        ld c,1
        exx
seglp:  xor a
        srl b
        rla
        srl c
        rla
        srl d
        rla
        srl e
        rla
        srl h
        rla
        srl l
        rla
        rla                  ; display 1 -> bit6, display 6 -> bit1
        ld iy,r_seg
        jp send
r_seg:  exx
        inc c
        ld a,c
        exx
        cp 9
        jr nz,seglp

        ld bc,300            ; short pause (~7,800 cycles)
dly2:   dec bc
        ld a,b
        or c
        jr nz,dly2
        inc sp               ; next address
        jp next

; --- SEND: A = value, C' = register, D' = 595 byte, returns with JP (IY)
send:   exx
        ld e,a
        ld a,c               ; MAX7219 register, MSB first
        ld b,8
s1:     rlca
        out (00h),a
        djnz s1
        ld a,e               ; MAX7219 value, MSB first
        ld b,8
s2:     rlca
        out (00h),a
        djnz s2
        ld a,d               ; 595 byte, LSB first (as in counter_hex_595)
        ld b,8
s3:     out (00h),a
        rrca
        djnz s3
        out (01h),a          ; LOAD + RCLK: latches both
        exx
        jp (iy)

inittab:
        db 0Fh,00h           ; display test off
        db 0Ch,01h           ; leave shutdown
        db 0Bh,07h           ; scan limit: 8 "digits" (= 8 segments)
        db 09h,00h           ; no BCD decoding
        db 0Ah,08h           ; intensity 17/32

; --- 7-segment patterns, ACTIVE HIGH (bit0=a ... bit6=g), at 0100h
        ds 0100h-$,0FFh      ; pad up to 0100h
motifs: db 3Fh,06h,5Bh,4Fh,66h,6Dh,7Dh,07h
        db 7Fh,6Fh,77h,7Ch,39h,5Eh,79h,71h
