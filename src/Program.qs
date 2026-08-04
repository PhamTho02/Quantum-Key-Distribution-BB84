namespace BB84 {
    import Std.Random.*;

    /// Simulates the quantum channel of BB84 one qubit at a time.
    /// false selects the Pauli-Z basis and true selects the Pauli-X basis.
    operation RunBB84Exchange(
        totalQubits : Int,
        eveProbability : Double,
        noiseProbability : Double
    ) : (Bool[], Bool[], Bool[], Bool[]) {
        mutable aliceValues : Bool[] = [];
        mutable aliceBases : Bool[] = [];
        mutable bobBases : Bool[] = [];
        mutable bobResults : Bool[] = [];

        for _ in 1..totalQubits {
            use qubit = Qubit();

            let aliceValue = DrawRandomBool(0.5);
            let aliceBasis = DrawRandomBool(0.5);

            if aliceValue {
                X(qubit);
            }
            if aliceBasis {
                H(qubit);
            }

            set aliceValues += [aliceValue];
            set aliceBases += [aliceBasis];

            // Intercept-resend: measuring collapses the qubit into Eve's basis.
            if DrawRandomBool(eveProbability) {
                let eveBasis = DrawRandomBool(0.5);
                let _ = Measure(
                    [eveBasis ? PauliX | PauliZ],
                    [qubit]
                );
            }

            // A simple Pauli-X channel for demonstrating device/channel noise.
            if DrawRandomBool(noiseProbability) {
                X(qubit);
            }

            let bobBasis = DrawRandomBool(0.5);
            let bobResult = Measure(
                [bobBasis ? PauliX | PauliZ],
                [qubit]
            );

            set bobBases += [bobBasis];
            set bobResults += [bobResult == One];
            Reset(qubit);
        }

        return (aliceValues, aliceBases, bobBases, bobResults);
    }
}
