## Key establishment (Codespaces Run)

Times in milliseconds: the median and interquartile range (IQR) of 100 runs (20 for RSA keygen), leaving out the warm-up run.

| Algorithm | keygen median | keygen IQR | encapsulate median | encapsulate IQR | decapsulate median | decapsulate IQR |
|---|---:|---:|---:|---:|---:|---:|
| RSA-OAEP-3072 | 233 | 125 | 0.0484 | 0.000354 | 0.954 | 0.259 |
| RSA-OAEP-7680 | 6240 | 8080 | 0.302 | 0.0730 | 41.5 | 0.514 |
| ECDH-P-256 | 0.0140 | 0.000136 | 0.0916 | 0.0180 | 0.0751 | 0.0138 |
| ECDH-P-384 | 0.123 | 0.00652 | 0.466 | 0.114 | 0.315 | 0.0450 |
| ECDH-P-521 | 0.135 | 0.0114 | 0.479 | 0.0289 | 0.335 | 0.0925 |
| X25519 | 0.0469 | 0.0200 | 0.0735 | 0.0204 | 0.0376 | 0.000696 |
| ML-KEM-768 | 0.0941 | 0.00699 | 0.0224 | 0.000153 | 0.0340 | 0.000759 |
| ML-KEM-1024 | 0.192 | 0.0686 | 0.0306 | 0.000274 | 0.0461 | 0.0158 |

## Digital signatures (Codespaces Run)

Times in milliseconds: the median and interquartile range (IQR) of 100 runs (20 for RSA keygen), leaving out the warm-up run.

| Algorithm | keygen median | keygen IQR | sign median | sign IQR | verify median | verify IQR |
|---|---:|---:|---:|---:|---:|---:|
| RSA-PSS-3072 | 202 | 184 | 0.943 | 0.0278 | 0.0488 | 0.000491 |
| RSA-PSS-7680 | 8060 | 8730 | 41.5 | 0.706 | 0.258 | 0.00818 |
| ECDSA-P-256 | 0.0140 | 0.000112 | 0.0272 | 0.000217 | 0.0936 | 0.0226 |
| ECDSA-P-384 | 0.123 | 0.00760 | 0.177 | 0.0252 | 0.401 | 0.268 |
| ECDSA-P-521 | 0.133 | 0.00680 | 0.273 | 0.136 | 0.474 | 0.0234 |
| Ed25519 | 0.0337 | 0.000277 | 0.0505 | 0.0136 | 0.112 | 0.0168 |
| ML-DSA-44 | 0.116 | 0.0524 | 0.429 | 0.407 | 0.115 | 0.00706 |
| ML-DSA-65 | 0.192 | 0.0686 | 0.646 | 0.843 | 0.175 | 0.00900 |
| ML-DSA-87 | 0.257 | 0.0242 | 0.888 | 0.617 | 0.272 | 0.00927 |

## Authenticated encryption (Codespaces Run)

Times in milliseconds: the median and interquartile range (IQR) of 100 runs (20 for RSA keygen), leaving out the warm-up run.

| Algorithm | Message (B) | encrypt median | encrypt IQR | decrypt median | decrypt IQR |
|---|---:|---:|---:|---:|---:|
| AES-128-GCM | 64 | 0.000973 | 0.000493 | 0.000563 | 0.000408 |
| AES-128-GCM | 1,024 | 0.000739 | 0.0000250 | 0.000667 | 0.000468 |
| AES-128-GCM | 16,384 | 0.00198 | 0.0000480 | 0.00187 | 0.0000855 |
| AES-128-GCM | 1,048,576 | 0.118 | 0.0112 | 0.0949 | 0.0205 |
| AES-256-GCM | 64 | 0.000645 | 0.0000495 | 0.000606 | 0.000466 |
| AES-256-GCM | 1,024 | 0.000809 | 0.0000340 | 0.000713 | 0.000279 |
| AES-256-GCM | 16,384 | 0.00217 | 0.0000517 | 0.00213 | 0.0000645 |
| AES-256-GCM | 1,048,576 | 0.129 | 0.0235 | 0.127 | 0.0200 |
| ChaCha20-Poly1305 | 64 | 0.00242 | 0.000300 | 0.00165 | 0.000253 |
| ChaCha20-Poly1305 | 1,024 | 0.00181 | 0.000167 | 0.00176 | 0.000191 |
| ChaCha20-Poly1305 | 16,384 | 0.00650 | 0.000122 | 0.00643 | 0.000116 |
| ChaCha20-Poly1305 | 1,048,576 | 0.339 | 0.0454 | 0.336 | 0.0224 |
| AES-256-GCM-SIV | 64 | 0.00256 | 0.000230 | 0.00200 | 0.000229 |
| AES-256-GCM-SIV | 1,024 | 0.00447 | 0.00145 | 0.00330 | 0.0000810 |
| AES-256-GCM-SIV | 16,384 | 0.0368 | 0.0131 | 0.0328 | 0.0125 |
| AES-256-GCM-SIV | 1,048,576 | 1.99 | 0.0288 | 2.00 | 0.0393 |
