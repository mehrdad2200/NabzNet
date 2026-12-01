"""نقشه‌ی خشکی جهان (ماسک بیتی کم‌حجم)."""
import base64


WORLD_MASK_B64 = "eNq1Vb1uE0EQns2BzoXti6hSWLlISLSkTGHhPAYdlqBEwh0pkHejSNAg8QCAwpv4JKLQxTwAkdcBKRRIuQhQDvlyy8zsz52FO2CLvb25b7/55mf3AP7RSCth9B/WgcGRQxuGAOHr2lOyFpBm+BJ7czy6+oxmBY8A1iHJnPnB6xIkUuDYA1lBqtjbqckjY2jZ7aATnUEr+ihmU5kPSMYOzMmHKcU+ztX1bN+UqKboGDdSmn6N0wIdmzC+83w4ryItFsGaH9L8tp+oFkgZzIImvYmyIDkPVpW8Q4eiQmXrYw8+B+gjvExRmjiYOitQYhJjFhg09AfOiowIwp0TVBxfeN6MEhLxCsP31rLF2cDVBT6DCJs8Wm0DebDjB1sTrghgUicspNolKwVDlZCLvM/gEw+mSOIzjIHFKc9Mi2d3ZhWF+KllK2iJY3Nkroj4oQVLW6c0v83Ex1xLcqgZ/JKDqXrgHJZuD4+56wLzNYM6ksq3TNmxTFVVRw1wN9t1rXfVAMNe12VQ5jhtkWkdOY53vL+4dBSoW84LC57owYtvW45CeHHXZZTLyDOLwkZvZrApCg+GWDnmTGTpgfLmDeMKCW0xuh84KHcp10bfEgF8kxLNUawJ9aY+bcgRTzmFj3tQcxQcOKqM3qvGIVTsEZe9RTiFMWeGTwt8uAxoSWbBVeiOnxwFMMlLOD/D0VgHMMsjsNAidyQRHW4HFmXnedBMCmx9obUbNJOCxJzxyxcvI2F1phrSS6lvhFAYfGJvHBCeg0hNrtl5XicpI3DPelGqmSR5mTGiDEniPq/aVr8PMOIgpLZ0oZUGtC0qG31sweTCXVANMAkSuW0U6Zs04u8bvG4jlVMXvnMSlIs7LpqX6giGdjFuWiPoOnCTArZ9L5XLN/PIu1iyrrln8Lf0OWmtvPpHK62Rgv81VsuIVoNddQZbqalLBffslol5xdeob3Ptfgfu8qeSweCnP7D+hnb3hW7cuNTywn1tYnHr1P4DC7MEdltT2bBWSz+j2pyYvx+/AYe06RM="


_WORLD = {"bits": None}


def world_land():
    """ماسک خشکی جهان (۱۸۰×۹۰ سلول، هر سلول ۲ درجه) → bytes؛ بیت‌ها سطر به سطر از شمال به جنوب"""
    if _WORLD["bits"] is None:
        import zlib
        _WORLD["bits"] = zlib.decompress(base64.b64decode(WORLD_MASK_B64))
    return _WORLD["bits"]


def world_cells():
    b = world_land()
    return [(i % 180, i // 180) for i in range(180 * 90) if (b[i >> 3] >> (7 - (i & 7))) & 1]
