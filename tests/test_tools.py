import database
from tools import ClosetTools


def make_tools(tmp_path):
    """Build tools over a fresh database."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return ClosetTools(db_file)


def customer(text):
    return [{"role": "user", "content": text}]


def test_lookup_finds_order_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_order",
        {"order_id": "Where is order C100?"},
        customer("Where is order C100?"),
    )
    assert reply == "Order C100 is shipped."


def test_address_change_waits(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_address_change",
        {"order_id": "C100", "new_address": "9 Pine Street"},
        customer("Change order C100 to 9 Pine Street"),
    )
    assert "has not changed yet" in reply
    assert len(database.waiting_requests(tools.db_file)) == 1
    assert database.find_order(tools.db_file, "C100")["address"] == "15 Oak Street"


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("unknown_tool", {}, customer("Hello"))
    assert "There is no tool named" in reply


def test_missing_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_order", {}, customer("Where is my order?"))
    assert "missing" in reply


def test_made_up_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "look_up_order",
        {"order_id": "C101"},
        customer("Where is C100?"),
    )
    assert "has not given that order ID" in reply


def test_check_stock(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "check_stock",
        {"item": "vintage denim jacket"},
        customer("Is the vintage denim jacket in stock?"),
    )
    assert "$35.00" in reply
    assert "1" in reply


def test_made_up_address_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run(
        "request_address_change",
        {"order_id": "C100", "new_address": "9 Pine Street"},
        customer("Change the address for C100"),
    )
    assert "has not given that address" in reply
    assert database.waiting_requests(tools.db_file) == []
