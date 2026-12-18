from typing import Any
from unittest import TestCase

from tranp.app.implements.cpp.view.cpp_view_helper import CppViewHelper
from tranp.app.test.helper import data_provider


class TestCppViewHelper(TestCase):
	@data_provider(lambda: [
		('int n', {'var_type': 'int', 'symbol': 'n', 'default_value': '', 'var_type_origin': 'int'}),
		('int n = 0', {'var_type': 'int', 'symbol': 'n', 'default_value': '0', 'var_type_origin': 'int'}),
		('std::string s = ""', {'var_type': 'std::string', 'symbol': 's', 'default_value': '""', 'var_type_origin': 'std::string'}),
		('std::vector<int> ns = {1}', {'var_type': 'std::vector<int>', 'symbol': 'ns', 'default_value': '{1}', 'var_type_origin': 'std::vector'}),
		('std::map<std::string, int> dns = {{"a", 1}}', {'var_type': 'std::map<std::string, int>', 'symbol': 'dns', 'default_value': '{{"a", 1}}', 'var_type_origin': 'std::map'}),
		('const std::map<std::string, int>& dns', {'var_type': 'const std::map<std::string, int>&', 'symbol': 'dns', 'default_value': '', 'var_type_origin': 'std::map'}),
		('const int n', {'var_type': 'const int', 'symbol': 'n', 'default_value': '', 'var_type_origin': 'int'}),
		('int& n', {'var_type': 'int&', 'symbol': 'n', 'default_value': '', 'var_type_origin': 'int'}),
	])
	def test_param_parse(self, parameter: str, expected: dict[str, Any]) -> None:
		instance = CppViewHelper.Param.parse(parameter)
		self.assertEqual(expected['var_type'], instance.var_type)
		self.assertEqual(expected['symbol'], instance.symbol)
		self.assertEqual(expected['default_value'], instance.default_value)
		self.assertEqual(expected['var_type_origin'], instance.var_type_origin)

	@data_provider(lambda: [
		('', [], ''),  # self/clsの検証
		('int', [], 'int'),
		('int*', [], 'int*'),
		('int&', [], 'int&'),
		('std::string', [], 'const std::string&'),
		('std::string*', [], 'const std::string*'),
		('std::string', [CppViewHelper.ParamType.AnnoMutable], 'std::string'),
		('std::string*', [CppViewHelper.ParamType.AnnoMutable], 'std::string*'),
		('std::string&', [CppViewHelper.ParamType.AnnoMutable], 'std::string&'),
	])
	def test_param_type_annotated(self, var_type: str, annotations: list[str], expected: str) -> None:
		actual = CppViewHelper.ParamType.annotated(var_type, annotations, ['std::string'])
		self.assertEqual(expected, actual)

	@data_provider(lambda: [
		('', [], ''),  # self/clsの検証
		('int', [], 'int'),
		('int*', [], 'int*'),
		('int&', [], 'int&'),
		('std::string', [], 'std::string'),
		('std::vector<int>', [], 'std::vector<int>'),
		('const int', [], 'const int'),
		('const int*', [], 'const int*'),
		('const int&', [], 'const int&'),
		('const std::string', [], 'const std::string'),
		('const std::vector<int>', [], 'const std::vector<int>'),
		('int', [CppViewHelper.VarType.AnnoImmutable], 'const int&'),
		('int*', [CppViewHelper.VarType.AnnoImmutable], 'const int*'),
		('int&', [CppViewHelper.VarType.AnnoImmutable], 'const int&'),
		('std::string', [CppViewHelper.VarType.AnnoImmutable], 'const std::string&'),
		('std::vector<int>', [CppViewHelper.VarType.AnnoImmutable], 'const std::vector<int>&'),
		('const int', [CppViewHelper.VarType.AnnoImmutable], 'const int'),
		('const int*', [CppViewHelper.VarType.AnnoImmutable], 'const int*'),
		('const int&', [CppViewHelper.VarType.AnnoImmutable], 'const int&'),
		('const std::string', [CppViewHelper.VarType.AnnoImmutable], 'const std::string'),
		('const std::vector<int>', [CppViewHelper.VarType.AnnoImmutable], 'const std::vector<int>'),
		('int', [CppViewHelper.VarType.AnnoReference], 'int&'),
		('int*', [CppViewHelper.VarType.AnnoReference], 'int*'),
		('int&', [CppViewHelper.VarType.AnnoReference], 'int&'),
		('std::string', [CppViewHelper.VarType.AnnoReference], 'std::string&'),
		('std::vector<int>', [CppViewHelper.VarType.AnnoReference], 'std::vector<int>&'),
		('const int', [CppViewHelper.VarType.AnnoReference], 'const int&'),
		('const int*', [CppViewHelper.VarType.AnnoReference], 'const int*'),
		('const int&', [CppViewHelper.VarType.AnnoReference], 'const int&'),
		('const std::string', [CppViewHelper.VarType.AnnoReference], 'const std::string&'),
		('const std::vector<int>', [CppViewHelper.VarType.AnnoReference], 'const std::vector<int>&'),
	])
	def test_var_type_annotated(self, var_type: str, annotations: list[str], expected: str) -> None:
		actual = CppViewHelper.VarType.annotated(var_type, annotations)
		self.assertEqual(expected, actual)
