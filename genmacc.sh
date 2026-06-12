#!/bin/bash

OUT="outmacc.txt"
>> "$OUT"  # kosongin file

# Generate 500 MAC unik, pakai OUI random valid
for i in {1..500}; do
    # Byte pertama harus unicast + locally administered: x2, x6, xA, xE
    mac=$(printf 'x%02x:%02x:%02x:%02x:%02x:%02x' \
        $(( (RANDOM%4)*4 + 2 )) \
        $((RANDOM%256)) $((RANDOM%256)) $((RANDOM%256)) $((RANDOM%256)) $((RANDOM%256)))
    echo "${mac//x/}" >> "$OUT"
done

echo "500 MAC tersimpan di $OUT"
sort -u "$OUT" -o "$OUT"  # hapus duplikat kalau ada
echo "Total unik: $(wc -l < "$OUT")"

