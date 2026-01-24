from config import FAILED_LOG_FILE


class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    INFO = "\033[36m"
    SUCCESS = "\033[32m"
    WARNING = "\033[33m"
    ERROR = "\033[31m"
    MUTED = "\033[90m"


def log_info(message: str) -> None:
    print(f"\n{Colors.INFO}{message}{Colors.RESET}")


def log_success(message: str) -> None:
    print(f"{Colors.SUCCESS}{message}{Colors.RESET}")


def log_warning(message: str) -> None:
    print(f"{Colors.WARNING}{message}{Colors.RESET}")


def log_error(message: str) -> None:
    print(f"{Colors.ERROR}{message}{Colors.RESET}")


def log_muted(message: str) -> None:
    print(f"{Colors.MUTED}{message}{Colors.RESET}")


def log_failure_to_file(cif: str, reason: str) -> None:
    with FAILED_LOG_FILE.open("a", encoding="utf-8") as file:
        file.write(f"{cif} | {reason}\n")
