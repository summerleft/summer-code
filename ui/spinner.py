import sys
import threading
import time
from typing import Optional, Callable


class Spinner:
    """A spinner animation for showing work in progress."""

    # Spinner animation frames - classic bouncing ball style
    FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

    # Alternative styles (can be extended)
    STYLES = {
        "dots": ["⢿", "⣻", "⣽", "⣾", "⣷", "⣯", "⣟", "⡿"],
        "line": ["|", "/", "-", "\\"],
        "ball": ["◐", "◓", "◑", "◒"],
        "arrow": ["←", "↖", "↑", "↗", "→", "↘", "↓", "↙"],
        "bounce": [".", "o", "O", "°", "O", "o", "."],
    }

    def __init__(self, message: str = "Thinking...", style: str = "default", color: str = "\033[36m"):
        """
        Initialize the spinner.

        Args:
            message: The message to display alongside the spinner
            style: The spinner style to use ('default', 'dots', 'line', 'ball', etc.)
            color: ANSI color code for the spinner
        """
        self.message = message
        self.color = color
        self.reset = "\033[0m"

        if style == "default":
            self.frames = self.FRAMES
        else:
            self.frames = self.STYLES.get(style, self.FRAMES)

        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._frame_index = 0
        self._lock = threading.Lock()
        self._message_override: Optional[str] = None

    def start(self) -> None:
        """Start the spinner animation in a background thread."""
        with self._lock:
            if self._running:
                return
            self._running = True
            self._frame_index = 0

        self._thread = threading.Thread(target=self._animate, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the spinner animation and clear the line."""
        with self._lock:
            if not self._running:
                return
            self._running = False

        if self._thread:
            self._thread.join(timeout=1.0)

        # Clear the spinner line
        self._clear_line()

    def update_message(self, message: str) -> None:
        """Update the message displayed with the spinner."""
        with self._lock:
            self._message_override = message

    def _clear_line(self) -> None:
        """Clear the current line in the terminal."""
        sys.stdout.write("\r\033[K")
        sys.stdout.flush()

    def _animate(self) -> None:
        """The animation loop that runs in the background thread."""
        while True:
            with self._lock:
                if not self._running:
                    break

                frame = self.frames[self._frame_index]
                message = self._message_override or self.message
                self._frame_index = (self._frame_index + 1) % len(self.frames)

            # Write the spinner and message
            sys.stdout.write(f"\r{self.color}{frame}{self.reset} {message}")
            sys.stdout.flush()

            time.sleep(0.1)


# Global spinner instance
_spinner: Optional[Spinner] = None
_spinner_lock = threading.Lock()


def start_spinner(message: str = "Thinking...", style: str = "default") -> None:
    """
    Start the global spinner.

    Args:
        message: The message to display
        style: The spinner style
    """
    global _spinner
    with _spinner_lock:
        if _spinner is None:
            _spinner = Spinner(message, style=style)
        _spinner.start()


def update_spinner_message(message: str) -> None:
    """
    Update the message of the global spinner.

    Args:
        message: The new message to display
    """
    with _spinner_lock:
        if _spinner is not None:
            _spinner.update_message(message)


def stop_spinner() -> None:
    """Stop the global spinner."""
    with _spinner_lock:
        if _spinner is not None:
            _spinner.stop()


class SpinnerContext:
    """Context manager for spinner."""

    def __init__(self, message: str = "Thinking...", style: str = "default"):
        self.message = message
        self.style = style

    def __enter__(self) -> "SpinnerContext":
        start_spinner(self.message, self.style)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        stop_spinner()

    def update(self, message: str) -> None:
        """Update the spinner message."""
        update_spinner_message(message)
