from collections import Counter, defaultdict

from src.cipher import encrypt


def analyze_key_space():
    distribution = Counter()
    examples = {}

    for plaintext in range(256):
        ciphertext_to_keys = defaultdict(list)

        for key in range(256):
            ciphertext = encrypt(plaintext, key)
            ciphertext_to_keys[ciphertext].append(key)

        for ciphertext in range(256):
            keys = ciphertext_to_keys[ciphertext]
            count = len(keys)

            distribution[count] += 1

            if count not in examples:
                examples[count] = (
                    plaintext,
                    ciphertext,
                    keys,
                )

    print("Key space analysis")
    print("Plaintexts: 256")
    print("Keys: 256")
    print("Plaintext-ciphertext pairs: 65536")

    print("\nDistribution of matching keys:")

    for count, frequency in sorted(distribution.items()):
        print(
            f"Matching keys: {count:3d} | "
            f"Pairs: {frequency:6d} | "
            f"Percentage: {frequency / 65536:.2%}"
        )

    print("\nExample cases:")

    for count, example in sorted(examples.items()):
        plaintext, ciphertext, keys = example

        print(f"\nMatching keys: {count}")
        print(f"Plaintext:  0x{plaintext:02X}")
        print(f"Ciphertext: 0x{ciphertext:02X}")
        print(f"Keys: {[f'0x{k:02X}' for k in keys]}")


if __name__ == "__main__":
    analyze_key_space()
