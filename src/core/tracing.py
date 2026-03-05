from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider


def configure_tracing() -> None:
    provider = TracerProvider()
    trace.set_tracer_provider(provider)


@contextmanager
def traced_span(name: str) -> Iterator[None]:
    tracer = trace.get_tracer(__name__)
    with tracer.start_as_current_span(name):
        yield
