import csv
p = {}
for r in csv.DictReader(open('gatt.csv')):
    b = bytes.fromhex(r['Value'])
    p[int.from_bytes(b[:2], 'little')] = b[2:]
print(b''.join(p[k] for k in sorted(p)).decode())