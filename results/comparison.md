# Run 1 vs run 2

Median times in milliseconds, computed from results/run-1/raw.csv (laptop, Intel Core Ultra 7 155H, Windows 11) and results/run-2/raw.csv (GitHub Codespaces, Intel Xeon Platinum 8573C, 2 vCPUs, Ubuntu 24.04). Ratio = run 2 / run 1: below 1 means faster in Codespaces, above 1 means slower.

## Key establishment

| Algorithm | Operation | Run 1 (laptop) | Run 2 (Codespaces) | Ratio |
|---|---|---:|---:|---:|
| RSA-OAEP-3072 | keygen | 74.0 | 233 | 3.15 |
| RSA-OAEP-3072 | encapsulate | 0.0347 | 0.0484 | 1.40 |
| RSA-OAEP-3072 | decapsulate | 1.29 | 0.954 | 0.74 |
| RSA-OAEP-7680 | keygen | 4650 | 6240 | 1.34 |
| RSA-OAEP-7680 | encapsulate | 0.178 | 0.302 | 1.69 |
| RSA-OAEP-7680 | decapsulate | 28.3 | 41.5 | 1.47 |
| ECDH-P-256 | keygen | 0.0121 | 0.0140 | 1.15 |
| ECDH-P-256 | encapsulate | 0.0623 | 0.0916 | 1.47 |
| ECDH-P-256 | decapsulate | 0.0508 | 0.0751 | 1.48 |
| ECDH-P-384 | keygen | 0.552 | 0.123 | 0.22 |
| ECDH-P-384 | encapsulate | 1.11 | 0.466 | 0.42 |
| ECDH-P-384 | decapsulate | 0.566 | 0.315 | 0.56 |
| ECDH-P-521 | keygen | 1.26 | 0.135 | 0.11 |
| ECDH-P-521 | encapsulate | 2.52 | 0.479 | 0.19 |
| ECDH-P-521 | decapsulate | 1.26 | 0.335 | 0.27 |
| X25519 | keygen | 0.0252 | 0.0469 | 1.86 |
| X25519 | encapsulate | 0.0502 | 0.0735 | 1.46 |
| X25519 | decapsulate | 0.0257 | 0.0376 | 1.46 |
| ML-KEM-768 | keygen | 0.112 | 0.0941 | 0.84 |
| ML-KEM-768 | encapsulate | 0.0290 | 0.0224 | 0.77 |
| ML-KEM-768 | decapsulate | 0.0432 | 0.0340 | 0.79 |
| ML-KEM-1024 | keygen | 0.160 | 0.192 | 1.20 |
| ML-KEM-1024 | encapsulate | 0.0391 | 0.0306 | 0.78 |
| ML-KEM-1024 | decapsulate | 0.0587 | 0.0461 | 0.79 |

## Digital signatures

| Algorithm | Operation | Run 1 (laptop) | Run 2 (Codespaces) | Ratio |
|---|---|---:|---:|---:|
| RSA-PSS-3072 | keygen | 109 | 202 | 1.85 |
| RSA-PSS-3072 | sign | 1.36 | 0.943 | 0.69 |
| RSA-PSS-3072 | verify | 0.0350 | 0.0488 | 1.39 |
| RSA-PSS-7680 | keygen | 5050 | 8060 | 1.60 |
| RSA-PSS-7680 | sign | 28.1 | 41.5 | 1.48 |
| RSA-PSS-7680 | verify | 0.179 | 0.258 | 1.44 |
| ECDSA-P-256 | keygen | 0.0125 | 0.0140 | 1.12 |
| ECDSA-P-256 | sign | 0.0228 | 0.0272 | 1.19 |
| ECDSA-P-256 | verify | 0.0515 | 0.0936 | 1.82 |
| ECDSA-P-384 | keygen | 0.554 | 0.123 | 0.22 |
| ECDSA-P-384 | sign | 0.572 | 0.177 | 0.31 |
| ECDSA-P-384 | verify | 0.481 | 0.401 | 0.83 |
| ECDSA-P-521 | keygen | 1.25 | 0.133 | 0.11 |
| ECDSA-P-521 | sign | 1.33 | 0.273 | 0.21 |
| ECDSA-P-521 | verify | 1.09 | 0.474 | 0.44 |
| Ed25519 | keygen | 0.0271 | 0.0337 | 1.25 |
| Ed25519 | sign | 0.0284 | 0.0505 | 1.78 |
| Ed25519 | verify | 0.0735 | 0.112 | 1.52 |
| ML-DSA-44 | keygen | 0.0770 | 0.116 | 1.51 |
| ML-DSA-44 | sign | 0.385 | 0.429 | 1.11 |
| ML-DSA-44 | verify | 0.0815 | 0.115 | 1.41 |
| ML-DSA-65 | keygen | 0.139 | 0.192 | 1.38 |
| ML-DSA-65 | sign | 0.577 | 0.646 | 1.12 |
| ML-DSA-65 | verify | 0.131 | 0.175 | 1.33 |
| ML-DSA-87 | keygen | 0.193 | 0.257 | 1.33 |
| ML-DSA-87 | sign | 0.528 | 0.888 | 1.68 |
| ML-DSA-87 | verify | 0.211 | 0.272 | 1.29 |

