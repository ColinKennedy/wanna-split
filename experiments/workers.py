"""Call a function on many items in processes that can be stopped.

``concurrent.futures`` cannot end a call that hangs. Here each process belongs to
one thread, which waits for the answer and ends the process if it takes too long.
"""

import collections.abc
import contextlib
import multiprocessing
import multiprocessing.process
import os
import queue
import threading
import traceback
import typing

_MOST_PROCESSES = 24
_SECONDS = 60.0
_HASH_SEED = "PYTHONHASHSEED"

_Item = typing.TypeVar("_Item")
_Value = typing.TypeVar("_Value")
_Sent_contra = typing.TypeVar("_Sent_contra", contravariant=True)
_Received_co = typing.TypeVar("_Received_co", covariant=True)
# Linux would copy this process, but that is not safe next to threads.
_SPAWN = multiprocessing.get_context("spawn")


class Answer(typing.NamedTuple, typing.Generic[_Value]):
    """Either a value, or ``None`` and the reason why there is none."""

    value: _Value | None
    error: str = ""


class _Connection(typing.Protocol[_Sent_contra, _Received_co]):
    """One end of a pipe. Windows and Linux have a class of their own for it."""

    def send(self, obj: _Sent_contra, /) -> None: ...

    def recv(self) -> _Received_co: ...

    def poll(self, timeout: float, /) -> bool: ...

    def close(self) -> None: ...


class _Child(typing.NamedTuple, typing.Generic[_Item, _Value]):
    """A process and our end of the connection to it."""

    process: multiprocessing.process.BaseProcess
    connection: _Connection[_Item, Answer[_Value]]


def _serve(
    connection: _Connection[Answer[_Value], _Item],
    function: collections.abc.Callable[[_Item], _Value],
) -> None:
    """Answer one item after another until the other side hangs up."""
    while True:
        try:
            item = connection.recv()
        except EOFError:
            return

        try:
            answer = Answer(function(item))
        except Exception:  # noqa: BLE001 - one bad item must not hide the others
            answer = Answer(None, traceback.format_exc())

        connection.send(answer)


def _start(
    function: collections.abc.Callable[[_Item], _Value],
) -> _Child[_Item, _Value]:
    ours, theirs = _SPAWN.Pipe()
    process = _SPAWN.Process(target=_serve, args=(theirs, function), daemon=True)
    process.start()
    theirs.close()

    return _Child(process, ours)


def _stop(child: _Child[_Item, _Value]) -> None:
    child.process.kill()
    child.process.join()
    child.connection.close()


def _ask(
    child: _Child[_Item, _Value], item: _Item, seconds: float
) -> Answer[_Value] | None:
    """Wait for an answer. ``None`` means that the process is of no more use."""
    try:
        child.connection.send(item)

        if not child.connection.poll(seconds):
            return None

        return child.connection.recv()
    except (EOFError, OSError):
        return None


def _work(
    function: collections.abc.Callable[[_Item], _Value],
    waiting: "queue.SimpleQueue[tuple[int, _Item]]",
    answers: dict[int, Answer[_Value]],
    seconds: float,
) -> None:
    """Take items until none is left, with a new process after each failure."""
    child = _start(function)

    while True:
        try:
            index, item = waiting.get_nowait()
        except queue.Empty:
            break

        answer = _ask(child, item, seconds)

        if not answer:
            _stop(child)
            child = _start(function)
            answer = Answer(None, f"no answer within {seconds:.0f} seconds")

        answers[index] = answer

    _stop(child)


@contextlib.contextmanager
def _fix_hashes() -> collections.abc.Iterator[None]:
    """Let new processes order every set alike, so that two runs agree."""
    before = os.environ.get(_HASH_SEED)
    os.environ[_HASH_SEED] = "0"

    try:
        yield
    finally:
        if before is None:
            del os.environ[_HASH_SEED]
        else:
            os.environ[_HASH_SEED] = before


def run(
    function: collections.abc.Callable[[_Item], _Value],
    items: collections.abc.Sequence[_Item],
    seconds: float = _SECONDS,
) -> tuple[Answer[_Value], ...]:
    """Call ``function`` on each item and keep the order of the items.

    It has to be at the top of a module, so that a new process can find it. This
    leaves half of the processors to others.
    """
    waiting: queue.SimpleQueue[tuple[int, _Item]] = queue.SimpleQueue()

    for pair in enumerate(items):
        waiting.put(pair)

    answers: dict[int, Answer[_Value]] = {}
    count = min(len(items), _MOST_PROCESSES, max(1, (os.cpu_count() or 2) // 2))
    threads = tuple(
        threading.Thread(target=_work, args=(function, waiting, answers, seconds))
        for _ in range(count)
    )

    with _fix_hashes():
        for thread in threads:
            thread.start()

        for thread in threads:
            thread.join()

    return tuple(answers[index] for index in range(len(items)))
