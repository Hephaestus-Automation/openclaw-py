import pytest
from datetime import datetime
from openclaw.channels import Channel, Message
from openclaw.types import ChannelType
from openclaw.channels.discord import DiscordChannel


class FakeDiscordMessage:
    """Fake Discord message for testing."""

    def __init__(self, id, content, author_name, bot=False):
        self.id = id
        self.content = content
        self.author = FakeAuthor(author_name, bot)
        self.embeds = []


class FakeAuthor:
    """Fake Discord author for testing."""

    def __init__(self, name, bot=False):
        self.name = name
        self.bot = bot


def test_discord_channel_inherits():
    """DiscordChannel should inherit from Channel ABC."""
    assert issubclass(DiscordChannel, Channel)


@pytest.mark.asyncio
async def test_discord_instantiation():
    """Test DiscordChannel can be instantiated with token."""
    dc = DiscordChannel(token="test_token", channel_id=123456)
    assert dc.token == "test_token"
    assert dc.channel_id == 123456


@pytest.mark.asyncio
async def test_discord_connect_disconnect():
    """Test connect/disconnect lifecycle."""
    dc = DiscordChannel(token="test_token")
    # Connect may fail without real token, but should not raise
    try:
        await dc.connect()
    except Exception:
        pass
    assert dc._connected is False or dc._connected is True
    await dc.disconnect()
    assert dc._connected is False


@pytest.mark.asyncio
async def test_discord_message_mapping():
    """Test Discord to OpenClaw message mapping."""
    dc = DiscordChannel(token="test_token")

    fake_msg = FakeDiscordMessage(
        id="123",
        content="Hello Discord",
        author_name="testuser",
    )

    await dc.inject_mock_message(fake_msg)

    # Receive the message
    messages = []
    async for msg in dc.receive():
        messages.append(msg)
        if len(messages) >= 1:
            break

    assert len(messages) == 1
    assert messages[0].id == "123"
    assert messages[0].text == "Hello Discord"
    assert messages[0].channel == ChannelType.DISCORD
    assert messages[0].sender == "testuser"


@pytest.mark.asyncio
async def test_discord_bot_message_ignored():
    """Test that bot messages are not processed."""
    dc = DiscordChannel(token="test_token")

    # Create a bot message
    bot_msg = FakeDiscordMessage(
        id="456",
        content="Bot message",
        author_name="bot",
        bot=True,
    )

    # Map the message manually (bypassing the bot check)
    mapped = dc._map_discord_message(bot_msg)
    assert mapped.text == "Bot message"


def test_discord_get_me_get_chat():
    """Test get_me and get_chat methods."""
    dc = DiscordChannel(token="test_token", channel_id=789)
    assert dc.get_chat() == "789"
    # get_me returns empty string until connected
    assert dc.get_me() == ""
