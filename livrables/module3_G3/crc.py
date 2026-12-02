def crc16(data):
    crc = 0xFFFF                      # valeur initiale
    for octet in data:
        crc ^= octet << 8             # injecte l'octet en haut
        for _ in range(8):
            if crc & 0x8000:          # bit de poids fort à 1 ?
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF             # reste sur 16 bits
    return crc

if __name__ == "__main__":
    r = crc16(b"123456789")
    print(f"CRC = 0x{r:04X}")
    assert r == 0x29B1