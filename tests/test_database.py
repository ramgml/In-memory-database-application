from database import Database


def test_database_set():
    db = Database()
    key = "a"
    value = "value"
    db.set(key, value)

    assert "a" in db._data, f"{key} not found. Data: {db._data}"
    assert db._data[key] == value, "Value should be set"


def test_database_get():
    db = Database()
    key = "a"
    value = "value"
    db.set(key, value)

    current_value = db.get(key)

    assert current_value == value, "Value should be the same as set value"


def test_database_get_with_transaction():
    db = Database()
    key = "a"
    value = "value"
    db.set(key, value)
    db.begin()
    db.set(key, "new_value")

    current_value = db.get(key)

    assert (
        current_value == "new_value"
    ), "Value should be from the current transaction"


def test_database_get_non_existent():
    db = Database()
    key = "non_existent"

    current_value = db.get(key)

    assert current_value is None


def test_database_unset():
    db = Database()
    key = "a"
    value = "value"
    db.set(key, value)

    db.unset(key)

    assert key not in db._data, "Key should not be in data after unset"


def test_database_counts():
    db = Database()
    key1 = "a"
    key2 = "b"
    value = "value"

    db.set(key1, value)
    db.set(key2, value)

    count_value = db.counts(value)

    assert count_value == 2, "Count should be 2"


def test_database_counts_transaction():
    db = Database()
    key1 = "a"
    key2 = "b"
    value = "value"

    db.set(key1, value)
    db.begin()
    db.set(key2, value)

    count_value = db.counts(value)

    assert count_value == 2, "Counts should include values in a transaction"


def test_database_find():
    db = Database()
    key1 = "a"
    value1 = "value"
    key2 = "b"
    value2 = "value"

    db.set(key1, value1)
    db.set(key2, value2)

    found_keys = db.find(value1)

    assert found_keys == [
        key1,
        key2,
    ], "Found keys do not match."


def test_database_find_with_transaction():
    db = Database()
    key = "a"
    value = "value"
    db.begin()
    db.set(key, value)

    found_keys = db.find(value)

    assert found_keys == ['a'], "Keys should not be found in transaction"


def test_database_find_with_nested_transaction():
    db = Database()
    key1 = "a"
    key2 = "b"
    key3 = "c"
    value = "value"
    value2 = "value2"

    db.set(key1, value)
    db.begin()
    db.set(key2, value)
    db.begin()
    db.set(key3, value)
    db.begin()
    db.set(key2, value2)

    found_keys = db.find(value)

    assert found_keys == [key1, key3], "Keys should be found in nested transaction"


def test_database_begin_transaction():
    db = Database()
    db.begin()

    assert (
        db.current_transaction is not None
    ), "Current transaction should not be None after begin()"
    assert len(db.transactions) == 0, "Transactions stack should be empty after begin()"


def test_database_begin_nested_transaction():
    db = Database()
    db.begin()
    db.begin()

    assert (
        db.current_transaction is not None
    ), "Current transaction should not be None after nested begin()"
    assert (
        len(db.transactions) == 1
    ), "Transactions stack should have one transaction after nested begin()"


def test_database_rollback():
    db = Database()
    db.set("a", "value1")
    db.begin()
    db.set("a", "value2")
    db.rollback()

    assert db.get("a") == "value1", "Rollback did not restore the previous value"
    assert (
        db.current_transaction is None
    ), "Current transaction should be None after rollback"


def test_database_rollback_no_transaction():
    db = Database()
    db.set("a", "value1")
    db.rollback()

    assert (
        db.get("a") == "value1"
    ), "Rollback should not change the value if no transaction"
    assert db.current_transaction is None, "Current transaction should be None"


def test_database_unset_in_transaction():
    db = Database()
    db.set("a", "value1")
    db.begin()
    db.unset("a")
    db.rollback()

    assert (
        db.get("a") == "value1"
    ), "Rollback did not restore the value after unset in transaction"
    assert db.current_transaction is None, "Current transaction should be None"


def test_database_rollback_multi_operation_transaction():
    db = Database()
    db.set("a", "value1")
    db.begin()
    db.set("a", "value2")
    db.set("b", "value3")
    db.rollback()

    assert (
        db.get("a") == "value1"
    ), "Rollback did not restore the previous value after some operations"
    assert "b" not in db._data, "Rollback should not keep changes from the transaction"
    assert (
        db.current_transaction is None
    ), "Current transaction should be None after rollback"


def test_database_rollback_nested_transaction():
    db = Database()
    db.set("a", "value1")
    db.begin()
    db.set("a", "value2")
    parent_transaction = db.current_transaction
    db.begin()
    db.set("a", "value3")
    db.set("b", "value4")
    db.rollback()

    assert (
        db.get("a") == "value2"
    ), "Rollback did not restore the previous value in nested transaction"
    assert (
        "b" not in db._data
    ), "Rollback should not keep changes from the nested transaction"
    assert (
        db.current_transaction == parent_transaction
    ), "Parent transaction should be current after rollback in nested transaction"


def test_database_commit():
    db = Database()
    db.set("a", "value1")
    db.begin()
    db.set("a", "value2")
    db.commit()

    assert db.get("a") == "value2", "Value should be updated after commit"
    assert (
        db.current_transaction is None
    ), "Current transaction should be None after commit"
    assert len(db.transactions) == 0, "Transactions stack should be empty"


def test_database_commit_nested_transaction():
    db = Database()
    db.set("a", "value1")
    db.begin()
    db.set("a", "value2")
    db.begin()
    db.set("a", "value3")
    db.begin()
    parent_transaction = db.current_transaction
    db.set("a", "value4")
    db.begin()
    db.set("a", "value5")
    db.unset("a")
    db.set("b", "value6")
    db.commit()

    assert db.get("b") == "value6", "Last value should be committed"
    assert db.get("a") is None, "Last value should be committed"
    assert (
        db.current_transaction == parent_transaction
    ), "Parent transaction should be current after commit in nested transaction"
    assert len(db.transactions) == 2, "Expected 2 transactions in stack"
