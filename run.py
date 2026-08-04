"""End-to-end BB84 demonstration using the modern Microsoft QDK."""

import argparse
import hashlib
import secrets
from pathlib import Path

from qdk import qsharp


PROJECT_ROOT = Path(__file__).resolve().parent


def bits_to_bytes(bits):
    bit_string = "".join("1" if bit else "0" for bit in bits)
    padding = (-len(bit_string)) % 8
    bit_string += "0" * padding
    return bytes(
        int(bit_string[index:index + 8], 2)
        for index in range(0, len(bit_string), 8)
    )


def xor_bytes(left, right):
    if len(right) < len(left):
        raise ValueError("OTP key must be at least as long as the message")
    return bytes(value ^ right[index] for index, value in enumerate(left))


def derive_final_key(raw_key):
    """Compress reconciled QKD material to a 256-bit demo key."""
    return hashlib.sha256(bits_to_bytes(raw_key)).digest()


def simulate_quantum_channel(total_qubits, eve_probability, noise):
    expression = (
        "BB84.RunBB84Exchange("
        f"{total_qubits}, {eve_probability!r}, {noise!r})"
    )
    result = qsharp.eval(expression)
    return tuple(list(values) for values in result)


def sift_and_estimate(alice_values, alice_bases, bob_bases, bob_results):
    matching = [
        index
        for index, (alice_basis, bob_basis) in enumerate(zip(alice_bases, bob_bases))
        if alice_basis == bob_basis
    ]
    alice_sifted = [alice_values[index] for index in matching]
    bob_sifted = [bob_results[index] for index in matching]

    sample_size = len(alice_sifted) // 2
    sample_indices = set(secrets.SystemRandom().sample(range(len(alice_sifted)), sample_size))
    differences = sum(
        alice_sifted[index] != bob_sifted[index]
        for index in sample_indices
    )
    qber = differences / sample_size if sample_size else 1.0

    alice_key = [
        value for index, value in enumerate(alice_sifted)
        if index not in sample_indices
    ]
    bob_key = [
        value for index, value in enumerate(bob_sifted)
        if index not in sample_indices
    ]
    return alice_key, bob_key, qber, len(alice_sifted), sample_size


def run_scenario(name, message, eve_probability, noise, threshold, key_length):
    total_qubits = 4 * key_length + 64
    print("\n" + "=" * 64)
    print("SCENARIO:", name)
    print(
        "Eve={:.0%} | channel noise={:.1%} | QBER threshold={:.1%}".format(
            eve_probability, noise, threshold
        )
    )

    exchange = simulate_quantum_channel(total_qubits, eve_probability, noise)
    alice_key, bob_key, qber, sifted_length, sample_size = sift_and_estimate(*exchange)

    print("Transmitted qubits:", total_qubits)
    print("Sifted key length :", sifted_length, "bits")
    print("Verification sample:", sample_size, "bits")
    print("Measured QBER     : {:.2%}".format(qber))

    if qber > threshold:
        print("RESULT            : ABORTED - QBER exceeded the threshold")
        return False
    if alice_key != bob_key:
        print("RESULT            : ABORTED - keys differ; reconciliation is required")
        return False
    if len(alice_key) < key_length:
        print("RESULT            : ABORTED - accepted key is too short")
        return False

    alice_final = derive_final_key(alice_key[:key_length])
    bob_final = derive_final_key(bob_key[:key_length])
    plaintext = message.encode("utf-8")
    if len(plaintext) > len(alice_final):
        raise ValueError("Demo message must be at most 32 UTF-8 bytes")

    ciphertext = xor_bytes(plaintext, alice_final)
    recovered = xor_bytes(ciphertext, bob_final).decode("utf-8")

    print("Final key length  :", len(alice_final) * 8, "bits (SHA-256)")
    print("Ciphertext (hex)  :", ciphertext.hex())
    print("Decrypted message :", recovered)
    print("RESULT            : SUCCESS" if recovered == message else "RESULT: FAILED")
    return recovered == message


def probability(value):
    parsed = float(value)
    if not 0.0 <= parsed <= 1.0:
        raise argparse.ArgumentTypeError("must be between 0 and 1")
    return parsed


def main():
    parser = argparse.ArgumentParser(description="Modern QDK BB84 educational demo")
    parser.add_argument("--message", default="hello quantum world")
    parser.add_argument("--key-length", type=int, default=512)
    parser.add_argument("--threshold", type=probability, default=0.11)
    parser.add_argument("--noise", type=probability, default=0.0)
    parser.add_argument(
        "--eve", type=probability, default=None,
        help="run one scenario with Eve interception probability from 0 to 1",
    )
    args = parser.parse_args()

    if args.key_length < 256:
        parser.error("key-length must be at least 256 bits")
    if len(args.message.encode("utf-8")) > 32:
        parser.error("message must be at most 32 UTF-8 bytes")

    qsharp.init(project_root=str(PROJECT_ROOT))

    if args.eve is not None:
        run_scenario("custom", args.message, args.eve, args.noise, args.threshold, args.key_length)
    else:
        run_scenario("normal channel", args.message, 0.0, args.noise, args.threshold, args.key_length)
        run_scenario("intercept-resend attack", args.message, 1.0, args.noise, args.threshold, args.key_length)


if __name__ == "__main__":
    main()
