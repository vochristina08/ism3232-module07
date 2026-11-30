import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import ClosetTools


class SilentModel:
    """A model that never has an answer."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot(
        "Closet Assistant", "Be friendly.", ClosetTools(db_file), model
    )


def ask_for_tool(name, arguments):
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_order", {"order_id": "C101"}),
            {"text": "Your order C101 is processing."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Has my order C101 shipped?")
    assert bot.history[1]["content"] == "Order C101 is processing."


def test_made_up_address_never_reaches_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_address_change",
                {"order_id": "C102", "new_address": "123 Main St"},
            ),
            {"text": "What is the new address?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please change the address on order C102")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_fallback_model_answers_without_ollama(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Where is order C100?")
    assert "shipped" in reply
