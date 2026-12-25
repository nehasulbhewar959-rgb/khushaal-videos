"""load the ControlNet line-art network without the heavy rest of controlnet_aux"""
import sys, types, os, importlib.util
_d = importlib.util.find_spec('controlnet_aux').submodule_search_locations[0]
pkg = types.ModuleType('controlnet_aux'); pkg.__path__ = [_d]; sys.modules['controlnet_aux'] = pkg
spec = importlib.util.spec_from_file_location('controlnet_aux.util', os.path.join(_d, 'util.py'))
m = importlib.util.module_from_spec(spec); sys.modules['controlnet_aux.util'] = m; spec.loader.exec_module(m)
sys.path.insert(0, '/home/claude/work'); from lineart_mod import LineartDetector as Lineart
