import pytest
from openclaw.channels import Channel, Message
from openclaw.types import ChannelType
from openclaw.channels.whatsapp import WhatsAppChannel


def test_whatsapp_channel_inherits():
    """WhatsAppChannel should inherit from the Channel ABC."""
    assert issubclass(WhatsAppChannel, Channel)


@pytest.mark.asyncio
async def test_whatsapp_stub_methods_raise():
    """Stub methods should raise NotImplementedError, except getters."""
    wc = WhatsAppChannel()
    assert isinstance(wc, WhatsAppChannel)

    # connect/disconnect/send should raise NotImplementedError in stub
    with pytest.raises(NotImplementedError):
        await wc.connect()

    with pytest.raises(NotImplementedError):
        await wc.disconnect()

    # Prepare a sample message for send
    msg = Message(id="w1", text="hi", channel=ChannelType.WHATSAPP, sender="tester")
    with pytest.raises(NotImplementedError):
        await wc.send(msg)

    # receive should yield no messages
    messages = []

    async for m in wc.receive():
        messages.append(m)

    assert messages == []
    
    # getters return stub values
    assert wc.get_me() == "whatsapp-bot"
    assert wc.get_chat() == "whatsapp-chat"
