"""Read shared Lua literal tables without executing Lua or requiring an interpreter."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOKEN = re.compile(r'\s+|--[^\n]*|"(?:\\.|[^"\\])*"|-?\d+(?:\.\d+)?|[A-Za-z_][A-Za-z_0-9]*|[{}\[\]=,;]')


def read_table(text, variable, allow_search_index=False):
    pos = 0

    def token():
        nonlocal pos
        while pos < len(text):
            match = TOKEN.match(text, pos)
            if not match:
                raise ValueError(f'Invalid Lua data near character {pos}')
            pos = match.end()
            value = match.group()
            if not value.isspace() and not value.startswith('--'):
                return value
        return None

    current = token()

    def take(expected=None):
        nonlocal current
        result = current
        if expected is not None and result != expected:
            raise ValueError(f'Expected {expected!r}, found {result!r}')
        current = token()
        return result

    def value(depth=0):
        if depth > 20:
            raise ValueError('Lua data nesting is too deep')
        if current == '{':
            take('{')
            result = {}
            index = 1
            while current != '}':
                if current is None:
                    raise ValueError('Unterminated Lua table')
                if current == '[':
                    take('[')
                    key = value(depth + 1)
                    if isinstance(key, bool) or not isinstance(key, (str, int)):
                        raise ValueError('Invalid Lua table key')
                    take(']'); take('=')
                else:
                    key = index
                    index += 1
                key = str(key)
                if key in result:
                    raise ValueError(f'Duplicate Lua key {key}')
                result[key] = value(depth + 1)
                if current in (',', ';'):
                    take()
                elif current != '}':
                    raise ValueError('Expected a table separator')
            take('}')
            return result
        if current and current.startswith('"'):
            return json.loads(take())
        if current in ('true', 'false'):
            return take() == 'true'
        if current and re.fullmatch(r'-?\d+(?:\.\d+)?', current):
            number = take()
            return float(number) if '.' in number else int(number)
        raise ValueError(f'Only literal Lua data is supported, found {current!r}')

    take(variable); take('=')
    result = value()
    if not isinstance(result, dict):
        raise ValueError('Expected a Lua table')
    # Catalog.lua also builds the in-game search index. This suffix is never executed.
    if current is not None and not (allow_search_index and current == 'OctoRaidCostCatalog'):
        raise ValueError('Unexpected trailing Lua data')
    return result


def load_catalog():
    return read_table((ROOT / 'Catalog.lua').read_text(), 'OctoRaidCostItems', True)


def load_recipes():
    recipes = read_table((ROOT / 'Recipes.lua').read_text(), 'OctoRaidCostRecipes')
    def sequence(parts):
        return [parts[str(i)] for i in range(1, len(parts) + 1)]

    for recipe in recipes.values():
        if 'ingredients' in recipe:
            recipe['ingredients'] = sequence(recipe['ingredients'])
        if 'routes' in recipe:
            recipe['routes'] = sequence(recipe['routes'])
            for route in recipe['routes']:
                route['ingredients'] = sequence(route['ingredients'])
    return recipes


def load_item_names():
    return read_table((ROOT / 'ItemNames.lua').read_text(), 'OctoRaidCostItemNames')
