"""Stub tests for SignalChannel"""

import pytest

from openclaw.channels import Message
from openclaw.types import ChannelType
from openclaw.channels.signal import SignalChannel


class TestSignalChannelStub:
    def test_inherits_channel(self):
        from openclaw.channels import Channel
        assert issubclass(SignalChannel, Channel)

    @pytest.mark.asyncio
    async def test_connections_not_implemented(self):
        sc = SignalChannel()
        with pytest.raises(NotImplementedError):
            await sc.connect()
        with pytest.raises(NotImplementedError):
            await sc.disconnect()

    @pytest.mark.asyncio
    async def test_send_not_implemented(self):
        sc = SignalChannel()
        msg = Message(id="s1", text="hi", channel=ChannelType.TELEGRAM, sender="user")
        with pytest.raises(NotImplementedError):
            await sc.send(msg)

    @pytest.mark.asyncio
    async def test_receive_empty(self):
        sc = SignalChannel()
        messages = []
        async for m in sc.receive():
            messages.append(m)
        assert messages == []

    def test_getters_not_implemented(self):
        sc = SignalChannel()
        with pytest.raises(NotImplementedError):
            sc.get_me()
        with pytest.raises(NotImplementedError):
            sc.get_chat()
