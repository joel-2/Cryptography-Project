## Key establishment (My Machine)

Times in milliseconds: the median and interquartile range (IQR) of 100 runs (20 for RSA keygen), leaving out the warm-up run.

| Algorithm | keygen median | keygen IQR | encapsulate median | encapsulate IQR | decapsulate median | decapsulate IQR |
|---|---:|---:|---:|---:|---:|---:|
| RSA-OAEP-3072 | 74.0 | 83.3 | 0.0347 | 0.0435 | 1.29 | 0.0394 |
| RSA-OAEP-7680 | 4650 | 6420 | 0.178 | 0.00492 | 28.3 | 1.01 |
| ECDH-P-256 | 0.0121 | 0.00937 | 0.0623 | 0.00380 | 0.0508 | 0.00367 |
| ECDH-P-384 | 0.552 | 0.0108 | 1.11 | 0.0203 | 0.566 | 0.0335 |
| ECDH-P-521 | 1.26 | 0.0476 | 2.52 | 0.0787 | 1.26 | 0.0407 |
| X25519 | 0.0252 | 0.000400 | 0.0502 | 0.00255 | 0.0257 | 0.0129 |
| ML-KEM-768 | 0.112 | 0.00513 | 0.0290 | 0.00498 | 0.0432 | 0.00100 |
| ML-KEM-1024 | 0.160 | 0.00765 | 0.0391 | 0.000875 | 0.0587 | 0.00158 |

## Digital signatures (My Machine)

Times in milliseconds: the median and interquartile range (IQR) of 100 runs (20 for RSA keygen), leaving out the warm-up run.

| Algorithm | keygen median | keygen IQR | sign median | sign IQR | verify median | verify IQR |
|---|---:|---:|---:|---:|---:|---:|
| RSA-PSS-3072 | 109 | 129 | 1.36 | 0.0340 | 0.0350 | 0.000800 |
| RSA-PSS-7680 | 5050 | 4200 | 28.1 | 1.06 | 0.179 | 0.00683 |
| ECDSA-P-256 | 0.0125 | 0.00100 | 0.0228 | 0.0142 | 0.0515 | 0.00768 |
| ECDSA-P-384 | 0.554 | 0.0301 | 0.572 | 0.0182 | 0.481 | 0.0403 |
| ECDSA-P-521 | 1.25 | 0.0347 | 1.33 | 0.0639 | 1.09 | 0.104 |
| Ed25519 | 0.0271 | 0.00235 | 0.0284 | 0.00278 | 0.0735 | 0.0138 |
| ML-DSA-44 | 0.0770 | 0.00407 | 0.385 | 0.330 | 0.0815 | 0.00398 |
| ML-DSA-65 | 0.139 | 0.00705 | 0.577 | 0.544 | 0.131 | 0.00790 |
| ML-DSA-87 | 0.193 | 0.0223 | 0.528 | 0.464 | 0.211 | 0.0139 |

## Authenticated encryption (My Machine)

Times in milliseconds: the median and interquartile range (IQR) of 100 runs (20 for RSA keygen), leaving out the warm-up run.

| Algorithm | Message (B) | encrypt median | encrypt IQR | decrypt median | decrypt IQR |
|---|---:|---:|---:|---:|---:|
| AES-128-GCM | 64 | 0.000700 | 0.000375 | 0.000600 | 0.000100 |
| AES-128-GCM | 1,024 | 0.000750 | 0.000100 | 0.000800 | 0.000100 |
| AES-128-GCM | 16,384 | 0.00290 | 0.0000750 | 0.00300 | 0.000100 |
| AES-128-GCM | 1,048,576 | 0.160 | 0.00495 | 0.144 | 0.00617 |
| AES-256-GCM | 64 | 0.000600 | 0.000100 | 0.000600 | 0.000100 |
| AES-256-GCM | 1,024 | 0.000800 | 0.000100 | 0.000800 | 0.0000750 |
| AES-256-GCM | 16,384 | 0.00325 | 0.000100 | 0.00310 | 0.000200 |
| AES-256-GCM | 1,048,576 | 0.170 | 0.0112 | 0.175 | 0.00918 |
| ChaCha20-Poly1305 | 64 | 0.00120 | 0.000100 | 0.000700 | 0.000100 |
| ChaCha20-Poly1305 | 1,024 | 0.00110 | 0.000100 | 0.00120 | 0.0000750 |
| ChaCha20-Poly1305 | 16,384 | 0.00700 | 0.000200 | 0.00700 | 0 |
| ChaCha20-Poly1305 | 1,048,576 | 0.412 | 0.0223 | 0.422 | 0.0142 |
| AES-256-GCM-SIV | 64 | 0.00140 | 0.000200 | 0.00130 | 0.000200 |
| AES-256-GCM-SIV | 1,024 | 0.00320 | 0.000200 | 0.00300 | 0.000200 |
| AES-256-GCM-SIV | 16,384 | 0.0317 | 0.00137 | 0.0294 | 0.00302 |
| AES-256-GCM-SIV | 1,048,576 | 2.10 | 0.155 | 1.94 | 0.0819 |
