"""Validate addon/manifest.ini exactly as NVDA does (addonHandler.AddonManifest).

NVDA parses the manifest with ConfigObj against a configspec where every
field is a string. Unquoted commas make ConfigObj parse a value as a list,
which fails validation and makes NVDA reject the package as invalid
("missing file or invalid file format"). Values containing commas must be
triple-quoted. This script reproduces NVDA's validation so a broken
manifest can never be packaged again.
"""
import io
import pathlib
import sys

from configobj import ConfigObj
from configobj.validate import ValidateError, Validator

# Configspec copied from NVDA source: source/addonHandler/__init__.py
# (AddonManifest.configspec, nvaccess/nvda).
SPEC = """
name = string()
summary = string()
description = string(default=None)
author = string()
version = string()
changelog = string(default=None)
minimumNVDAVersion = apiVersion(default="0.0.0")
lastTestedNVDAVersion = apiVersion(default="0.0.0")
url = string(default=None)
docFileName = string(default=None)
[brailleTables]
\t[[__many__]]
\t\tdisplayName = string()
\t\tcontracted = boolean(default=false)
\t\tinput = boolean(default=true)
\t\toutput = boolean(default=true)
[symbolDictionaries]
\t[[__many__]]
\t\tdisplayName = string()
\t\tmandatory = boolean(default=false)
[speechDictionaries]
\t[[__many__]]
\t\tdisplayName = string()
\t\tmandatory = boolean(default=false)
"""


def validate_api_version(value):
	# Mirrors NVDA's validate_apiVersionString / getAPIVersionTupleFromString.
	if not value or value == "None":
		return (0, 0, 0)
	if not isinstance(value, str):
		raise ValidateError('Expected an apiVersion in the form of a string. EG "2019.1.0"')
	parts = value.split(".")
	if len(parts) not in (2, 3) or len(parts[0]) != 4:
		raise ValidateError(f'"{value}" is not a valid API Version string')
	tuple_ = tuple(int(p) for p in parts)
	return tuple_ + (0,) * (3 - len(tuple_))


def main():
	path = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "addon/manifest.ini")
	manifest = ConfigObj(
		io.BytesIO(path.read_bytes()),
		configspec=ConfigObj(io.StringIO(SPEC)),
		encoding="utf-8",
		default_encoding="utf-8",
	)
	result = manifest.validate(
		Validator({"apiVersion": validate_api_version}), copy=True, preserve_errors=True
	)
	if result is not True:
		print(f"Manifest invalid (NVDA would reject the package): {result}")
		return 1
	if manifest["minimumNVDAVersion"] > manifest["lastTestedNVDAVersion"]:
		print("Manifest invalid: minimumNVDAVersion > lastTestedNVDAVersion")
		return 1
	print(
		"Manifest OK:",
		manifest["name"],
		manifest["version"],
		manifest["minimumNVDAVersion"],
		manifest["lastTestedNVDAVersion"],
	)
	return 0


if __name__ == "__main__":
	sys.exit(main())
