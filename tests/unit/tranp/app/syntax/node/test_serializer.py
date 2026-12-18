from typing import Any, TypedDict
from unittest import TestCase

from tests.test.fixture import Fixture
from tranp.app.syntax.node.serializer import serialize
from tranp.app.test.helper import data_provider

T_Sum = TypedDict('T_Sum', {'elements': list[str]})
T_FileInput = TypedDict('T_FileInput', {'statements': list[T_Sum]})


class TestSerializer(TestCase):
	fixture = Fixture.make(__file__)

	@data_provider(lambda: [
		(
			'1 + 2',
			'file_input',
			{'statements': [{'elements': ['1', '+', '2']}]},
		),
	])
	def test_serialize(self, source: str, full_path: str, expected: dict[str, Any]) -> None:
		node = self.fixture.custom_nodes_by(source, full_path)
		dump = serialize(node, T_FileInput)
		self.assertEqual(dump, expected)
