# SPDX-License-Identifier: Apache-2.0
"""Runs src/ArcLibre/s/DOSFSReloc, as encoded, in a small ARM2 interpreter."""

import os
import random
import re
import struct
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools"))
import dosfs_reloc_table as reloc_table
from dosfs_reloc_table import append, run_model

MASK = 0xFFFFFFFF
PC_BITS = 0x03FFFFFC
PSR_BITS = 0xFC000003

# Encoded by hand: each source line beside its instruction word.
LISTING = [
    ("STMFD sp!, {r0-r5, lr}",     0xE92D403F),
    ("ADR r0, Start",              0xE24F000C),  # SUB r0, pc, #12
    ("ADR r1, LastBase",           0xE28F103C),  # ADD r1, pc, #60
    ("LDMIA r1, {r2-r4}",          0xE891001C),
    ("SUB r0, r0, r3",             0xE0400003),
    ("SUBS r2, r0, r2",            0xE0502002),
    ("LDMEQFD sp!, {r0-r5, pc}^",  0x08FD803F),
    ("STR r0, [r1], #12",          0xE481000C),
    ("SUB r0, r0, #4",             0xE2400004),
    ("LDRB r3, [r1], #1",          0xE4D13001),
    ("CMP r3, #0",                 0xE3530000),
    ("ADDEQ r0, r0, #1020",        0x02800FFF),
    ("BEQ NextByte",               0x0AFFFFFB),
    ("LDR r5, [r0, r3, LSL #2]!",  0xE7B05103),
    ("ADD r5, r5, r2",             0xE0855002),
    ("STR r5, [r0]",               0xE5805000),
    ("SUBS r4, r4, #1",            0xE2544001),
    ("BNE NextByte",               0x1AFFFFF6),
    ("LDMFD sp!, {r0-r5, pc}^",    0xE8FD803F),
    ("DCD 0", 0), ("DCD 0", 0), ("DCD 0", 0),
]
CODE = b"".join(struct.pack("<I", word) for _, word in LISTING)


class Arm2:
    """Just enough ARM2 for the stub. Anything else raises an error."""

    def __init__(self, base, module, regs, psr, entry):
        self.base, self.module = base, bytearray(module)
        self.r = list(regs) + [0]           # r0-r14, then r15 (kept apart)
        self.pc, self.psr = entry, psr
        self.stack_top = regs[13]
        self.stack = bytearray(b"\xA5" * 64)
        self.writes = set()                 # module offsets written
        self.steps = 0

    def place(self, address, size):
        assert 0 <= address < 1 << 26, f"address exception: {address:#x}"
        assert address % size == 0, f"unaligned: {address:#x}"
        if self.base <= address <= self.base + len(self.module) - size:
            return self.module, address - self.base
        low = self.stack_top - len(self.stack)
        if low <= address <= self.stack_top - size:
            return self.stack, address - low
        raise AssertionError(f"access outside module and stack: {address:#x}")

    def load(self, address, size=4):
        area, at = self.place(address, size)
        return int.from_bytes(area[at:at + size], "little")

    def store(self, address, value):
        area, at = self.place(address, 4)
        area[at:at + 4] = value.to_bytes(4, "little")
        if area is self.module:
            self.writes.add(at)

    def passes(self, cond):
        z = bool(self.psr & 1 << 30)
        return {0: z, 1: not z, 14: True}[cond]

    def rn(self, n):
        # r15 as first operand or base: the PC alone, without the PSR.
        return (self.pc + 8) & PC_BITS if n == 15 else self.r[n]

    def rm(self, op):
        assert op & 0xF != 15 and not op & 0x70, "operand form not modelled"
        return self.r[op & 0xF] << (op >> 7 & 31) & MASK

    def step(self):
        op = self.load(self.pc)
        self.steps += 1
        next_pc = self.pc + 4
        if self.passes(op >> 28):
            kind = op >> 25 & 7
            if kind in (0, 1):
                self.data(op)
            elif kind in (2, 3):
                self.single(op)
            elif kind == 4:
                next_pc = self.block(op, next_pc)
            elif kind == 5 and not op & 1 << 24:
                offset = (op & 0xFFFFFF) - ((op & 0x800000) << 1)
                next_pc = (self.pc + 8 + offset * 4) & PC_BITS
            else:
                raise AssertionError(f"not modelled: {op:08X}")
        self.pc = next_pc

    def data(self, op):
        a, rd = self.rn(op >> 16 & 15), op >> 12 & 15
        if op & 1 << 25:
            turn = (op >> 8 & 15) * 2
            b = ((op & 0xFF) >> turn | (op & 0xFF) << (32 - turn)) & MASK
        else:
            b = self.rm(op)
        what = op >> 21 & 15
        sets = op >> 20 & 1
        if what in (2, 10):                 # SUB, CMP
            result, carry = (a - b) & MASK, a >= b
            overflow = (a ^ b) & (a ^ result)
        elif what == 4:                     # ADD
            result, carry = (a + b) & MASK, a + b > MASK
            overflow = ~(a ^ b) & (a ^ result)
        else:
            raise AssertionError(f"not modelled: {op:08X}")
        if what == 10:
            assert sets and rd == 0
        else:
            assert rd != 15, "write to r15 not modelled"
            self.r[rd] = result
        if sets:
            self.psr = (self.psr & 0x0FFFFFFF | (result >> 31) << 31
                        | (result == 0) << 30 | carry << 29
                        | (overflow >> 31 & 1) << 28)

    def single(self, op):
        n, rd = op >> 16 & 15, op >> 12 & 15
        pre, up, byte, back, load = (op >> bit & 1 for bit in (24, 23, 22, 21, 20))
        assert n != 15 and rd != 15 and (pre or not back)
        offset = self.rm(op) if op & 1 << 25 else op & 0xFFF
        moved = (self.r[n] + (offset if up else -offset)) & MASK
        address = moved if pre else self.r[n]
        writes_back = back or not pre
        if load:
            value = self.load(address, 1 if byte else 4)
        else:
            assert not byte
            self.store(address, self.r[rd])
        if writes_back:
            assert rd != n
            self.r[n] = moved
        if load:
            self.r[rd] = value

    def block(self, op, next_pc):
        n, names = op >> 16 & 15, [i for i in range(16) if op >> i & 1]
        pre, up, hat, back, load = (op >> bit & 1 for bit in (24, 23, 22, 21, 20))
        assert n != 15 and n not in names
        start = self.r[n] if up else self.r[n] - 4 * len(names)
        end = start + 4 * len(names) if up else start
        assert pre != up, "only IA and DB are modelled"
        assert not hat or (load and 15 in names), "user bank transfer"
        assert load or 15 not in names
        for i, name in enumerate(names):
            if not load:
                self.store(start + 4 * i, self.r[name])
            elif name == 15:
                value = self.load(start + 4 * i)
                next_pc = value & PC_BITS
                if hat:
                    self.psr = value & PSR_BITS
            else:
                self.r[name] = self.load(start + 4 * i)
        if back:
            self.r[n] = end
        return next_pc


