"""SCPS-15104 EE virtual addresses. Only valid for the verified disc and patch."""
EE_SIZE = 0x2000000
EE_FILE_BIAS = 0xfff00
ATLAS = 0x1a1bb4      # Offset calculation for positive ASCII glyph indices
PAD = 0x1a1be0        # Debug pad code inside reclaimed atlas instructions
POLL = 0x1a1c0c       # Counter, injected mask, last pad pointer (three u32s)
CONTROL = POLL + 4
PAD_SITE = 0x2eace4   # Input after active-high merge
ASCII_SITE = 0x1a1ddc
FALLBACK = 0x1a1de4   # Counted fill loop for missing glyphs
WIDTH = 0x1a1e18      # Read packed metrics for ASCII
METRICS = 0x1a1e70
SECONDARY_WIDTH = 0x26326c
SECONDARY_SAVE = 0x262e48
SECONDARY_LOAD = 0x262e78
BOX_CURSOR = 0x2130dc
BOX_SPACE = 0x212fec
# Animated event windows use separate glyph dispatch and animation positioning.
EVENT_DISPATCH = 0x1a30f0
EVENT_ADVANCE = 0x1a1e44  # Between the ASCII lookup and the packed table
EMIT_GLYPH = 0x212a70
EVENT_CENTER = 0x23e3b4
EVENT_LEFT = 0x23e3e0
EVENT_FADE = 0x23e400
# First cast menu only. All of these can move together by 32 bytes.
CAST_SHIFTS = (-32, 0, 32)
CAST_NAME = 0x1894c61
# Pointer field -> payload, length field immediately before pointer
PROFILES = {0x18de698:0x18dd320, 0x18e1148:0x18dd900, 0x18e3cc8:0x18de000}
