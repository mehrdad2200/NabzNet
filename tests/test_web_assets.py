"""Static checks of the dashboard assets (no browser needed)."""
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parents[1] / "nabznet" / "web" / "static"
JS = {p.name: p.read_text("utf-8") for p in (STATIC / "js").glob("*.js")}
EMOJI = re.compile("[\u2190-\u21ff\u2300-\u23ff\u2460-\u27bf\u2b00-\u2bff\u2600-\u26ff\U0001F000-\U0001FAFF\ufe0f]")


def _icon_names():
    keys = set(re.findall(r'^\s+"([a-z-]+)": \'<', JS["icons.js"], re.M))
    assert len(keys) > 40
    return keys


def test_every_referenced_icon_exists():
    keys = _icon_names() | {"star-fill"}
    used = set()
    for name, src in JS.items():
        if name == "icons.js":
            continue
        used |= set(re.findall(r'NP\.icon\("([a-z-]+)"', src))
        used |= set(re.findall(r'\bW\("[a-z]+", "([a-z-]+)"', src))
        used |= set(re.findall(r'\bcard\("[a-z_]+", "([a-z-]+)"', src))
        used |= set(re.findall(r'\["m_[a-z]+", "([a-z-]+)"\]', src))
        used |= set(re.findall(r'\b(?:wall|monitor|apps|conns|map|history|tools|rules|radio|events|settings): "([a-z-]+)"', src))
    assert used and not (used - keys), sorted(used - keys)


def test_no_emoji_or_symbol_glyphs_in_dashboard_code():
    for name, src in JS.items():
        code = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
        assert not EMOJI.search(code), name


def test_weather_codes_map_to_existing_icons():
    keys = _icon_names()
    for icon in re.findall(r'return \[(?:day \? )?"([a-z-]+)"', JS["widgets.js"]):
        assert icon in keys, icon


def test_all_translation_keys_used_in_ui_exist():
    i18n = JS["i18n.js"]
    fa, en = i18n.split("  var L = {")[1].split("    en: {")
    keys_fa = set(re.findall(r"\b([a-z_0-9]+): \"", fa))
    keys_en = set(re.findall(r"\b([a-z_0-9]+): \"", en))
    assert keys_fa == keys_en, sorted(keys_fa ^ keys_en)
