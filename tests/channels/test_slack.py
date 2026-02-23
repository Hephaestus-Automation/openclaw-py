import pytest
from openclaw.channels import Channel, Message
from openclaw.types import ChannelType
from openclaw.channels.slack import SlackChannel


def test_slack_channel_inherits():
    """SlackChannel should inherit from Channel ABC."""
    assert issubclass(SlackChannel, Channel)


@pytest.mark.asyncio
async def test_slack_instantiation():
    """Test SlackChannel can be instantiated with token."""
    sc = SlackChannel(token="xoxb-test", app_token="xapp-test", channel_id="C123")
    assert sc.token == "xoxb-test"
    assert sc.app_token == "xapp-test"
    assert sc.channel_id == "C123"


@pytest.mark.asyncio
async def test_slack_connect_disconnect():
    """Test connect/disconnect lifecycle."""
    sc = SlackChannel(token="xoxb-test")
    # Connect may fail without real credentials, but should not raise unhandled
    try:
        await sc.connect()
    except Exception:
        pass
    await sc.disconnect()
    assert sc._connected is False


@pytest.mark.asyncio
async def test_slack_message_mapping():
    """Test Slack event to OpenClaw message mapping."""
    sc = SlackChannel(token="xoxb-test")

    fake_event = {
        "ts": "1234567890.123456",
        "text": "Hello Slack",
        "user": "U123456",
        "channel": "C123456",
    }

    await sc.inject_mock_event(fake_event)

    # Receive the message
    messages = []
    async for msg in sc.receive():
        messages.append(msg)
        if len(messages) >= 1:
            break

    assert len(messages) == 1
    assert messages[0].id == "1234567890.123456"
    assert messages[0].text == "Hello Slack"
    assert messages[0].channel == ChannelType.SLACK
    assert messages[0].sender == "U123456"
    assert messages[0].metadata["slack_channel"] == "C123456"


@pytest.mark.asyncio
async def test_slack_thread_message():
    """Test Slack thread message mapping."""
    sc = SlackChannel(token="xoxb-test")

    fake_event = {
        "ts": "1234567890.123456",
        "text": "Thread reply",
        "user": "U123",
        "channel": "C123",
        "thread_ts": "1234567890.000000",
    }

    msg = sc._map_slack_event(fake_event)
    assert msg.metadata["thread_ts"] == "1234567890.000000"


def test_slack_get_me_get_chat():
    """Test get_me and get_chat methods."""
    sc = SlackChannel(token="xoxb-test", channel_id="C123")
    assert sc.get_chat() == "C123"
    # get_me returns empty until connected
    assert sc.get_me() == ""
