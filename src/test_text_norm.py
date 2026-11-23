from text_norm import normalise, is_sinhala_only

CASES = [
    ("එළ එළ ජය වේවා!", "එළ එළ ජය වේවා"),
    ("ගුරුවරයාට ඇහුම්කන් දීම,", "ගුරුවරයාට ඇහුම්කන් දීම"),
    ("ශ්\u200dරේෂ්ඨ ජාතියක්", "ශ්රේෂ්ඨ ජාතියක්"),
    ("උපසි\u200dරැසි දානවද?", "උපසිරැසි දානවද"),
    ("කතාවක්\u200c ද", "කතාවක් ද"),
    ("පේනව\u200bනේ", "පේනවනේ"),
    ("ත්\u200dරිපිටකයේ “කිසියම්” පරිවර්තනයක්", "ත්රිපිටකයේ කිසියම් පරිවර්තනයක්"),
    ("‘සර්’ කියලා.", "සර් කියලා"),
    ("සැයු – මෙය මාගේ", "සැයු මෙය මාගේ"),
    ("කම්කරු /ශිල්පීන්ටත්", "කම්කරු ශිල්පීන්ටත්"),
    ("එනම්; තැවේ, රත්වේ", "එනම් තැවේ රත්වේ"),
    ("එපා»කෙසේ ද?", "එපා කෙසේ ද"),
    ("ජය! ~ ජය! ~.", "ජය ජය"),
    ("කියලයි\x94 හොයන්නේ", "කියලයි හොයන්නේ"),
    ("  Ananda   College ", "ananda college"),
    ("", ""),
]

def test_normalise():
    for raw, want in CASES:
        assert normalise(raw) == want, (raw, normalise(raw), want)
        assert normalise(normalise(raw)) == normalise(raw)

def test_is_sinhala_only():
    assert is_sinhala_only("මා හට තිබේ.")
    assert is_sinhala_only("එවන් ශ්\u200dරේෂ්ඨ ජාතියක්")
    assert not is_sinhala_only("day offices")
    assert not is_sinhala_only("navaratna and gold luxmi temple")
    assert not is_sinhala_only("ඉරිදා අපරභාග 8.10 ට ලබයි.")
    assert not is_sinhala_only("15%ක් හා")
    assert not is_sinhala_only("යුතුªයැයි සැලකේ")
    assert not is_sinhala_only("µම් තෙල්")
    assert not is_sinhala_only("")
    assert not is_sinhala_only("?!")

if __name__ == "__main__":
    test_normalise(); test_is_sinhala_only(); print("all tests passed")
