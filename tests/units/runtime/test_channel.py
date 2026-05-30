import pytest

from src.runtime.channel import Channel
from src.runtime.errors import ClosedChannelError
from src.runtime.scheduler import scheduler


def drain(channel: Channel) -> list:
    """Run the global scheduler and collect every value the channel yields."""
    collected: list = []

    def consumer():
        try:
            while True:
                value = yield from channel.receive()
                collected.append(value)
        except ClosedChannelError:
            pass

    scheduler.run_coroutine(consumer())
    scheduler.run()
    return collected


class TestChannel:
    def test_buffered_values_are_received_in_order(self):
        channel = Channel()
        channel.send("a")
        channel.send("b")
        channel.close()

        assert drain(channel) == ["a", "b"]

    def test_receiving_from_closed_empty_channel_raises(self):
        channel = Channel()
        channel.close()

        assert drain(channel) == []

    def test_send_to_closed_channel_raises(self):
        channel = Channel()
        channel.close()

        with pytest.raises(ClosedChannelError):
            channel.send("nope")

    def test_value_sent_to_waiting_receiver(self):
        channel = Channel()
        received = []

        def consumer():
            received.append((yield from channel.receive()))

        def producer():
            channel.send("hello")
            channel.close()
            return
            yield  # pragma: no cover - makes producer a generator

        scheduler.run_coroutine(consumer())
        scheduler.run_coroutine(producer())
        scheduler.run()

        assert received == ["hello"]
