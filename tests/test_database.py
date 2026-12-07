import database


def make_db(tmp_path):
    """Create a fresh database with sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    database.create_tables(db_file)
    assert len(database.all_orders(db_file)) == 6
    assert len(database.product_names(db_file)) == 6


def test_find_order_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_order(db_file, "C100")["status"] == "shipped"
    assert database.find_order(db_file, "C10") is None
    assert database.find_order(db_file, "C999") is None


def test_sql_in_an_order_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_order(db_file, "C100' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    first = database.add_change_request(db_file, "C100", "9 Pine Street")
    second = database.add_change_request(db_file, "C101", "10 Oak Street")
    assert first == 1
    assert second == 2
    assert database.find_request(db_file, first)["status"] == "waiting"
    assert len(database.waiting_requests(db_file)) == 2
    assert database.find_order(db_file, "C100")["address"] == "15 Oak Street"


def test_approve_changes_the_address_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "C100", "9 Pine Street")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_order(db_file, "C100")["address"] == "9 Pine Street"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "C100", "9 Pine Street")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_order(db_file, "C100")["address"] == "15 Oak Street"
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_orders(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "delivered", "orders": 2},
        {"status": "processing", "orders": 2},
        {"status": "shipped", "orders": 2},
    ]


def test_restock(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "vintage denim jacket", 15)
    assert database.find_product(db_file, "vintage denim jacket")["stock"] == 15


def test_restock_leaves_other_products_unchanged(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "vintage denim jacket", 15)
    assert database.find_product(db_file, "floral sundress")["stock"] == 3
