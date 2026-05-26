import re
from pathlib import Path

# Allowed log directory
LOG_DIR = Path("sample_logs").resolve()

# Regex patterns
IP_PATTERN = re.compile(r"\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b")
STATUS_PATTERN = re.compile(r"\b(200|301|400|401|403|404|500|502|503)\b")
ERROR_PATTERN = re.compile(
    r"(failed|error|denied|unauthorized|invalid)",
    re.IGNORECASE
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def validate_file(file_path: Path) -> bool:
    """
    Validate file before processing.
    """

    try:
        resolved_path = file_path.resolve()

        # Prevent path traversal
        if LOG_DIR not in resolved_path.parents:
            print("[!] Invalid file location")
            return False

        # Check file existence
        if not resolved_path.exists():
            print("[!] File does not exist")
            return False

        # Check extension
        if resolved_path.suffix not in [".log", ".txt"]:
            print("[!] Unsupported file type")
            return False

        # File size limit
        if resolved_path.stat().st_size > MAX_FILE_SIZE:
            print("[!] File too large")
            return False

        return True

    except Exception as e:
        print(f"[!] Validation Error: {e}")
        return False


def parse_log(file_path: str):
    """
    Parse logs securely and extract useful indicators.
    """

    path = Path(file_path)

    if not validate_file(path):
        return

    try:
        with open(path, "r", encoding="utf-8") as log_file:
            for line_number, line in enumerate(log_file, start=1):

                ip_match = IP_PATTERN.search(line)
                status_match = STATUS_PATTERN.search(line)
                error_match = ERROR_PATTERN.search(line)

                ip = ip_match.group() if ip_match else "N/A"
                status = status_match.group() if status_match else "N/A"
                error = error_match.group() if error_match else "N/A"

                print(f"\n[Line {line_number}]")
                print(f"IP Address : {ip}")
                print(f"Status Code: {status}")
                print(f"Error Type : {error}")

    except PermissionError:
        print("[!] Permission denied while reading file")

    except UnicodeDecodeError:
        print("[!] Unsupported file encoding")

    except Exception as e:
        print(f"[!] Unexpected Error: {e}")


if __name__ == "__main__":
    log_file = input("Enter log file name: ").strip()

    safe_path = LOG_DIR / log_file

    parse_log(str(safe_path))
