# Platforms

One folder per microprocessor family. Each platform keeps its own datasheets (the CPU and its *companion* chips, i.e. the peripherals designed for that bus), its own tools (assembler wrappers, simulators) and its concrete builds.

```
platforms/<cpu>/
├── datasheets/
│   ├── cpu/          the processor itself
│   └── companions/   family peripherals (PIO, SIO, CTC, ...)
├── tools/            CPU-specific scripts (build, simulator)
└── builds/<name>/    one folder per physical computer: firmware, hardware, docs
```

| Platform | Status |
|---|---|
| [z80](z80/) | active: [breadboard-v1](z80/builds/breadboard-v1/) |
| 6502 | possible later (6532 RIOT and Micro-KIM parts already in hand) |

Chips shared by every platform (74xx logic, 555, memories, displays...) live in [`/hardware`](../hardware/).
