import json
import sys
from jsonschema import Draft7Validator

SCHEMA_PATH = "schema/osf-signal-schema.json"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_signal(signal, validator):
    errors = sorted(validator.iter_errors(signal), key=lambda e: e.path)
    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python validate_schema.py <signal_file.json>")
        sys.exit(1)

    schema = load_json(SCHEMA_PATH)
    validator = Draft7Validator(schema)

    signal_file = sys.argv[1]
    signals = load_json(signal_file)

    if not isinstance(signals, list):
        print("ERROR: Signal file must contain a list of OSF signals.")
        sys.exit(2)

    has_errors = False

    for idx, signal in enumerate(signals):
        errors = validate_signal(signal, validator)
        if errors:
            has_errors = True
            print(f"\n❌ Signal #{idx + 1} failed validation:")
            for error in errors:
                path = ".".join([str(p) for p in error.path])
                print(f"  - {path}: {error.message}")

    if has_errors:
        print("\nSchema validation FAILED.")
        sys.exit(3)

    print("✅ Schema validation PASSED. All signals are OSF-compliant.")


if __name__ == "__main__":
    main()
