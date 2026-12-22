import unittest
import weakref

from npyscreen import TreeData


class TreeDataRemoveChildTest(unittest.TestCase):
    def test_remove_child_preserves_sibling_with_same_content(self):
        parent = TreeData()
        parent.new_child(content="A")
        parent.new_child(content="B")
        target = parent.new_child(content="A")
        first, middle, last = parent.get_children_objects()

        parent.remove_child(target)

        remaining = parent.get_children_objects()
        self.assertEqual(len(remaining), 2)
        self.assertIs(remaining[0], first)
        self.assertIs(remaining[1], middle)
        self.assertIsNotNone(first.get_parent())
        self.assertIsNone(last.get_parent())

    def test_remove_child_ignores_node_from_another_parent(self):
        parent = TreeData()
        parent.new_child(content="A")
        original, = parent.get_children_objects()
        other_parent = TreeData()
        foreign = other_parent.new_child(content="A")

        parent.remove_child(foreign)

        remaining = parent.get_children_objects()
        self.assertEqual(len(remaining), 1)
        self.assertIs(remaining[0], original)
        self.assertEqual(foreign.get_parent(), other_parent)

    def test_remove_child_accepts_proxy_with_callback(self):
        parent = TreeData()
        parent.new_child(content="A")
        target, = parent.get_children_objects()
        proxy = weakref.proxy(target, lambda _: None)

        parent.remove_child(proxy)

        self.assertFalse(parent.has_children())
        self.assertIsNone(target.get_parent())

    def test_remove_child_accepts_direct_reference(self):
        parent = TreeData()
        parent.new_child(content="A")
        parent.new_child(content="B")
        first, second = parent.get_children_objects()

        parent.remove_child(first)

        remaining, = parent.get_children_objects()
        self.assertIs(remaining, second)
        self.assertIsNone(first.get_parent())
