from __future__ import annotations

import struct

SCRCPY_VERSION = "5.1"
TYPE_INJECT_KEYCODE = 0
TYPE_INJECT_TOUCH_EVENT = 2
ACTION_DOWN = 0
ACTION_UP = 1
ACTION_MOVE = 2
KEY_ACTION_DOWN = 0
KEY_ACTION_UP = 1
POINTER_ID_GENERIC_FINGER = -2
DEFAULT_TOUCH_HOLD_S = 0.03

__all__ = [
    "ACTION_DOWN",
    "ACTION_MOVE",
    "ACTION_UP",
    "DEFAULT_TOUCH_HOLD_S",
    "KEY_ACTION_DOWN",
    "KEY_ACTION_UP",
    "POINTER_ID_GENERIC_FINGER",
    "SCRCPY_VERSION",
    "TYPE_INJECT_KEYCODE",
    "TYPE_INJECT_TOUCH_EVENT",
    "keycode_message",
    "touch_message",
]


def touch_message(
    action: int,
    x: int,
    y: int,
    width: int,
    height: int,
    pressure: float = 1.0,
) -> bytes:
    pointer_id = POINTER_ID_GENERIC_FINGER & 0xFFFFFFFFFFFFFFFF
    pressure_u16 = int(round(float(pressure) * 65535))
    return struct.pack(
        ">BBQiiHHHII",
        TYPE_INJECT_TOUCH_EVENT,
        int(action),
        pointer_id,
        int(x),
        int(y),
        int(width),
        int(height),
        pressure_u16,
        0,
        0,
    )


def keycode_message(
    action: int,
    keycode: int,
    repeat: int = 0,
    meta_state: int = 0,
) -> bytes:
    return struct.pack(
        ">BBIII",
        TYPE_INJECT_KEYCODE,
        int(action),
        int(keycode),
        int(repeat),
        int(meta_state),
    )
