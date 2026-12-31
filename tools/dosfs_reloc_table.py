# SPDX-License-Identifier: Apache-2.0
"""Builds and models the relocation table used by the DOSFSReloc stub.

A finished module is: image, stub code, table. The last three words of the
stub are little-endian fields: last base applied, image size, site count.

The table is a string of bytes. A cursor starts one word before the image.
A byte of 1 to 255 moves the cursor that many words and marks the word there
as a site. A byte of 0 moves it 255 words and marks nothing. The table ends
at the last site; zero bytes then pad it to a whole number of words.
"""

import struct

STUB_SIZE = 88              # whole assembled stub, including its fields
FIELDS_SIZE = 12
MAX_IMAGE = 1 << 20         # images must be smaller than this
ADDRESS_LIMIT = 1 << 26
MASK = 0xFFFFFFFF


def _check_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < 0 or value % 4:
        raise ValueError(f"{name} must be a non-negative multiple of 4: {value}")


def _encode(sites):
    table = bytearray()
    cursor = -1
    for site in sites:
        gap = site // 4 - cursor
        while gap > 255:
            table.append(0)
            gap -= 255
        table.append(gap)
        cursor = site // 4
    table.extend(bytes(-len(table) % 4))
    return bytes(table)


def append(image: bytes, code: bytes, link_base: int, sites: list[int]) -> bytes:
    """Return image + filled-in stub + table. Raises ValueError on bad input."""
    if not image or len(image) % 4 or len(image) >= MAX_IMAGE:
        raise ValueError("image must be a whole number of words, 4 bytes to under 1 MB")
    if len(code) != STUB_SIZE:
        raise ValueError(f"stub is {len(code)} bytes, expected {STUB_SIZE}")
    if any(code[-FIELDS_SIZE:]):
        raise ValueError("the stub's last three words must be zero before filling in")
    _check_int("link base", link_base)
    if link_base > MASK:
        raise ValueError("link base does not fit in 32 bits")
    if not sites:
        raise ValueError("there must be at least one site")
    previous = -1
    for site in sites:
        _check_int("site", site)
        if site <= previous:
            raise ValueError(f"sites must be in ascending order without repeats: {site}")
        if site >= len(image):
            raise ValueError(f"site is outside the image: {site}")
        previous = site
    fields = struct.pack("<3I", link_base, len(image), len(sites))
    return bytes(image) + bytes(code[:-FIELDS_SIZE]) + fields + _encode(sites)


def run_model(module: bytes, image_len: int, load_base: int) -> bytes:
    """Return the module's bytes after the stub has run with it at load_base."""
    _check_int("image length", image_len)
    _check_int("load base", load_base)
    table = image_len + STUB_SIZE
    if len(module) < table:
        raise ValueError("module is too short to hold the stub")
    if load_base + len(module) > ADDRESS_LIMIT:
        raise ValueError("module does not fit in the 26-bit address space")
    fields = table - FIELDS_SIZE
    last_base, size, count = struct.unpack_from("<3I", module, fields)
    if size != image_len or count == 0:
        raise ValueError("the stub's fields are not filled in correctly")

    result = bytearray(module)
    struct.pack_into("<I", result, fields, load_base)
    word = -1
    for step in module[table:]:
        if count == 0:
            break
        word += step or 255
        if step:
            if word * 4 >= image_len:
                raise ValueError("the table runs past the end of the image")
            value = struct.unpack_from("<I", module, word * 4)[0]
            value = (value + load_base - last_base) & MASK
            struct.pack_into("<I", result, word * 4, value)
            count -= 1
    if count:
        raise ValueError("the table ends too soon")
    return bytes(result)
