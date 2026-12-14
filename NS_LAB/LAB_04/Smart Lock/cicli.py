import zlib

#Ciclo 1
counter_letto_1 = 0x034e #"4e03"
counter_usato_1 = counter_letto_1 + 1
challenge_1 = bytes.fromhex("32551b06")
comando_1 = bytes.fromhex("985ce5b5756b9fa6bd341c")

plaintext_1 = bytes([0x01, counter_usato_1 & 0xff, (counter_usato_1 >> 8) & 0xff]) + challenge_1
crc_1 = zlib.crc32(plaintext_1) & 0xffffffff
plaintext_1 = plaintext_1 + crc_1.to_bytes(4, "little")
keystream_1 = bytes(c ^ p for c, p in zip(comando_1, plaintext_1))

#Ciclo 2
counter_letto_2 = 0x034f #"4f03"
counter_usato_2 = counter_letto_2 + 1
challenge_2 = bytes.fromhex("118e7a8e")
comando_2 = bytes.fromhex("9b43e596ae0a17809c8273")

plaintext_2 = bytes([0x02, counter_usato_2 & 0xff, (counter_usato_2 >> 8) & 0xff]) + challenge_2
crc_2 = zlib.crc32(plaintext_2) & 0xffffffff
plaintext_2 = plaintext_2 + crc_2.to_bytes(4, "little")
keystream_2 = bytes(c ^ p for c, p in zip(comando_2, plaintext_2))

#Ciclo 3
counter_letto_3 = 0x0350 #"5003"
counter_usato_3 = counter_letto_3 + 1
challenge_3 = bytes.fromhex("c9bfb054")
comando_3 = bytes.fromhex("9842e54e9fc0cd674f6c18")

plaintext_3 = bytes([0x01, counter_usato_3 & 0xff, (counter_usato_3 >> 8) & 0xff]) + challenge_3
crc_3 = zlib.crc32(plaintext_3) & 0xffffffff
plaintext_3 = plaintext_3 + crc_3.to_bytes(4, "little")
keystream_3 = bytes(c ^ p for c, p in zip(comando_3, plaintext_3))


print("Keystream ciclo 1:", keystream_1.hex())
print("Keystream ciclo 2:", keystream_2.hex())
print("Keystream ciclo 3:", keystream_3.hex())
