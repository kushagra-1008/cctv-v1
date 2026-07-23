from pathlib import Path
from datetime import datetime


class Logger:

    def __init__(self):

        Path("logs").mkdir(exist_ok=True)

        today = datetime.now().strftime("%Y-%m-%d")

        self.log_file = Path("logs") / f"{today}.log"

    def _write(self, level, message):

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        line = f"{now} | {level:<7} | {message}"

        print(line)

        with open(
            self.log_file,
            "a",
            encoding="utf-8"
        ) as f:

            f.write(line + "\n")

    def info(self, message):

        self._write("INFO", message)

    def alert(self, message):

        self._write("ALERT", message)

    def success(self, message):

        self._write("SUCCESS", message)

    def error(self, message):

        self._write("ERROR", message)


logger = Logger()