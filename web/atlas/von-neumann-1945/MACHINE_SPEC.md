# Abstract EDVAC teaching machine v1.2
Derived from First Draft §§2.2–2.8, 7.1, 12, 14, 15. One 32-word recirculating line; 32 pulses per word; tag bit first; signed binary fraction; bit-serial addition and subtraction; autonomous orders; I/O routed through M and external medium R. Model order encoding, reduced arithmetic, simplified switching and line capacity; not cycle-accurate historical EDVAC or a claim of minimality/universality. Clock is exact for this explicitly defined model only.

Engine tests executed: no fetch completion before 32 pulses; 32-pulse fetch; serial addition and store through M; input via M and output via M; serial subtraction and branch; tagged immediate number; reject order as number; negative two's complement result. Browser visual validation pending.
