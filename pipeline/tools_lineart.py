import sys, types, importlib.util
pkg = types.ModuleType('controlnet_aux'); pkg.__path__ = ['/usr/local/lib/python3.13/site-packages/controlnet_aux']; sys.modules['controlnet_aux'] = pkg
spec = importlib.util.spec_from_file_location('controlnet_aux.util', '/usr/local/lib/python3.13/site-packages/controlnet_aux/util.py')
m = importlib.util.module_from_spec(spec); sys.modules['controlnet_aux.util'] = m; spec.loader.exec_module(m)
sys.path.insert(0, '/home/claude/work'); from lineart_mod import LineartDetector as Lineart
