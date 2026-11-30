"""The goods that share the squat gas bottle. Their colours and marks are in RB_BOTTLED_GASES
(parts/rebirth_parts.py), which the game export reads too. Defines build_<good>() for each."""


def _bottled_gas_builder(good):
    def build():
        return rb_bottled_gas(good)
    return build


for _good in RB_BOTTLED_GASES:
    globals()['build_' + _good] = _bottled_gas_builder(_good)
