import argparse
import json
import logging
import sys
from dataclasses import asdict
from datetime import datetime

from config_utils.parser import ConfigurationError, parse_model_config


class JSONFormatter(logging.Formatter):
    """Convert logging records into JSON strings."""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        return json.dumps(log_data)


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())

logger.addHandler(handler)


def main() -> int:
    parser = argparse.ArgumentParser(description="Process a configuration file.")

    parser.add_argument("--input", required=True, help="Path to the input text file.")

    args = parser.parse_args()

    try:
        with open(args.input, encoding="utf-8") as file:
            content = file.read()

        if not content.strip():
            raise ValueError("Input file is empty")

    except FileNotFoundError:
        logger.error(f"Input file {args.input} does not exist.")
        return 1

    except ValueError as e:
        logger.error(f"Input file error: {e}")
        return 1

    try:
        config_data = {}

        for line_number, line in enumerate(content.splitlines(), start=1):
            if not line.strip():
                continue

            if "=" not in line:
                raise ValueError(
                    f"Invalid format at line {line_number}: '{line}'. "
                    "Expected key=value."
                )

            key, value = line.split("=", 1)

            key = key.strip()
            value = value.strip()

            if not key:
                raise ValueError(f"Missing key at line {line_number}.")

            if not value:
                raise ValueError(f"Missing value at line {line_number}.")

            config_data[key] = value

        config = parse_model_config(
            provider=config_data.get("provider", ""),
            model_name=config_data.get("model_name", ""),
            temperature=float(config_data.get("temperature", 0.0)),
        )

        # Convert the validated dataclass object back into a dictionary.
        # Reason 1: The standard JSON encoder cannot directly serialize
        # ordinary dataclass instances.
        # Reason 2: Validation has already happened in parse_model_config().
        # We don't need to repeat those validations here.
        config_data = asdict(config)

        output_path = "output.json"

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(config_data, file, indent=4)

        logger.info("JSON output saved to %s", output_path)

        return 0

    except (ConfigurationError, ValueError) as error:
        logger.error("Configuration error: %s", error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
