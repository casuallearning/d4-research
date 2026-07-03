"""Build specs: canonical real-gear state as editable JSON files.

Specs live in `kb/builds/specs/*.json`. Use `kb.builds.loader.load_spec(name)`
to get the build dict ready for `Build.from_dict` / `simulate_from_build`.

Edit specs directly with the Edit tool when canonical gear changes (Phil
swapped a real piece in-game). Theorycraft iterations stay in-memory via
`kb.builder.sections` helpers — never modify spec JSON for what-ifs.
"""

from .loader import list_specs, load_spec, save_spec, spec_path  # noqa: F401
