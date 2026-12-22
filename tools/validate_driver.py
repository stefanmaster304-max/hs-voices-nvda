#!/usr/bin/env python3
"""Reproduce NVDA's synth discovery import for the HS Voices driver.

NVDA's getSynthList() imports synthDrivers.<name> and silently excludes
the driver from the synthesizer list if the import raises. That is how
0.1.0-0.1.2 installed fine but never appeared: the pause setting used
SynthDriver.NumericDriverSetting, which does not exist on the base
class (NumericDriverSetting lives in autoSettingsUtils.driverSetting).

This validator stubs the NVDA modules the driver imports at module
level -- with a base SynthDriver that, like the real one, has only the
factory setting methods -- then imports the driver exactly like NVDA
would. Any import-time error fails the build.

Usage: validate_driver.py [path/to/synthDrivers/hsvoices/__init__.py]
"""
import importlib.util
import os
import sys
import types


def _module(name, **attrs):
    mod = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(mod, key, value)
    sys.modules[name] = mod
    return mod


class _Setting:
    def __init__(self, id, *args, **kwargs):
        self.id = id


class _NumericDriverSetting(_Setting):
    pass


class _BaseSynthDriver:
    # Mirrors NVDA's synthDriverHandler.SynthDriver: factory methods
    # only. Notably there is NO NumericDriverSetting attribute here.
    @classmethod
    def VoiceSetting(cls):
        return _Setting("voice")

    @classmethod
    def RateSetting(cls, minStep=1):
        return _Setting("rate")

    @classmethod
    def RateBoostSetting(cls):
        return _Setting("rateBoost")

    @classmethod
    def PitchSetting(cls, minStep=1):
        return _Setting("pitch")

    @classmethod
    def VolumeSetting(cls, minStep=1):
        return _Setting("volume")


class _Command:
    pass


def _install_stubs():
    _module("config", conf={})
    _module("globalVars", appArgs=types.SimpleNamespace(configPath="/tmp"))
    _module("nvwave", WavePlayer=object)
    _module("logHandler", log=types.SimpleNamespace(
        info=lambda *a, **k: None, warning=lambda *a, **k: None,
        error=lambda *a, **k: None, debugWarning=lambda *a, **k: None))
    _module("speechXml", SsmlConverter=object)
    _module(
        "synthDriverHandler",
        SynthDriver=_BaseSynthDriver,
        synthDoneSpeaking=_Command(),
        synthIndexReached=_Command(),
        VoiceInfo=lambda *a: a,
    )
    speech = _module("speech")
    commands = _module(
        "speech.commands",
        CharacterModeCommand=_Command, IndexCommand=_Command,
        LangChangeCommand=_Command, PitchCommand=_Command,
        RateCommand=_Command, VolumeCommand=_Command,
    )
    speech.commands = commands
    _module("languageHandler", getLanguage=lambda: "pt_BR")
    _module("addonHandler", getRunningAddons=lambda: [])
    _module("addonAPIVersion", CURRENT=(2026, 1, 0))
    _module("buildVersion", version_year=2026)
    auto = _module("autoSettingsUtils")
    driver_setting = _module(
        "autoSettingsUtils.driverSetting",
        NumericDriverSetting=_NumericDriverSetting,
        BooleanDriverSetting=_Setting,
        DriverSetting=_Setting,
    )
    auto.driverSetting = driver_setting


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default = os.path.join(
        here, "..", "addon", "synthDrivers", "hsvoices", "__init__.py")
    path = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else default
    _install_stubs()
    spec = importlib.util.spec_from_file_location("hsvoices_driver", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # raises exactly like NVDA import
    driver = module.SynthDriver
    assert driver.name == "hsvoices", driver.name
    assert driver.description == "HS Voices", driver.description
    ids = [s.id for s in driver.supportedSettings]
    assert ids == ["voice", "rate", "rateBoost", "pitch", "volume",
                   "pausePercent"], ids
    # check() must not raise; in an assembled package it must pass.
    result = driver.check()
    data_voices = os.path.join(os.path.dirname(path), "data", "voices")
    if os.path.isdir(data_voices):
        assert result, "check() failed on assembled package"
    print("driver import OK; settings:", ", ".join(ids),
          "; check():", result)


if __name__ == "__main__":
    main()