def make_image(words, seed=1):
    rng = random.Random(seed)
    return b"".join(struct.pack("<I", rng.getrandbits(32)) for _ in range(words))


class StubTest(unittest.TestCase):
    seed = 0

    def call(self, module, image_len, base, psr=0x00000003):
        """Run the stub once and check everything the contract promises."""
        StubTest.seed += 1
        rng = random.Random(StubTest.seed)
        regs = [rng.getrandbits(32) for _ in range(15)]
        # Keep the stack and return address clear of the module.
        high = base < 0x02000000
        regs[13] = 0x03F00000 if high else 0x00100000
        back_to = 0x03E00000 if high else 0x00080000
        regs[14] = back_to | psr            # what BL leaves in lr
        cpu = Arm2(base, module, regs, psr, base + image_len)
        while cpu.pc != back_to:
            cpu.step()
            self.assertEqual(cpu.psr & 0x0C000003, psr & 0x0C000003)
        self.assertEqual(cpu.r[:14], regs[:14])
        self.assertEqual(cpu.psr, psr)
        result = bytes(cpu.module)
        self.assertEqual(result, run_model(module, image_len, base))
        return result, cpu

    def journey(self, words, sites, link, bases):
        image = make_image(words)
        size = len(image)
        module = append(image, CODE, link, sites)
        field = size + len(CODE) - 12
        applied = link
        for base in bases:
            module, cpu = self.call(module, size, base)
            # Expected result worked out from the site list, not the table.
            want = list(struct.unpack(f"<{words}I", image))
            for site in sites:
                want[site // 4] = (want[site // 4] + base - link) & MASK
            self.assertEqual(module[:size], struct.pack(f"<{words}I", *want))
            self.assertEqual(module[field:field + 4], struct.pack("<I", base))
            allowed = set() if base == applied else set(sites) | {field}
            self.assertEqual(cpu.writes, allowed)
            applied = base
        return module

    def test_listing_matches_source(self):
        path = os.path.join(REPO, "src/ArcLibre/s/DOSFSReloc")
        with open(path) as source:
            lines = source.read().splitlines()
        self.assertEqual(lines[0], "; SPDX-License-Identifier: Apache-2.0")
        found, labels = [], {}
        for line in lines:
            text = line.split(";")[0].rstrip()
            if text and not text[0].isspace():
                labels[text] = 4 * len(found)
            elif text.split() and text.split()[0] not in ("AREA", "END"):
                found.append(re.sub(r"\s+", " ", text.strip()))
        self.assertEqual(found, [text for text, _ in LISTING])
        self.assertEqual(labels, {"Start": 0, "NextByte": 36, "LastBase": 76,
                                  "ImageSize": 80, "SiteCount": 84})
        self.assertEqual(len(CODE), reloc_table.STUB_SIZE)
        self.assertLess(len(CODE), 256)

    def test_moves(self):
        link = 0x8000
        final = self.journey(
            600, [0, 4, 100, 1020, 1024, 2396], link,
            [0x01800000, 0x01800000, 0x01923450, 0x01811114, 0x01811114, link, link])
        self.assertEqual(final[:2400], make_image(600))

    def test_zero_displacement_at_first_call(self):
        self.journey(16, [0, 60], 0x01800000, [0x01800000, 0x01800000])

    def test_link_base_zero_and_large(self):
        self.journey(16, [0, 60], 0, [0x01800000, 0x02000000, 4, 0])
        self.journey(16, [0, 60], 0xFFFF0000, [0x01800000, 0x40])

    def test_one_site(self):
        for site in (0, 4, 1016, 1020, 1024, 2036, 2040, 2044, 7996):
            self.journey(2000, [site], 0x8000, [0x01800000, 0x01700000])

    def test_thousands_of_sites(self):
        words = 60000
        picks = sorted(random.Random(7).sample(range(1, words - 1), 5000))
        sites = [0] + [4 * p for p in picks] + [4 * (words - 1)]
        self.journey(words, sites, 0x8000, [0x01800000, 0x01800000, 0x01000000, 0x8000])

    def test_largest_image(self):
        words = (1 << 18) - 1
        self.journey(words, [4 * (words - 1)], 0x8000, [0x01800000, 0x00200000])
        self.journey(words, [0, 4 * (words - 1)], 0x8000, [0x01800000])

    def test_random_layouts(self):
        rng = random.Random(11)
        for _ in range(150):
            words = rng.randint(1, 3000)
            count = rng.randint(1, min(words, 60))
            sites = [4 * w for w in sorted(rng.sample(range(words), count))]
            bases = [4 * rng.randrange(0x800000, 0xF00000) for _ in range(3)]
            bases = [b & 0x01FFFFFC | 0x00400000 for b in bases]
            self.journey(words, sites, 4 * rng.randrange(1 << 30), bases)

    def test_every_flag_and_interrupt_state(self):
        image = make_image(300)
        module = append(image, CODE, 0x8000, [0, 1196])
        for top in range(64):
            psr = top << 26 | 3
            moved, _ = self.call(module, 1200, 0x01800000, psr)
            self.call(moved, 1200, 0x01800000, psr)

    def test_table_bytes(self):
        def table(sites):
            return append(bytes(4000), CODE, 0, sites)[4000 + len(CODE):]
        self.assertEqual(table([0]), b"\x01\0\0\0")
        self.assertEqual(table([0, 4, 12]), b"\x01\x01\x02\0")
        self.assertEqual(table([1016]), b"\xff\0\0\0")
        self.assertEqual(table([1020]), b"\0\x01\0\0")
        self.assertEqual(table([2036]), b"\0\xff\0\0")
        self.assertEqual(table([2040]), b"\0\0\x01\0")

    def test_bad_input_rejected(self):
        image = bytes(64)
        bad = [
            (b"", CODE, 0, [0]), (bytes(63), CODE, 0, [0]),
            (bytes(1 << 20), CODE, 0, [0]),
            (image, CODE[:-4], 0, [0]), (image, CODE + bytes(4), 0, [0]),
            (image, CODE[:-1] + b"\x01", 0, [0]),
            (image, CODE, 2, [0]), (image, CODE, -4, [0]),
            (image, CODE, 1 << 32, [0]), (image, CODE, 0.0, [0]),
            (image, CODE, 0, []), (image, CODE, 0, [2]), (image, CODE, 0, [-4]),
            (image, CODE, 0, [64]), (image, CODE, 0, [8, 4]),
            (image, CODE, 0, [4, 4]), (image, CODE, 0, ["4"]),
            (image, CODE, 0, [True]),
        ]
        for args in bad:
            with self.subTest(args=args[2:]), self.assertRaises(ValueError):
                append(*args)

    def test_model_rejects_bad_modules(self):
        good = append(bytes(64), CODE, 0, [0, 60])
        size = 64 + len(CODE)
        bad = [
            (good[:100], 64, 0), (good, 60, 0), (good, 64, 2),
            (good, 64, 0x03FFFFFC), (good[:size], 64, 0),
            (good[:size] + b"\x01\x10\0\0", 64, 0),
            (good[:size - 4] + bytes(4) + good[size:], 64, 0),
        ]
        for args in bad:
            with self.subTest(args=args[1:]), self.assertRaises(ValueError):
                run_model(*args)


if __name__ == "__main__":
    unittest.main(verbosity=2)
