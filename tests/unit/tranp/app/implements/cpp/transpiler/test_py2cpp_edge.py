import os
import sys
from typing import cast
from unittest import TestCase

import yaml

import tranp.app.syntax.node.definition as defs
from tests.test.fixture import Fixture
from tranp.app.app.dir import tranp_dir
from tranp.app.dsn.module import ModuleDSN
from tranp.app.file.loader import IDataLoader
from tranp.app.i18n.i18n import I18n, TranslationMapping
from tranp.app.implements.cpp.providers.view import renderer_helper_provider_cpp
from tranp.app.implements.cpp.transpiler.py2cpp import Py2Cpp
from tranp.app.lang.middleware import Middleware
from tranp.app.lang.module import to_fullyname
from tranp.app.lang.profile import profiler
from tranp.app.semantics.reflections import Reflections
from tranp.app.syntax.node.node import Node
from tranp.app.test.helper import data_provider
from tranp.app.transpiler.types import TranspilerOptions
from tranp.app.view.render import Renderer, RendererEmitter, RendererHelperProvider, RendererSetting

profiler_on = '--' in sys.argv


def make_translation_mapping(datums: IDataLoader) -> TranslationMapping:
	data = cast(dict[str, str], yaml.safe_load(datums.load(os.path.join(tranp_dir(), 'data', 'i18n.yml'))))
	return TranslationMapping(to=data)


def make_renderer_setting(i18n: I18n, emitter: RendererEmitter) -> RendererSetting:
	template_dirs = [os.path.join(tranp_dir(), 'data', 'cpp', 'template')]
	env = {'immutable_param_types': ['std::string', 'std::vector', 'std::map', 'std::function']}
	return RendererSetting(template_dirs, i18n.t, emitter, env)


class TestPy2CppEdge(TestCase):
	fixture_module_path = Fixture.fixture_module_path(__file__)
	fixture = Fixture.make(__file__, {
		to_fullyname(Py2Cpp): Py2Cpp,
		to_fullyname(Renderer): Renderer,
		to_fullyname(RendererEmitter): Middleware,
		to_fullyname(RendererHelperProvider): renderer_helper_provider_cpp,
		to_fullyname(RendererSetting): make_renderer_setting,
		to_fullyname(TranslationMapping): make_translation_mapping,
		to_fullyname(TranspilerOptions): lambda: TranspilerOptions(verbose=False, env={}),
	})

	@profiler(on=profiler_on)
	@data_provider(lambda: [
		('run', 'function_def_raw.block.assign[0]', defs.MoveAssign, 'A::B b{};'),
		('run', 'function_def_raw.block.assign[1]', defs.MoveAssign, 'int bv = b.v();'),
		('run', 'function_def_raw.block.assign[2]', defs.MoveAssign, 'int bv2 = A::B().v();'),
		('run', 'function_def_raw.block.assign[3]', defs.MoveAssign, 'A::C<std::string> c{};'),
		('run', 'function_def_raw.block.assign[4]', defs.MoveAssign, 'std::string cv = c.v();'),
		('run', 'function_def_raw.block.assign[5]', defs.MoveAssign, 'std::string cv2 = A::C<std::string>().v().split()[0];'),
		('A.B', '', defs.Class, '\n'.join([
			'public:',
			'/** B */',
			'class B : public G<int> {',
			'	using G::G;',
			'',
			'};',
		])),
		('A.C', '', defs.Class, '\n'.join([
			'public:',
			'/** C */',
			'template<typename T_Scalar>',
			'class C : public G<T_Scalar> {',
			'	using G::G;',
			'',
			'};',
		])),
	])
	def test_exec(self, local_path: str, offset_path: str, expected_type: type[Node], expected: str) -> None:
		# local_pathが空の場合はEntrypointを基点ノードとする
		via_node = self.fixture.shared_module.entrypoint
		if local_path:
			via_node = self.fixture.get(Reflections).from_fullyname(ModuleDSN.full_joined(self.fixture_module_path, local_path)).node

		full_path = ModuleDSN.local_joined(via_node.full_path, offset_path)
		node = self.fixture.shared_module.entrypoint.whole_by(full_path).as_a(expected_type)
		actual = self.fixture.get(Py2Cpp).transpile(node)
		self.assertEqual(expected, actual)
