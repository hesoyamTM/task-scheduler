class ClosedChannelError(Exception):
    """Raised when sending to, or receiving from, a closed :class:`~src.runtime.channel.Channel`."""
