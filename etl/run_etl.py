
import subprocess
import sys
import logging
from pathlib import Path
from datetime import datetime

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# ETL script location
PIPELINE_FILE = BASE_DIR / "etl" / "pipeline.py"

# Create logs folder
LOG_DIR = BASE_DIR / "etl" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Configure logging
LOG_FILE = LOG_DIR / "etl.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8"
)

def run_pipeline():

    print("Starting automated ETL pipeline...")

    logging.info("ETL execution started")

    try:
        result = subprocess.run(
            [sys.executable, str(PIPELINE_FILE)],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
            check=True
        )

        print(result.stdout)

        logging.info("Pipeline output:\n%s", result.stdout)
        logging.info("ETL completed successfully")

        if result.stderr:
            logging.warning("Pipeline warnings:\n%s", result.stderr)

        print("AUTOMATED ETL COMPLETED SUCCESSFULLY!")

    except subprocess.CalledProcessError as error:

        logging.error("ETL failed with exit code %s", error.returncode)
        logging.error("Error output: %s", error.stderr)

        print("ETL FAILED!")
        print(error.stderr)

        sys.exit(error.returncode)

    except Exception:
        logging.exception("Unexpected ETL execution error")
        print("Unexpected ETL error occurred.")
        sys.exit(1)


if __name__ == "__main__":
    run_pipeline()
