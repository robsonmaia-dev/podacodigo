"""
ico_packer.py
Montagem binária pura do formato .ICO oficial do Windows.
"""

import struct
from typing import List, Tuple

def montar_ico(lista_pngs: List[Tuple[int, bytes]]) -> bytes:
    count = len(lista_pngs)
    header = struct.pack("<HHH", 0, 1, count)

    offset = 6 + (16 * count)
    diretorio = bytearray()
    corpo = bytearray()

    for size, data in lista_pngs:
        w_byte = 0 if size >= 256 else size
        h_byte = 0 if size >= 256 else size
        tamanho = len(data)
        diretorio.extend(struct.pack("<BBBBHHII", w_byte, h_byte, 0, 0, 1, 32, tamanho, offset))
        corpo.extend(data)
        offset += tamanho

    return header + bytes(diretorio) + bytes(corpo)