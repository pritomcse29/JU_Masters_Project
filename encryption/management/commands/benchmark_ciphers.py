import csv
import time

from django.core.management.base import BaseCommand

from encryption.ciphers import ALGORITHMS, encrypt, decrypt


class Command(BaseCommand):
    help = 'Benchmark the three ciphers'

    def handle(self, *args, **options):
        text = '01711111111'
        runs = 2000
        rows = [['algorithm', 'encrypt_ms', 'decrypt_ms', 'stored_size_chars']]

        for algo in ALGORITHMS:
            start = time.perf_counter()
            for _ in range(runs):
                record = encrypt(text, algo)
            enc_ms = (time.perf_counter() - start) * 1000 / runs

            start = time.perf_counter()
            for _ in range(runs):
                decrypt(record)
            dec_ms = (time.perf_counter() - start) * 1000 / runs

            size = len(record['ciphertext']) + len(record['nonce'])
            rows.append([algo, round(enc_ms, 4), round(dec_ms, 4), size])
            self.stdout.write(f'{algo}: enc {enc_ms:.4f} ms, dec {dec_ms:.4f} ms, size {size}')

        with open('benchmark_results.csv', 'w', newline='') as f:
            csv.writer(f).writerows(rows)
        self.stdout.write('Saved: benchmark_results.csv')