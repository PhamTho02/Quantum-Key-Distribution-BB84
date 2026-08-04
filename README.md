# BB84 Quantum Key Distribution demo

This project is an educational, end-to-end simulation of BB84. Q# simulates the
quantum exchange; Python runs the scenarios, performs SHA-256 privacy
amplification, and uses the accepted key as a one-time pad.

It demonstrates:

1. Alice preparing random bits in the Pauli-Z or Pauli-X basis.
2. An optional intercept-resend attack by Eve.
3. Optional bit-flip channel noise.
4. Bob measuring in a randomly selected basis.
5. Basis sifting and QBER estimation from a disclosed sample.
6. Aborting when QBER exceeds the configured threshold.
7. Privacy amplification and encryption only after key acceptance.

BB84 does not require entanglement. This project simulates qubits and ideal
measurements; it does not control physical photon sources or detectors.

## Expected result

Running without options executes two scenarios:

- **Normal channel:** QBER should be close to 0%, a key is accepted, and the
  message is encrypted and decrypted.
- **Intercept-resend attack:** with Eve intercepting 100% of qubits, QBER should
  approach 25%, exceed the default 11% threshold, and encryption is aborted.

For Eve interception probability `p`, the ideal expected QBER is approximately:

```text
QBER = p x 1/2 x 1/2 = p/4
```

## Run

Requirements:

- Python 3.10 or newer.
- Microsoft QDK 1.30 or newer, installed from `requirements.txt`.

No .NET SDK is required. Install the Python dependency once:

```bash
python -m pip install --upgrade -r requirements.txt
```

The modern Q# project is defined by `qsharp.json`; its source is in
`src/Program.qs`. Start the complete two-scenario demo with:

```bash
python run.py
```

Start the interactive presentation UI with:

```bash
python -m streamlit run app.py
```

The UI includes normal-channel, partial/full Eve attack, noisy-channel, and
custom scenarios. It visualizes Alice-Eve-Bob, measured versus expected QBER,
key acceptance, ciphertext, and the recovered message.

Run one custom scenario:

```bash
python run.py --eve 0.5 --noise 0.0 --threshold 0.11
```

Use a custom message (maximum 32 UTF-8 bytes because the final SHA-256 key is
256 bits):

```bash
python run.py --message "QKD demo"
```

Useful options:

```text
--eve         Eve interception probability, from 0 to 1
--noise       simulated bit-flip probability, from 0 to 1
--threshold   accepted QBER threshold, from 0 to 1
--key-length  QKD bits supplied to SHA-256 (default 512)
```

## Scope and limitations

This is a simulator demo, not a production QKD implementation. A real system
also requires authenticated classical communication, physical-device security,
loss handling, parameter estimation with finite-key bounds, and a proven
information-reconciliation protocol. The simulator aborts if the remaining
Alice and Bob keys differ instead of implementing reconciliation.

The `bin/` and `obj/` folders, if present after opening an older checkout, are
stale output from the retired .NET/QDK project and are not used by this version.
