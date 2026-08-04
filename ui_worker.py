"""Isolated QDK worker for Streamlit, which reruns application code in threads."""

import argparse
import json
from dataclasses import asdict

from run import execute_scenario, probability


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--message", required=True)
    parser.add_argument("--eve", required=True, type=probability)
    parser.add_argument("--noise", required=True, type=probability)
    parser.add_argument("--threshold", required=True, type=probability)
    parser.add_argument("--key-length", required=True, type=int)
    args = parser.parse_args()

    result = execute_scenario(
        args.message,
        args.eve,
        args.noise,
        args.threshold,
        args.key_length,
    )
    # ASCII-safe JSON also works in Windows terminals that still use cp1252.
    print(json.dumps(asdict(result), ensure_ascii=True))


if __name__ == "__main__":
    main()
