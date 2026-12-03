; =====================================================================
;  counter_hex_595.asm -- Shows 0..F in a loop on one 7-segment display
;  (Kingbright SA03-11EWA, common anode) driven by a 74HC595.
;
;  Hardware (see hardware/kicad):
;    OUT (00h),A : SRCLK pulse -> shifts D0 into the 595
;    OUT (01h),A : RCLK pulse  -> latches the byte onto QA..QH
;    QH -> segment A ... QB -> segment G, QA -> DP (1 kOhm each)
;  No RAM required (no stack, no CALL).
;  Timing: 266 clock cycles per digit (~1.7 s at ~150 Hz).
; =====================================================================

        org 0000h

start:  ld hl,digits         ; segment pattern table
        ld c,16              ; 16 digits
digit:  ld a,(hl)
        ld b,8
shift:  out (00h),a          ; shift bit 0 (on D0) into the 595
        rrca                 ; next bit -> bit 0 (A is restored after 8 turns)
        djnz shift
        out (01h),a          ; latch: display the digit
        inc hl
        dec c
        jr nz,digit
        jp start

        ds 0020h-$,00h       ; same padding as the original hand-made binary

; Patterns 0..F, bit0=a ... bit6=g, bit7=dp, ACTIVE LOW (common anode)
digits: db 0C0h,0F9h,0A4h,0B0h,099h,092h,082h,0F8h
        db 080h,090h,088h,083h,0C6h,0A1h,086h,08Eh
