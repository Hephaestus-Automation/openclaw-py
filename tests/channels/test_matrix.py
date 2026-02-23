import pytest
from openclaw.channels import Channel, Message
from openclaw.types import ChannelType
from openclaw.channels.matrix import MatrixChannel


class FakeMatrixEvent:
    """Fake Matrix event for testing."""

    def __init__(self, event_id, content, sender):
        self.event_id = event_id
        self.content = content
        self.sender = sender
        self.type = "m.room.message"


def test_matrix_channel_inherits():
    """MatrixChannel should inherit from Channel ABC."""
    assert issubclass(MatrixChannel, Channel)


@pytest.mark.asyncio
async def test_matrix_instantiation():
    """Test MatrixChannel can be instantiated with credentials."""
    mc = MatrixChannel(
        homeserver="https://matrix.org",
        user_id="@test:matrix.org",
        access_token="test_token",
        room_id="!test:matrix.org",
    )
    assert mc.homeserver == "https://matrix.org"
    assert mc.user_id == "@test:matrix.org"
    assert mc.access_token == "test_token"
    assert mc.room_id == "!test:matrix.org"


@pytest.mark.asyncio
async def test_matrix_connect_disconnect():
    """Test connect/disconnect lifecycle."""
    mc = MatrixChannel(
        homeserver="https://matrix.org",
        user_id="@test:matrix.org",
    )
    # Connect may fail without real credentials
    try:
        await mc.connect()
    except Exception:
        pass
    await mc.disconnect()
    assert mc._connected is False


@pytest.mark.asyncio
async def test_matrix_message_mapping():
    """Test Matrix event to OpenClaw message mapping."""
    mc = MatrixChannel(
        homeserver="https://matrix.org",
        user_id="@test:matrix.org",
    )

    fake_event = FakeMatrixEvent(
        event_id="$1234567890",
        content={"body": "Hello Matrix", "msgtype": "m.text"},
        sender="@user:matrix.org",
    )

    await mc.inject_mock_event(fake_event, "!room:matrix.org")

    # Receive the message
    messages = []
    async for msg in mc.receive():
        messages.append(msg)
        if len(messages) >= 1:
            break

    assert len(messages) == 1
    assert messages[0].id == "$1234567890"
    assert messages[0].text == "Hello Matrix"
    assert messages[0].channel == ChannelType.MATRIX
    assert messages[0].sender == "@user:matrix.org"
    assert messages[0].metadata["room_id"] == "!room:matrix.org"


@pytest.mark.asyncio
async def test_matrix_media_message():
    """Test Matrix media message mapping."""
    mc = MatrixChannel(
        homeserver="https://matrix.org",
        user_id="@test:matrix.org",
    )

    fake_event = FakeMatrixEvent(
        event_id="$media123",
        content={
            "body": "image.png",
            "msgtype": "m.image",
            "url": "mxc://matrix.org/media123",
        },
        sender="@user:matrix.org",
    )

    msg = mc._map_matrix_event(fake_event, "!room:matrix.org")
    assert msg.metadata["msgtype"] == "m.image"
    assert msg.metadata["media_url"] == "mxc://matrix.org/media123"


def test_matrix_get_me_get_chat():
    """Test get_me and get_chat methods."""
    mc = MatrixChannel(
        homeserver="https://matrix.org",
        user_id="@test:matrix.org",
        room_id="!room:matrix.org",
    )
    assert mc.get_me() == "@test:matrix.org"
    assert mc.get_chat() == "!room:matrix.org"
