import pytest
from datetime import datetime

from openclaw.channels.telegram import TelegramChannel
from openclaw.channels import Message
from openclaw.types import ChannelType


def test_telegram_channel_instantiate():
    ch = TelegramChannel(token="123:abc")
    assert ch.token == "123:abc"


@pytest.mark.asyncio
async def test_connect_disconnect():
    ch = TelegramChannel(token="t")
    await ch.connect()
    assert ch._connected is True
    await ch.disconnect()
    assert ch._connected is False


@pytest.mark.asyncio
async def test_send_maps_message():
    ch = TelegramChannel(token="t")
    await ch.connect()
    m = Message(id="m1", text="hello", channel=ChannelType.TELEGRAM, sender="alice")
    await ch.send(m)
    assert ch._last_sent == m
    await ch.disconnect()


def _make_tele_msg(with_text=True):
    from types import SimpleNamespace
    return SimpleNamespace(
        message_id=42,
        date=datetime(2020, 1, 1, 12, 0, 0),
        chat=SimpleNamespace(id=12345),
        from_user=SimpleNamespace(username="alice"),
        text="hi" if with_text else None,
        caption=None,
        photo=None, video=None, document=None, reply_markup=None,
    )


@pytest.mark.asyncio
async def test_receive_mapping():
    ch = TelegramChannel(token="t")
    await ch.connect()
    tele = _make_tele_msg(True)
    await ch.inject_telegram_message(tele)
    # consume one message from receive()
    async for msg in ch.receive():
        assert isinstance(msg, Message)
        assert msg.sender == "alice"
        assert msg.channel == ChannelType.TELEGRAM
        await ch.disconnect()
        break


def test_get_me_and_chat_defaults():
    ch = TelegramChannel(token="t")
    assert ch.get_me() == ""
    assert ch.get_chat() == ""
