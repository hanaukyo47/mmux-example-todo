import unittest

from src.todo_core import Todo, add_todo, completed_count


class TodoCoreTests(unittest.TestCase):
    def test_add_todo_appends_open_item(self) -> None:
        items = add_todo([], "ship demo")

        self.assertEqual(items, [Todo("ship demo", done=False)])

    def test_completed_count_counts_done_items(self) -> None:
        items = [Todo("one", done=True), Todo("two", done=False), Todo("three", done=True)]

        self.assertEqual(completed_count(items), 2)


if __name__ == "__main__":
    unittest.main()

