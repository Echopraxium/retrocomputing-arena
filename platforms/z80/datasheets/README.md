# Z80 datasheets

Drop the PDFs next to this file (`cpu/` or `companions/`) and fill in the *File* column.

## CPU — `cpu/`

| Part | Description | In hand | File |
|---|---|---|---|
| Z84C0008PEG | Zilog Z80 CPU, CMOS, static, 8 MHz | ✅ | |

## Companion chips — `companions/`

The Z80 family peripherals plug directly onto the Z80 bus and support interrupt mode 2 (vectored interrupts, daisy chain).

| Part | Description | In hand | Planned use | File |
|---|---|---|---|---|
| Z84C20 | PIO — 2 × 8-bit parallel ports | | keypad / parallel I/O | |
| Z84C30 | CTC — 4 counter/timer channels | | timers, baud-rate clock | |
| Z84C40 family | SIO — 2 serial channels | | serial console (alternative to the 68B50) | |
| Z84C10 | DMA controller | | later | |

Non-Z80-family chips that are used with the Z80 (e.g. the 68B50 ACIA) are in [`/hardware/peripherals`](../../../hardware/peripherals/).
