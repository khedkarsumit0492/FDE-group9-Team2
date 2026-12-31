import logging

from sdc.guardrails.redaction import redact_text


class RedactingFilter(logging.Filter):
    """Masks account numbers in every log record before it is emitted."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact_text(record.getMessage())
        record.args = None
        return True


def configure_logging(debug: bool = False) -> None:
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger("sdc")
    root.handlers = [handler]
    root.setLevel(logging.DEBUG if debug else logging.INFO)