## Authenticated encryption

| Algorithm | Message (B) | Operation | Run 1 (laptop) | Run 2 (Codespaces) | Ratio |
|---|---|---|---:|---:|---:|
| AES-128-GCM | 64 | encrypt | 0.000700 | 0.000973 | 1.39 |
| AES-128-GCM | 64 | decrypt | 0.000600 | 0.000563 | 0.94 |
| AES-128-GCM | 1,024 | encrypt | 0.000750 | 0.000739 | 0.99 |
| AES-128-GCM | 1,024 | decrypt | 0.000800 | 0.000667 | 0.83 |
| AES-128-GCM | 16,384 | encrypt | 0.00290 | 0.00198 | 0.68 |
| AES-128-GCM | 16,384 | decrypt | 0.00300 | 0.00187 | 0.62 |
| AES-128-GCM | 1,048,576 | encrypt | 0.160 | 0.118 | 0.74 |
| AES-128-GCM | 1,048,576 | decrypt | 0.144 | 0.0949 | 0.66 |
| AES-256-GCM | 64 | encrypt | 0.000600 | 0.000645 | 1.07 |
| AES-256-GCM | 64 | decrypt | 0.000600 | 0.000606 | 1.01 |
| AES-256-GCM | 1,024 | encrypt | 0.000800 | 0.000809 | 1.01 |
| AES-256-GCM | 1,024 | decrypt | 0.000800 | 0.000713 | 0.89 |
| AES-256-GCM | 16,384 | encrypt | 0.00325 | 0.00217 | 0.67 |
| AES-256-GCM | 16,384 | decrypt | 0.00310 | 0.00213 | 0.69 |
| AES-256-GCM | 1,048,576 | encrypt | 0.170 | 0.129 | 0.76 |
| AES-256-GCM | 1,048,576 | decrypt | 0.175 | 0.127 | 0.72 |
| ChaCha20-Poly1305 | 64 | encrypt | 0.00120 | 0.00242 | 2.01 |
| ChaCha20-Poly1305 | 64 | decrypt | 0.000700 | 0.00165 | 2.36 |
| ChaCha20-Poly1305 | 1,024 | encrypt | 0.00110 | 0.00181 | 1.65 |
| ChaCha20-Poly1305 | 1,024 | decrypt | 0.00120 | 0.00176 | 1.47 |
| ChaCha20-Poly1305 | 16,384 | encrypt | 0.00700 | 0.00650 | 0.93 |
| ChaCha20-Poly1305 | 16,384 | decrypt | 0.00700 | 0.00643 | 0.92 |
| ChaCha20-Poly1305 | 1,048,576 | encrypt | 0.412 | 0.339 | 0.82 |
| ChaCha20-Poly1305 | 1,048,576 | decrypt | 0.422 | 0.336 | 0.80 |
| AES-256-GCM-SIV | 64 | encrypt | 0.00140 | 0.00256 | 1.83 |
| AES-256-GCM-SIV | 64 | decrypt | 0.00130 | 0.00200 | 1.54 |
| AES-256-GCM-SIV | 1,024 | encrypt | 0.00320 | 0.00447 | 1.40 |
| AES-256-GCM-SIV | 1,024 | decrypt | 0.00300 | 0.00330 | 1.10 |
| AES-256-GCM-SIV | 16,384 | encrypt | 0.0317 | 0.0368 | 1.16 |
| AES-256-GCM-SIV | 16,384 | decrypt | 0.0294 | 0.0328 | 1.12 |
| AES-256-GCM-SIV | 1,048,576 | encrypt | 2.10 | 1.99 | 0.95 |
| AES-256-GCM-SIV | 1,048,576 | decrypt | 1.94 | 2.00 | 1.03 |
