from importlib.metadata.diagnose import inspect
from pathlib import Path
from qrisp import QuantumFloat, circuit
from src.quantum_cipher import quantum_encrypt_with_key


def logical_depth(circuit):
    """Calculate circuit depth without gate decomposition."""

    qubit_depths = {qubit: 0 for qubit in circuit.qubits}

    for instruction in circuit.data:
        if instruction.op.name in (
            "qb_alloc",
            "qb_dealloc",
            "barrier",
        ):
            continue

        qubits = instruction.qubits

        if not qubits:
            continue

        layer = max(qubit_depths[q] for q in qubits) + 1

        for qubit in qubits:
            qubit_depths[qubit] = layer

    return max(qubit_depths.values(), default=0)

def analyze_circuit():
    plaintext = 0b10110010

    # Create an 8-qubit key register
    key_register = QuantumFloat(8)

    # Construct the encryption circuit
    left, right = quantum_encrypt_with_key(
        plaintext,
        key_register,
    )

    # Retrieve the quantum circuit
    circuit = key_register.qs()


    # Count quantum gates
    gate_counts = circuit.count_ops()

    print("=== MiniFeistel-8 Quantum Circuit Analysis ===")
    print(f"Plaintext: {plaintext:08b}")
    print(f"Number of qubits: {len(circuit.qubits)}")
    print(f"Logical circuit depth: {circuit.depth(transpile=False)}")
    print(f"Transpiled circuit depth: {circuit.depth(transpile=True)}")

    print("\nGate counts:")

    for gate, count in sorted(gate_counts.items()):
        print(f"  {gate}: {count}")

    print(f"\nTotal operations: {sum(gate_counts.values())}")

    print("\nQuantum circuit:")
    print(circuit)
    
    # Export quantum circuit visualization
    output_dir = Path("results/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    qiskit_circuit = circuit.to_qiskit()

    figure = qiskit_circuit.draw(
        output="mpl",
        fold=-1,
        scale=1.0,
    )

    figure.savefig(
        output_dir / "quantum_cipher_circuit.png",
        dpi=300,
        bbox_inches="tight",
    )

    figure.savefig(
        output_dir / "quantum_cipher_circuit.svg",
        bbox_inches="tight",
    )

    print("\nCircuit visualization saved to results/figures/")


if __name__ == "__main__":
    analyze_circuit()